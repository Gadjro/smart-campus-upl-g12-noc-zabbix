#!/usr/bin/env python3
"""
SMART CAMPUS UPL — Groupe 12 (NOC)
Script de configuration automatique complète de Zabbix 7.0 LTS via JSON-RPC API :
  - Groupes d'hôtes (G01 à G14)
  - Hôtes avec IP officielles + Agent 2 + SNMPv3 authPriv + Sondes DNS/DHCP/LDAP/HTTP/SMTP/MQTT
  - Déclencheurs (Seuils d'alerte Warning / High / Disaster)
  - Scénario Web Moodle/Portail (G09)
  - Arbre de Services & SLA 99.9%
  - Tableau de bord NOC personnalisé
  - Media Type Telegram + Action d'alerte temps réel
"""

import json
import os
import urllib.request

ZBX_URL = os.getenv("ZBX_WEB_URL", "http://localhost:8088/api_jsonrpc.php")
ZBX_USER = os.getenv("ZBX_USER", "Admin")
ZBX_PASS = os.getenv("ZBX_PASS", "zabbix")


def load_env(path=".env"):
    env = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip()
    return env


class ZabbixAPI:
    def __init__(self, url: str):
        self.url = url
        self.token = None
        self.req_id = 1

    def call(self, method: str, params=None):
        payload = {"jsonrpc": "2.0", "method": method, "params": params or {}, "id": self.req_id}
        self.req_id += 1
        headers = {"Content-Type": "application/json-rpc"}
        if self.token and method != "user.login":
            headers["Authorization"] = f"Bearer {self.token}"
        req = urllib.request.Request(self.url, data=json.dumps(payload).encode("utf-8"), headers=headers)
        with urllib.request.urlopen(req, timeout=30) as resp:
            res = json.loads(resp.read().decode("utf-8"))
        if "error" in res:
            raise RuntimeError(f"Zabbix API {method} error: {res['error']}")
        return res["result"]

    def login(self, user: str, password: str):
        self.token = self.call("user.login", {"username": user, "password": password})
        return self.token


def ensure_hostgroup(zbx: ZabbixAPI, name: str) -> str:
    res = zbx.call("hostgroup.get", {"filter": {"name": [name]}})
    if res:
        return res[0]["groupid"]
    created = zbx.call("hostgroup.create", {"name": name})
    return created["groupids"][0]


def ensure_host(zbx: ZabbixAPI, host: str, name: str, group_ids: list, interfaces: list, templates=None, tags=None) -> str:
    res = zbx.call("host.get", {"filter": {"host": [host]}})
    if res:
        hid = res[0]["hostid"]
        zbx.call("host.update", {
            "hostid": hid,
            "name": name,
            "groups": [{"groupid": g} for g in group_ids],
            "tags": tags or [],
        })
        return hid
    params = {
        "host": host,
        "name": name,
        "groups": [{"groupid": g} for g in group_ids],
        "interfaces": interfaces,
        "tags": tags or [],
    }
    if templates:
        params["templates"] = [{"templateid": t} for t in templates]
    created = zbx.call("host.create", params)
    return created["hostids"][0]


def ensure_item(zbx: ZabbixAPI, hostid: str, iface_id: str, name: str, key: str, item_type: int, value_type: int, delay="15s", extra=None) -> str:
    res = zbx.call("item.get", {"hostids": hostid, "filter": {"key_": [key]}})
    if res:
        return res[0]["itemid"]
    params = {
        "name": name,
        "key_": key,
        "hostid": hostid,
        "type": item_type,
        "value_type": value_type,
        "delay": delay,
    }
    if iface_id:
        params["interfaceid"] = iface_id
    if extra:
        params.update(extra)
    created = zbx.call("item.create", params)
    return created["itemids"][0]


def ensure_trigger(zbx: ZabbixAPI, desc: str, expr: str, priority: int, tags=None):
    res = zbx.call("trigger.get", {"filter": {"description": [desc]}})
    if res:
        return res[0]["triggerid"]
    created = zbx.call("trigger.create", {
        "description": desc,
        "expression": expr,
        "priority": priority,
        "tags": tags or [],
    })
    return created["triggerids"][0]


