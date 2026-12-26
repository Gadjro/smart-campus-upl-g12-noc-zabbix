#!/usr/bin/env python3
"""
SMART CAMPUS UPL — PONT DIRECT GNS3 (G01) <-> ZABBIX (G12) <-> BOT TELEGRAM
Relie les vrais routeurs GNS3 (CORE-A-Master et CORE-B-Backup) au réseau VLAN 150 de Zabbix
(10.10.68.2 et 10.10.68.3) afin que couper un routeur dans GNS3 déclenche IMMÉDIATEMENT
une alerte rouge dans Zabbix (http://localhost:8088) ET sur le Bot Telegram !
"""

import subprocess
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import setup_zabbix_noc as zbx_mod

ROUTERS = [
    {
        "filter": "CORE-A-Master",
        "host": "GNS3-CORE-A",
        "name": "GNS3 · CORE-A-Master (Routeur G01)",
        "ip": "10.10.68.2",
        "trigger": "[G01-GNS3] Routeur Coeur CORE-A-Master (10.10.68.2) DOWN",
        "severity": 5,  # Disaster
    },
    {
        "filter": "CORE-B-Backup",
        "host": "GNS3-CORE-B",
        "name": "GNS3 · CORE-B-Backup (Routeur G01)",
        "ip": "10.10.68.3",
        "trigger": "[G01-GNS3] Routeur Coeur CORE-B-Backup (10.10.68.3) DOWN",
        "severity": 4,  # High
    },
]


def find_gns3_container(name_part: str):
    res = subprocess.run(
        ["docker", "ps", "-q", "--filter", f"name=GNS3.{name_part}"],
        capture_output=True, text=True
    )
    ids = [x.strip() for x in res.stdout.splitlines() if x.strip()]
    return ids[0] if ids else None


def bridge_container_to_noc(cid: str, ip: str, label: str):
    # Disconnect first if already connected with another IP, then attach with exact VLAN 150 IP
    subprocess.run(["docker", "network", "disconnect", "-f", "upl_vlan150_noc", cid], capture_output=True)
    res = subprocess.run(
        ["docker", "network", "connect", "--ip", ip, "upl_vlan150_noc", cid],
        capture_output=True, text=True
    )
    if res.returncode == 0:
        print(f"✓ Pont réseau actif : {label} ({cid[:12]}) ↔ upl_vlan150_noc ({ip})")
    else:
        print(f"⚠️ Erreur pont {label}: {res.stderr.strip()}")


def main():
    zbx = zbx_mod.ZabbixAPI(zbx_mod.ZBX_URL)
    zbx.login(zbx_mod.ZBX_USER, zbx_mod.ZBX_PASS)
    gid = zbx_mod.ensure_hostgroup(zbx, "UPL-G01-Reseau-Routage")

    for r in ROUTERS:
        hid = zbx_mod.ensure_host(
            zbx,
            host=r["host"],
            name=r["name"],
            group_ids=[gid],
            interfaces=[{"type": 1, "main": 1, "useip": 1, "ip": r["ip"], "dns": "", "port": "10050"}],
            tags=[{"tag": "groupe", "value": "G01"}, {"tag": "source", "value": "GNS3"}],
        )
        ifid = zbx.call("hostinterface.get", {"hostids": hid})[0]["interfaceid"]
        key = f"icmpping[{r['ip']}]"
        zbx_mod.ensure_item(zbx, hid, ifid, f"ICMP Ping GNS3 - {r['host']}", key, 3, 3, "10s")
        zbx_mod.ensure_trigger(
            zbx,
            r["trigger"],
            f"last(/{r['host']}/{key})=0",
            r["severity"],
            [{"tag": "service", "value": "reseau"}, {"tag": "source", "value": "GNS3"}],
        )
        print(f"✓ Zabbix configuré : {r['name']} ({r['ip']}) — sondage 10 s")

        cid = find_gns3_container(r["filter"])
        if cid:
            bridge_container_to_noc(cid, r["ip"], r["host"])
        else:
            print(f"ℹ️ Conteneur GNS3 '{r['filter']}' pas encore démarré (lance le projet dans GNS3 puis relance ce script).")

    print("\n✅ Liaison GNS3 (G01) ↔ Zabbix (G12) ↔ Bot Telegram configurée !")


if __name__ == "__main__":
    main()