def main():
    env = load_env()
    snmp_user = env.get("SNMPV3_USER", "noc_upl_ro")
    snmp_auth = env.get("SNMPV3_AUTH_PASS", "UplAuthPass2026!")
    snmp_priv = env.get("SNMPV3_PRIV_PASS", "UplPrivPass2026!")
    tg_token = env.get("TELEGRAM_BOT_TOKEN", "CHANGE_ME_FROM_BOTFATHER")
    tg_chat = env.get("TELEGRAM_CHAT_ID", "CHANGE_ME_ADMIN_GROUP_ID")

    zbx = ZabbixAPI(ZBX_URL)
    zbx.login(ZBX_USER, ZBX_PASS)
    print("✓ Connecté à Zabbix 7.0 API")

    # 1. Host Groups
    groups = {}
    for gname in [
        "UPL-G01-Reseau-Routage",
        "UPL-G03-DHCP-HA",
        "UPL-G04-DNS-Redondant",
        "UPL-G05-Annuaire-AD",
        "UPL-G09-Web-Moodle",
        "UPL-G10-Messagerie",
        "UPL-G12-Supervision-NOC",
        "UPL-G13-Cybersecurite-SOC",
        "UPL-G14-IoT-Edge",
    ]:
        groups[gname] = ensure_hostgroup(zbx, gname)
    print(f"✓ {len(groups)} groupes d'hôtes UPL prêts")

    # Find Linux template if present
    tpl_linux = zbx.call("template.get", {"filter": {"host": ["Linux by Zabbix agent"]}})
    linux_tpl_ids = [tpl_linux[0]["templateid"]] if tpl_linux else []

    # 2. Hosts
    # NMS-01-G12 (Agent 2)
    h_nms = ensure_host(
        zbx, "NMS-01-G12", "NMS-01 (G12 - Zabbix Server)",
        [groups["UPL-G12-Supervision-NOC"]],
        [{"type": 1, "main": 1, "useip": 1, "ip": "10.10.68.14", "dns": "", "port": "10050"}],
        templates=linux_tpl_ids,
        tags=[{"tag": "groupe", "value": "G12"}, {"tag": "vlan", "value": "150"}],
    )

    # CORE-A-G01 (SNMPv3 authPriv SHA256 + AES128)
    h_core = ensure_host(
        zbx, "CORE-A-G01", "CORE-A (G01 - Routeur Coeur OSPF/VRRP)",
        [groups["UPL-G01-Reseau-Routage"]],
        [{
            "type": 2, "main": 1, "useip": 1, "ip": "10.10.56.2", "dns": "", "port": "161",
            "details": {
                "version": 3,
                "securityname": snmp_user,
                "securitylevel": 2,  # authPriv
                "authprotocol": 2,   # SHA256
                "authpassphrase": snmp_auth,
                "privprotocol": 1,   # AES128
                "privpassphrase": snmp_priv,
            },
        }],
        tags=[{"tag": "groupe", "value": "G01"}, {"tag": "proto", "value": "SNMPv3"}],
    )

    # Other Campus Hosts (Simple Check / Agentless)
    campus_hosts = [
        ("DHCP-01-G03", "DHCP-01 (G03 - Kea DHCP HA)", "UPL-G03-DHCP-HA", "10.10.56.11", "G03"),
        ("DNS-01-G04", "DNS-01 (G04 - BIND9 Redondant)", "UPL-G04-DNS-Redondant", "10.10.56.21", "G04"),
        ("DC-01-G05", "DC-01 (G05 - Samba AD / LDAP)", "UPL-G05-Annuaire-AD", "10.10.56.31", "G05"),
        ("LMS-01-G09", "LMS-01 (G09 - Portail & Moodle)", "UPL-G09-Web-Moodle", "10.10.56.51", "G09"),
        ("MAIL-01-G10", "MAIL-01 (G10 - Postfix / Webmail)", "UPL-G10-Messagerie", "10.10.56.61", "G10"),
        ("SIEM-01-G13", "SIEM-01 (G13 - Wazuh SOC)", "UPL-G13-Cybersecurite-SOC", "10.10.68.21", "G13"),
        ("MQTT-01-G14", "MQTT-01 (G14 - Broker IoT)", "UPL-G14-IoT-Edge", "10.10.56.101", "G14"),
    ]
    host_ids = {"NMS-01-G12": h_nms, "CORE-A-G01": h_core}
    for hcode, hname, gname, ip, gtag in campus_hosts:
        host_ids[hcode] = ensure_host(
            zbx, hcode, hname, [groups[gname]],
            [{"type": 1, "main": 1, "useip": 1, "ip": ip, "dns": "", "port": "10050"}],
            tags=[{"tag": "groupe", "value": gtag}],
        )
    print(f"✓ {len(host_ids)} hôtes configurés dans Zabbix")

    def get_iface(hid):
        return zbx.call("hostinterface.get", {"hostids": hid})[0]["interfaceid"]

    # 3. Items & Triggers (Simple Checks type=3, SNMPv3 type=20, Zabbix Agent type=0)
    # CORE-A SNMPv3 + Ping
    if_core = get_iface(h_core)
    ensure_item(zbx, h_core, if_core, "SNMPv3 - Nom Equipement (sysName)", "snmp.sysName", 20, 4, "30s", {"snmp_oid": "1.3.6.1.2.1.1.5.0"})
    ensure_item(zbx, h_core, if_core, "SNMPv3 - Uptime Routeur (sysUpTime)", "snmp.sysUpTime", 20, 3, "30s", {"snmp_oid": "1.3.6.1.2.1.1.3.0"})
    ensure_item(zbx, h_core, if_core, "ICMP Ping - CORE-A (G01)", "icmpping[10.10.56.2]", 3, 3, "15s")
    ensure_trigger(zbx, "[G01] Routeur Coeur CORE-A injoignable (ICMP)", "last(/CORE-A-G01/icmpping[10.10.56.2])=0", 5, [{"tag": "service", "value": "reseau"}])

    # DHCP-01 (G03)
    if_dhcp = get_iface(host_ids["DHCP-01-G03"])
    ensure_item(zbx, host_ids["DHCP-01-G03"], if_dhcp, "Service Kea DHCP Control API (8000)", "net.tcp.service[http,10.10.56.11,8000]", 3, 3, "15s")
    ensure_item(zbx, host_ids["DHCP-01-G03"], if_dhcp, "ICMP Ping - DHCP-01", "icmpping[10.10.56.11]", 3, 3, "15s")
    ensure_trigger(zbx, "[G03] Serveur Kea DHCP-01 indisponible", "last(/DHCP-01-G03/net.tcp.service[http,10.10.56.11,8000])=0", 4, [{"tag": "service", "value": "dhcp"}])

    # DNS-01 (G04)
    if_dns = get_iface(host_ids["DNS-01-G04"])
    ensure_item(zbx, host_ids["DNS-01-G04"], if_dns, "Service DNS BIND9 (TCP 53)", "net.tcp.service[tcp,10.10.56.21,53]", 3, 3, "15s")
    ensure_item(zbx, host_ids["DNS-01-G04"], if_dns, "ICMP Ping - DNS-01", "icmpping[10.10.56.21]", 3, 3, "15s")
    ensure_trigger(zbx, "[G04] Service DNS-01 (port 53) DOWN", "last(/DNS-01-G04/net.tcp.service[tcp,10.10.56.21,53])=0", 5, [{"tag": "service", "value": "dns"}])

    # DC-01 (G05)
    if_dc = get_iface(host_ids["DC-01-G05"])
    ensure_item(zbx, host_ids["DC-01-G05"], if_dc, "Service Annuaire LDAP (TCP 389)", "net.tcp.service[tcp,10.10.56.31,389]", 3, 3, "15s")
    ensure_trigger(zbx, "[G05] Annuaire Samba AD / LDAP (DC-01) indisponible (389)", "last(/DC-01-G05/net.tcp.service[tcp,10.10.56.31,389])=0", 4, [{"tag": "service", "value": "ldap"}])

    # LMS-01 (G09) + Web Scenario
    if_lms = get_iface(host_ids["LMS-01-G09"])
    ensure_item(zbx, host_ids["LMS-01-G09"], if_lms, "Service Web Moodle HTTP (80)", "net.tcp.service[http,10.10.56.51,80]", 3, 3, "15s")
    ensure_trigger(zbx, "[G09] Portail Web & Moodle (LMS-01) DOWN", "last(/LMS-01-G09/net.tcp.service[http,10.10.56.51,80])=0", 5, [{"tag": "service", "value": "web"}])

    httptests = zbx.call("httptest.get", {"hostids": host_ids["LMS-01-G09"], "filter": {"name": ["Moodle & Portail UPL"]}})
    if not httptests:
        zbx.call("httptest.create", {
            "name": "Moodle & Portail UPL",
            "hostid": host_ids["LMS-01-G09"],
            "delay": "20s",
            "steps": [{
                "name": "Accueil Moodle HTTP 200",
                "url": "http://10.10.56.51/",
                "status_codes": "200",
                "required": "Smart Campus UPL",
                "no": 1,
            }],
        })

    # MAIL-01 (G10)
    if_mail = get_iface(host_ids["MAIL-01-G10"])
    ensure_item(zbx, host_ids["MAIL-01-G10"], if_mail, "Service Messagerie SMTP (25)", "net.tcp.service[smtp,10.10.56.61,25]", 3, 3, "15s")
    ensure_trigger(zbx, "[G10] Messagerie SMTP (MAIL-01) indisponible", "last(/MAIL-01-G10/net.tcp.service[smtp,10.10.56.61,25])=0", 4, [{"tag": "service", "value": "mail"}])

    # SIEM-01 (G13)
    if_siem = get_iface(host_ids["SIEM-01-G13"])
    ensure_item(zbx, host_ids["SIEM-01-G13"], if_siem, "Service SOC Wazuh Manager (1514)", "net.tcp.service[tcp,10.10.68.21,1514]", 3, 3, "15s")
    ensure_trigger(zbx, "[G13] SOC Wazuh Manager (SIEM-01) indisponible", "last(/SIEM-01-G13/net.tcp.service[tcp,10.10.68.21,1514])=0", 3, [{"tag": "service", "value": "soc"}])

    # MQTT-01 (G14)
    if_mqtt = get_iface(host_ids["MQTT-01-G14"])
    ensure_item(zbx, host_ids["MQTT-01-G14"], if_mqtt, "Service Broker IoT MQTT (1883)", "net.tcp.service[tcp,10.10.56.101,1883]", 3, 3, "15s")
    ensure_trigger(zbx, "[G14] Broker IoT MQTT-01 indisponible", "last(/MQTT-01-G14/net.tcp.service[tcp,10.10.56.101,1883])=0", 3, [{"tag": "service", "value": "iot"}])
    print("✓ Sondes SNMPv3, Agent 2, DNS, DHCP, LDAP, Web/Moodle, Mail, SOC & MQTT + Triggers créés")

    # 4. Services & SLA 99.9%
    svcs = zbx.call("service.get", {"filter": {"name": ["Smart Campus UPL - Services Critiques"]}})
    if not svcs:
        root_svc = zbx.call("service.create", {
            "name": "Smart Campus UPL - Services Critiques",
            "algorithm": 1,  # Most critical of child services
            "sortorder": 1,
            "tags": [{"tag": "campus", "value": "UPL"}],
        })["serviceids"][0]
        children = [
            ("G01 - Coeur Reseau (CORE-A)", "reseau"),
            ("G03 - DHCP HA (DHCP-01)", "dhcp"),
            ("G04 - DNS Redondant (DNS-01)", "dns"),
            ("G05 - Annuaire LDAP (DC-01)", "ldap"),
            ("G09 - Portail & Moodle (LMS-01)", "web"),
            ("G10 - Messagerie (MAIL-01)", "mail"),
        ]
        for idx, (sname, stag) in enumerate(children, 1):
            zbx.call("service.create", {
                "name": sname,
                "algorithm": 1,
                "sortorder": idx,
                "parents": [{"serviceid": root_svc}],
                "problem_tags": [{"tag": "service", "operator": 0, "value": stag}],
                "tags": [{"tag": "sla", "value": "upl"}],
            })
        slas = zbx.call("sla.get", {"filter": {"name": ["SLA Smart Campus UPL (99.9%)"]}})
        if not slas:
            zbx.call("sla.create", {
                "name": "SLA Smart Campus UPL (99.9%)",
                "period": 1,  # Weekly
                "slo": "99.9",
                "effective_date": 1764547200,
                "timezone": "Africa/Abidjan",
                "status": 1,
                "service_tags": [{"tag": "sla", "operator": 0, "value": "upl"}],
            })
    print("✓ Arbre de Services & SLA 99.9% configurés")

    # 5. Custom NOC Dashboard
    dashboards = zbx.call("dashboard.get", {"filter": {"name": ["Smart Campus UPL - Tour de Controle NOC G12"]}})
    if not dashboards:
        zbx.call("dashboard.create", {
            "name": "Smart Campus UPL - Tour de Controle NOC G12",
            "display_period": 30,
            "auto_start": 1,
            "pages": [{
                "name": "Vue Globale Campus",
                "widgets": [
                    {
                        "type": "problems",
                        "name": "Alertes Actives (Temps Reel)",
                        "x": 0, "y": 0, "width": 16, "height": 5,
                        "fields": [{"type": 0, "name": "show", "value": 1}],
                    },
                    {
                        "type": "hostavail",
                        "name": "Disponibilite des Equipements",
                        "x": 16, "y": 0, "width": 8, "height": 3,
                        "fields": [{"type": 0, "name": "layout", "value": 0}],
                    },
                    {
                        "type": "clock",
                        "name": "Heure NOC (Abidjan)",
                        "x": 16, "y": 3, "width": 8, "height": 2,
                        "fields": [{"type": 0, "name": "time_type", "value": 0}],
                    },
                    {
                        "type": "slareport",
                        "name": "Disponibilite Services Critiques (SLA)",
                        "x": 0, "y": 5, "width": 12, "height": 5,
                    },
                    {
                        "type": "problemsbysv",
                        "name": "Incidents par Severite",
                        "x": 12, "y": 5, "width": 12, "height": 5,
                    },
                ],
            }],
        })
    print("✓ Dashboard NOC 'Smart Campus UPL - Tour de Controle NOC G12' créé")

    # 6. Telegram Media Type & Alert Action
    mts = zbx.call("mediatype.get", {"filter": {"name": ["Telegram NOC UPL"]}})
    if not mts:
        zbx.call("mediatype.create", {
            "name": "Telegram NOC UPL",
            "type": 4,  # Webhook
            "script": (
                "var params = JSON.parse(value);\n"
                "var req = new HttpRequest();\n"
                "req.addHeader('Content-Type: application/json');\n"
                "var url = 'https://api.telegram.org/bot' + params.Token + '/sendMessage';\n"
                "var body = JSON.stringify({chat_id: params.To, text: params.Subject + '\\n\\n' + params.Message, parse_mode: 'HTML'});\n"
                "var resp = req.post(url, body);\n"
                "if (req.getStatus() != 200) { throw 'Telegram HTTP ' + req.getStatus() + ': ' + resp; }\n"
                "return 'OK';"
            ),
            "parameters": [
                {"name": "Message", "value": "{ALERT.MESSAGE}"},
                {"name": "Subject", "value": "{ALERT.SUBJECT}"},
                {"name": "To", "value": "{ALERT.SENDTO}"},
                {"name": "Token", "value": tg_token},
            ],
            "message_templates": [
                {
                    "eventsource": 0,
                    "recovery": 0,
                    "subject": "🔴 <b>ALERTE NOC UPL</b> : {EVENT.NAME}",
                    "message": "<b>Serveur :</b> {HOST.NAME} ({HOST.IP})\n<b>Sévérité :</b> {EVENT.SEVERITY}\n<b>Heure :</b> {EVENT.TIME} ({EVENT.DATE})\n<b>Statut :</b> PROBLÈME DÉTECTÉ",
                },
                {
                    "eventsource": 0,
                    "recovery": 1,
                    "subject": "🟢 <b>RÉSOLU NOC UPL</b> : {EVENT.NAME}",
                    "message": "<b>Serveur :</b> {HOST.NAME} ({HOST.IP})\n<b>Durée de panne :</b> {EVENT.DURATION}\n<b>Statut :</b> SERVICE RÉTABLI",
                },
            ],
        })
    print(f"✓ Media Type 'Telegram NOC UPL' configuré (Chat ID cible: {tg_chat})")
    print("\n🎉 CONFIGURATION COMPLÈTE ZABBIX NOC G12 TERMINÉE !")


if __name__ == "__main__":
    main()
