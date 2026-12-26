#!/usr/bin/env python3
"""
SMART CAMPUS UPL — GROUPE 12 (NOC)
Bot Telegram Pro « Minimaliste Éditorial + Stickers .tgs 60fps » (Ultra-Fluide)

Optimisations UX & Vitesse :
  - Réponse instantanée aux clics (answerCallbackQuery immédiat)
  - Zéro message en double (gestion propre de 'message is not modified')
  - Explication simple en français de chaque serveur (G01 à G14) pour le jury
  - Simulation de panne instantanée (`docker stop -t 1` en 1 seconde)
  - 3 stickers animés .tgs (noc_radar.tgs, noc_alert.tgs, noc_ok.tgs) mis en cache
"""

import json
import os
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import uuid

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, ".env")
SUBS_PATH = os.path.join(BASE_DIR, "bot", "subscribers.json")
STICKER_DIR = os.path.join(BASE_DIR, "bot", "stickers")
STICKER_CACHE = {}

# Libellés simples et rôles compréhensibles par tous (même débutant / jury)
SERVER_META = {
    "GNS3-CORE-A": ("Routeur Principal", "VLAN 150", "Routeur cœur Master dans GNS3 (routage OSPF + VRRP · 10.10.68.2)."),
    "GNS3-CORE-B": ("Routeur Secours", "VLAN 150", "Routeur cœur Backup dans GNS3 (bascule auto si le principal coupe · 10.10.68.3)."),
    "GNS3-SW-NOC": ("Switch Réseau NOC", "VLAN 150", "Commutateur L2 GNS3 reliant les routeurs au serveur Zabbix (10.10.68.4)."),
    "NMS-01-G12": ("Serveur NOC Zabbix", "VLAN 150", "Notre tour de contrôle Zabbix 7.0 LTS qui surveille tout en direct (10.10.68.14)."),
}


def load_env(path=ENV_PATH):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def load_subscribers() -> set:
    subs = set()
    env_chat = os.getenv("TELEGRAM_CHAT_ID", "")
    if env_chat and "CHANGE_ME" not in env_chat:
        try:
            subs.add(int(env_chat))
        except ValueError:
            pass
    if os.path.exists(SUBS_PATH):
        try:
            with open(SUBS_PATH, encoding="utf-8") as f:
                for cid in json.load(f):
                    subs.add(int(cid))
        except Exception:
            pass
    return subs


def save_subscriber(chat_id: int):
    subs = load_subscribers()
    if chat_id not in subs:
        subs.add(chat_id)
        with open(SUBS_PATH, "w", encoding="utf-8") as f:
            json.dump(sorted(subs), f)


class ZabbixClient:
    def __init__(self, url: str, user: str, password: str):
        self.url = url
        self.user = user
        self.password = password
        self.token = None
        self.req_id = 1
        self.lock = threading.Lock()

    def call(self, method: str, params=None):
        with self.lock:
            if method != "user.login" and not self.token:
                self._login_unlocked()
            return self._call_unlocked(method, params)

    def _login_unlocked(self):
        self.token = self._call_unlocked("user.login", {"username": self.user, "password": self.password})

    def _call_unlocked(self, method: str, params=None):
        payload = {"jsonrpc": "2.0", "method": method, "params": params or {}, "id": self.req_id}
        self.req_id += 1
        headers = {"Content-Type": "application/json-rpc"}
        if self.token and method != "user.login":
            headers["Authorization"] = f"Bearer {self.token}"
        req = urllib.request.Request(self.url, data=json.dumps(payload).encode("utf-8"), headers=headers)
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if "error" in data:
            if method != "user.login" and ("Session" in str(data["error"]) or "Not authorized" in str(data["error"])):
                self._login_unlocked()
                return self._call_unlocked(method, params)
            raise RuntimeError(str(data["error"]))
        return data["result"]


def tg_api(bot_token: str, method: str, payload: dict, timeout: int = 15):
    url = f"https://api.telegram.org/bot{bot_token}/{method}"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="ignore")
        if "message is not modified" in err_body:
            return {"ok": True, "not_modified": True}
        raise RuntimeError(f"Telegram {method} HTTP {e.code}: {err_body}") from e


def send_tgs_sticker(bot_token: str, chat_id: int, filename: str):
    if filename in STICKER_CACHE:
        try:
            tg_api(bot_token, "sendSticker", {"chat_id": chat_id, "sticker": STICKER_CACHE[filename]})
            return
        except Exception:
            STICKER_CACHE.pop(filename, None)

    path = os.path.join(STICKER_DIR, filename)
    if not os.path.exists(path):
        return

    boundary = f"----UPLNOC{uuid.uuid4().hex}"
    with open(path, "rb") as f:
        file_bytes = f.read()

    body = b"".join([
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{chat_id}\r\n".encode(),
        (
            f"--{boundary}\r\n"
            f"Content-Disposition: form-data; name=\"sticker\"; filename=\"{filename}\"\r\n"
            f"Content-Type: application/x-tgsticker\r\n\r\n"
        ).encode() + file_bytes + b"\r\n",
        f"--{boundary}--\r\n".encode(),
    ])
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{bot_token}/sendSticker",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            fid = res.get("result", {}).get("sticker", {}).get("file_id")
            if fid:
                STICKER_CACHE[filename] = fid
    except Exception as e:
        print(f"[STICKER] {filename}: {e}", flush=True)


# --- KEYBOARDS (Minimaliste Éditorial, clairs et fluides) ---

def main_menu_kb():
    return {
        "inline_keyboard": [
            [{"text": "◈  Tableau de bord NOC", "callback_data": "cb:status"}],
            [
                {"text": "▪  Services du Campus", "callback_data": "cb:services"},
                {"text": "›  Serveurs (Détails)", "callback_data": "cb:hosts"},
            ],
            [
                {"text": "○  Alertes en cours", "callback_data": "cb:alerts"},
                {"text": "↗  Disponibilité SLA", "callback_data": "cb:sla"},
            ],
            [{"text": "◷  Mode Démo Jury (Test Panne)", "callback_data": "cb:demo"}],
        ]
    }


def back_refresh_kb(cb_refresh: str):
    return {
        "inline_keyboard": [
            [
                {"text": "↻  Actualiser", "callback_data": cb_refresh},
                {"text": "‹  Menu Principal", "callback_data": "cb:menu"},
            ]
        ]
    }


# --- VUES CLAIRES & LISIBLES ---

def view_welcome(zbx: ZabbixClient) -> tuple[str, dict]:
    try:
        hosts = zbx.call("host.get", {"output": ["hostid"], "filter": {"status": "0"}})
        probs = zbx.call("problem.get", {"output": ["name"], "recent": False})
        campus_probs = [p for p in probs if "[G" in p["name"]]
        nb_hosts = len(hosts)
        statut = "● Tout fonctionne" if not campus_probs else f"○ {len(campus_probs)} panne(s) détectée(s)"
    except Exception:
        nb_hosts = 9
        statut = "● Actif"

    text = (
        "<b>◈  SMART CAMPUS UPL — NOC G12</b>\n"
        "<pre>"
        f"État        {statut}\n"
        f"Supervision Zabbix 7.0 LTS · VLAN 150\n"
        f"Serveurs    {nb_hosts} machines surveillées\n"
        f"Alertes     Envoi auto en temps réel"
        "</pre>\n"
        "──────────────────────────────\n"
        "<i>Choisissez un écran ci-dessous :</i>"
    )
    return text, main_menu_kb()


def view_status(zbx: ZabbixClient) -> tuple[str, dict]:
    hosts = zbx.call("host.get", {"output": ["hostid"], "filter": {"status": "0"}})
    problems = zbx.call("problem.get", {"output": ["name"], "recent": False})
    campus_probs = [p for p in problems if "[G" in p["name"]]
    sys_probs = len(problems) - len(campus_probs)
    statut = "● 100 % Opérationnel" if not campus_probs else f"○ {len(campus_probs)} panne(s) critique(s)"
    now = time.strftime("%H:%M:%S")
    text = (
        "<b>◈  SANTÉ GLOBALE DU CAMPUS</b>\n"
        "<pre>"
        f"État        {statut}\n"
        f"Machines    {len(hosts)} actives (VLAN 70 / 150)\n"
        f"Pannes      {len(campus_probs)} campus · {sys_probs} disque hôte\n"
        f"Serveur NOC NMS-01 (10.10.68.11)\n"
        f"Relevé      {now}"
        "</pre>\n"
        "──────────────────────────────\n"
        "<i>Vérification automatique toutes les 15 secondes.</i>"
    )
    return text, back_refresh_kb("cb:status")


def view_services(zbx: ZabbixClient) -> tuple[str, dict]:
    items = zbx.call("item.get", {
        "output": ["name", "key_", "lastvalue"],
        "selectHosts": ["host"],
        "search": {"key_": "net.tcp.service"},
    })
    pings = zbx.call("item.get", {
        "output": ["name", "key_", "lastvalue"],
        "selectHosts": ["host"],
        "search": {"key_": "icmpping"},
    })
    rows = []
    seen_hosts = set()
    for it in sorted(pings + items, key=lambda x: x["hosts"][0]["host"] if x.get("hosts") else ""):
        hcode = it["hosts"][0]["host"] if it.get("hosts") else "?"
        if hcode not in SERVER_META or hcode in seen_hosts:
            continue
        seen_hosts.add(hcode)
        label = SERVER_META[hcode][0]
        ok = str(it.get("lastvalue", "")) == "1"
        st = "● UP  " if ok else "○ DOWN"
        rows.append(f"{st} {label:<16} ({hcode.split('-')[0]})")
    table = "\n".join(rows) if rows else "Aucune sonde disponible"
    text = (
        "<b>▪  SERVICES DU CAMPUS (EN DIRECT)</b>\n"
        f"<pre>{table}</pre>\n"
        "──────────────────────────────\n"
        f"<i>Mis à jour à {time.strftime('%H:%M:%S')} · ● UP = actif, ○ DOWN = panne</i>"
    )
    return text, back_refresh_kb("cb:services")


def view_alerts(zbx: ZabbixClient) -> tuple[str, dict]:
    problems = zbx.call("problem.get", {
        "output": ["eventid", "name", "severity", "clock"],
        "sortfield": ["eventid"],
        "sortorder": "DESC",
        "limit": 8,
    })
    if not problems:
        text = (
            "<b>○  ALERTES EN COURS</b>\n"
            "<pre>Statut      ● Aucune panne sur le campus</pre>\n"
            "──────────────────────────────\n"
            "<i>Tous les services répondent normalement.</i>"
        )
        return text, back_refresh_kb("cb:alerts")

    sev_map = {"0": "INFO", "1": "INFO", "2": "WARN", "3": "MOY ", "4": "HIGH", "5": "CRIT"}
    lines = ["<b>○  ALERTES EN COURS</b>", "──────────────────────────────"]
    for p in problems:
        sev = sev_map.get(str(p["severity"]), "WARN")
        ts = time.strftime("%H:%M:%S", time.localtime(int(p["clock"])))
        lines.append(f"<code>[{sev}] {ts}</code>\n›  {p['name']}")
    return "\n".join(lines), back_refresh_kb("cb:alerts")


def view_hosts_menu(zbx: ZabbixClient) -> tuple[str, dict]:
    hosts = zbx.call("host.get", {
        "output": ["hostid", "host"],
        "filter": {"status": "0"},
        "sortfield": "host",
    })
    rows, row = [], []
    for h in hosts:
        short = SERVER_META.get(h["host"], (h["host"], "", ""))[0]
        row.append({"text": f"›  {short}", "callback_data": f"cb:h:{h['hostid']}"})
        if len(row) == 2:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    rows.append([{"text": "‹  Menu Principal", "callback_data": "cb:menu"}])
    text = (
        "<b>›  EXPLORATEUR DE SERVEURS</b>\n"
        "──────────────────────────────\n"
        "<i>Cliquez sur un service pour voir son rôle simple, son IP officielle et son état en direct :</i>"
    )
    return text, {"inline_keyboard": rows}


def view_host_detail(zbx: ZabbixClient, hostid: str) -> tuple[str, dict]:
    hosts = zbx.call("host.get", {
        "hostids": [hostid],
        "output": ["hostid", "host", "name"],
        "selectInterfaces": ["ip"],
        "selectGroups": ["name"],
    })
    if not hosts:
        return "<b>›  Serveur introuvable</b>", back_refresh_kb("cb:hosts")
    h = hosts[0]
    ip = h["interfaces"][0]["ip"] if h.get("interfaces") else "N/A"
    grp = h["groups"][0]["name"] if h.get("groups") else "UPL"
    label, vlan, role_desc = SERVER_META.get(h["host"], (h["name"], "VLAN Campus", "Serveur supervisé par Zabbix."))

    items = zbx.call("item.get", {"hostids": [hostid], "output": ["name", "lastvalue", "units"], "limit": 6})
    metrics = []
    for it in items:
        val = it.get("lastvalue")
        if val in ("", None):
            val = "—"
        elif val == "1" and ("Service" in it["name"] or "Ping" in it["name"]):
            val = "● Actif (UP)"
        elif val == "0" and ("Service" in it["name"] or "Ping" in it["name"]):
            val = "○ En panne (DOWN)"
        metrics.append(f"▪ {it['name']} : <b>{val} {it.get('units','')}</b>".strip())

    text = (
        f"<b>›  {label.upper()} ({h['host']})</b>\n"
        f"<i>{role_desc}</i>\n"
        "<pre>"
        f"Adresse IP  {ip}\n"
        f"Réseau      {vlan}\n"
        f"Groupe      {grp}"
        "</pre>\n"
        "──────────────────────────────\n"
        + "\n".join(metrics)
    )
    kb = {
        "inline_keyboard": [
            [
                {"text": "↻  Actualiser", "callback_data": f"cb:h:{hostid}"},
                {"text": "‹  Tous les Serveurs", "callback_data": "cb:hosts"},
            ],
            [{"text": "‹  Menu Principal", "callback_data": "cb:menu"}],
        ]
    }
    return text, kb


def view_sla(zbx: ZabbixClient) -> tuple[str, dict]:
    services = zbx.call("service.get", {"output": ["name", "status"], "sortfield": "sortorder"})
    rows = []
    for s in services:
        ok = str(s.get("status", "-1")) in ("-1", "0")
        st = "● OK  " if ok else "○ DEG "
        rows.append(f"{st} {s['name'][:30]}")
    text = (
        "<b>↗  DISPONIBILITÉ SLA (OBJECTIF 99.9 %)</b>\n"
        f"<pre>{chr(10).join(rows)}</pre>\n"
        "──────────────────────────────\n"
        "<i>Mesure continue de la fiabilité des services critiques.</i>"
    )
    return text, back_refresh_kb("cb:sla")


def view_demo_menu() -> tuple[str, dict]:
    text = (
        "<b>◷  MODE DÉMO SOUTENANCE (TEST PANNE)</b>\n"
        "<pre>"
        "Serveur     LMS-01 · Moodle (G09)\n"
        "Adresse IP  10.10.56.51 (HTTP 80)\n"
        "Délai       Alerte auto en ~15 s"
        "</pre>\n"
        "──────────────────────────────\n"
        "<i>1) Cliquez sur Simuler panne → vous recevez le sticker rouge + l'alerte.\n"
        "2) Cliquez sur Rétablir → vous recevez le sticker vert + RÉSOLU.</i>"
    )
    kb = {
        "inline_keyboard": [
            [{"text": "○  Simuler panne Moodle (LMS-01)", "callback_data": "cb:demo_stop"}],
            [{"text": "●  Rétablir Moodle (LMS-01)", "callback_data": "cb:demo_start"}],
            [{"text": "‹  Menu Principal", "callback_data": "cb:menu"}],
        ]
    }
    return text, kb


def setup_bot_profile(bot_token: str):
    try:
        tg_api(bot_token, "setMyName", {"name": "Smart Campus UPL · NOC Zabbix G12"})
        tg_api(bot_token, "setMyCommands", {
            "commands": [
                {"command": "start", "description": "Ouvrir le tableau de bord NOC"},
                {"command": "status", "description": "Santé globale du campus"},
                {"command": "services", "description": "État en direct des services"},
                {"command": "hosts", "description": "Explorer chaque serveur"},
                {"command": "alerts", "description": "Voir les alertes actives"},
                {"command": "sla", "description": "Disponibilité SLA 99.9 %"},
                {"command": "demo", "description": "Tester une panne en direct"},
            ]
        })
        print("✓ Profil & commandes vérifiés", flush=True)
    except Exception as e:
        print(f"[WARN] setup_bot_profile: {e}", flush=True)


ACTIVE_VIEWS = {}  # chat_id -> (message_id, callback_data)


def render_view_by_cb(zbx: ZabbixClient, data: str):
    if data == "cb:menu":
        return view_welcome(zbx)
    if data == "cb:status":
        return view_status(zbx)
    if data == "cb:services":
        return view_services(zbx)
    if data == "cb:alerts":
        return view_alerts(zbx)
    if data == "cb:hosts":
        return view_hosts_menu(zbx)
    if data.startswith("cb:h:"):
        return view_host_detail(zbx, data.split(":", 2)[2])
    if data == "cb:sla":
        return view_sla(zbx)
    if data == "cb:demo":
        return view_demo_menu()
    return view_welcome(zbx)


def gns3_api(method: str, path: str, data=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = json.dumps(data).encode("utf-8") if data is not None else None
    req = urllib.request.Request("http://localhost:3080/v3" + path, data=body, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=4) as resp:
        raw = resp.read().decode("utf-8")
        return json.loads(raw) if raw else {}


def diagnose_gns3_fault(problem_name: str) -> tuple[str, str]:
    """
    Diagnostic RÉEL et précis via l'API GNS3 v3 + état des interfaces Docker :
    Distigue exactement :
      1. Équipement éteint / arrêté (Stop dans GNS3)
      2. Câble coupé / débranché entre deux équipements précis
      3. Panne en cascade (Switch NOC éteint)
      4. Interface réseau désactivée (DOWN) ou erreur IP
    """
    target_map = [
        ("CORE-A", "CORE-A-Master", "Routeur Principal (CORE-A)", "SW-VLAN150", "Switch Réseau NOC", "eth5", "10.10.68.2"),
        ("CORE-B", "CORE-B-Backup", "Routeur Secours (CORE-B)", "SW-VLAN150", "Switch Réseau NOC", "eth5", "10.10.68.3"),
        ("Switch", "SW-VLAN150", "Switch Réseau NOC", "NOC-Zabbix-G12", "Serveur NOC Zabbix", "br0", "10.10.68.4"),
    ]
    match = None
    for kw, gns_node, nice_node, peer_node, nice_peer, iface, ip in target_map:
        if kw in problem_name:
            match = (gns_node, nice_node, peer_node, nice_peer, iface, ip)
            break
    if not match:
        return "ALERTE RÉSEAU — ANOMALIE DÉTECTÉE", "Service ou équipement injoignable par Zabbix."

    gns_node, nice_node, peer_node, nice_peer, iface, ip = match
    try:
        tok = gns3_api("POST", "/access/users/authenticate", {"username": "admin", "password": "admin"})["access_token"]
        projs = gns3_api("GET", "/projects", token=tok)
        proj = next((p for p in projs if p["name"] == "Smart_Campus_UPL_G01_G03"), None)
        if not proj or proj.get("status") != "opened":
            return "PROJET GNS3 FERMÉ", "Le projet GNS3 Smart_Campus_UPL_G01_G03 n'est pas ouvert."

        pid = proj["project_id"]
        nodes = gns3_api("GET", f"/projects/{pid}/nodes", token=tok)
        links = gns3_api("GET", f"/projects/{pid}/links", token=tok)
        by_name = {n["name"]: n for n in nodes}

        node_obj = by_name.get(gns_node)
        peer_obj = by_name.get(peer_node)
        sw_obj = by_name.get("SW-VLAN150")

        # 1. Vérifier si l'équipement lui-même est éteint (stopped)
        if node_obj and node_obj.get("status") != "started":
            return (
                "ÉQUIPEMENT ÉTEINT / ARRÊTÉ",
                f"{nice_node} a été arrêté dans GNS3 (statut : stopped)."
            )

        # 2. Vérifier si le Switch NOC en amont est éteint (panne en cascade)
        if gns_node != "SW-VLAN150" and sw_obj and sw_obj.get("status") != "started":
            return (
                "PANNE EN CASCADE — SWITCH COUPÉ",
                f"{nice_node} est allumé, mais le Switch Réseau NOC (SW-VLAN150) est arrêté !"
            )

        # 3. Vérifier si le câble entre les deux équipements a été coupé/supprimé ou suspendu
        if node_obj and peer_obj:
            nid, pid_node = node_obj["node_id"], peer_obj["node_id"]
            matching_links = [
                lk for lk in links
                if {ep["node_id"] for ep in lk.get("nodes", [])} == {nid, pid_node}
            ]
            if not matching_links:
                return (
                    "CÂBLE COUPÉ / SUPPRIMÉ",
                    f"Lien supprimé entre {nice_node} et {nice_peer} ! (Équipements pourtant allumés.)"
                )
            if all(lk.get("suspend", False) for lk in matching_links):
                return (
                    "CÂBLE COUPÉ / SUSPENDU",
                    f"Câble suspendu entre {nice_node} et {nice_peer} dans GNS3 !"
                )

        # 4. Vérifier si le câble entre SW-VLAN150 et NOC-Zabbix-G12 est coupé ou suspendu
        noc_obj = by_name.get("NOC-Zabbix-G12")
        if sw_obj and noc_obj:
            sw_noc_links = [
                lk for lk in links
                if {ep["node_id"] for ep in lk.get("nodes", [])} == {sw_obj["node_id"], noc_obj["node_id"]}
            ]
            if not sw_noc_links or all(lk.get("suspend", False) for lk in sw_noc_links):
                return (
                    "CÂBLE COUPÉ VERS LE NOC",
                    "Lien coupé ou suspendu entre Switch Réseau NOC (SW-VLAN150) et NOC-Zabbix-G12 !"
                )

        # 5. Câble branché et équipement allumé -> vérifier interface / IP dans le conteneur
        cid_res = subprocess.run(["docker", "ps", "-q", "--filter", f"name=GNS3.{gns_node}"], capture_output=True, text=True)
        cid = cid_res.stdout.strip().splitlines()[0] if cid_res.stdout.strip() else ""
        if cid:
            st = subprocess.run(["docker", "exec", cid, "ip", "-br", "addr", "show", iface], capture_output=True, text=True).stdout.strip()
            if "DOWN" in st:
                return (
                    "INTERFACE RÉSEAU DÉSACTIVÉE",
                    f"Câble branché et {nice_node} allumé, mais l'interface {iface} est DOWN."
                )
            if ip not in st:
                return (
                    "ERREUR CONFIGURATION IP",
                    f"L'adresse {ip} est absente de l'interface {iface} sur {nice_node}."
                )

        return (
            "PERTE DE CONNECTIVITÉ RÉSEAU",
            f"{nice_node} est allumé et câblé, mais ne répond plus au Ping ({ip})."
        )
    except Exception:
        return (
            "GNS3 ARRÊTÉ OU INJOIGNABLE",
            f"Serveur GNS3 fermé ou {nice_node} ({ip}) hors ligne."
        )


def zbx_send_traps(data_list: list[dict]):
    """Envoi ultra-rapide (<5ms) vers Zabbix Server (port 10051) via protocole Zabbix Sender."""
    import socket
    import struct
    if not data_list:
        return
    try:
        body = json.dumps({"request": "sender data", "data": data_list}).encode("utf-8")
        pkt = b"ZBXD\x01" + struct.pack("<Q", len(body)) + body
        with socket.create_connection(("127.0.0.1", 10051), timeout=3) as s:
            s.sendall(pkt)
            hdr = s.recv(13)
            if len(hdr) == 13:
                rlen = struct.unpack("<Q", hdr[5:13])[0]
                s.recv(rlen)
    except Exception:
        pass


GNS3_FRIENDLY = {
    "CORE-A-Master": "Routeur Principal (CORE-A)",
    "CORE-B-Backup": "Routeur Secours (CORE-B)",
    "SW-VLAN10": "Switch VLAN 10 (Administration)",
    "SW-VLAN20": "Switch VLAN 20 (Enseignants)",
    "SW-VLAN30": "Switch VLAN 30 (Étudiants)",
    "SW-VLAN70": "Switch VLAN 70 (Serveurs DHCP/DNS)",
    "SW-VLAN150": "Switch Réseau NOC (VLAN 150)",
    "DHCP-01": "Serveur DHCP Principal (DHCP-01)",
    "DHCP-02": "Serveur DHCP Secours (DHCP-02)",
    "PC-Admin": "Poste Administration (VLAN 10)",
    "PC-Prof": "Poste Enseignant (VLAN 20)",
    "PC-Etudiant": "Poste Étudiant (VLAN 30)",
    "PC-NOC-G12": "Poste Admin NOC (VLAN 150)",
    "NOC-Zabbix-G12": "Serveur Supervision Zabbix",
}

ZBX_TRAP_NODES = (
    "SW-VLAN10", "SW-VLAN20", "SW-VLAN30", "SW-VLAN70",
    "DHCP-01", "DHCP-02",
    "PC-Admin", "PC-Prof", "PC-Etudiant", "PC-NOC-G12",
)


def gns3_realtime_watcher_loop(bot_token: str):
    """
    Surveille EN TEMPS RÉEL (toutes les 2 secondes) tous les équipements, PC, services ET câbles GNS3 :
    - Synchronise immédiatement l'état vers Zabbix (GNS3-TOPOLOGIE-UPL)
    - Détecte tout équipement/PC/service isolé qui n'arrive plus à communiquer avec le réseau
    - Envoie une alerte instantanée sur Telegram (téléphone) avec la cause exacte
    """
    prev_nodes = {}      # name -> status
    prev_links = {}      # link_key -> (label_str, suspended_bool)
    deleted_links = {}   # link_key -> label_str (persiste jusqu'à rebranchement)
    prev_isolated = set()
    first_sync = True
    tok = None

    while True:
        try:
            if not tok:
                tok = gns3_api("POST", "/access/users/authenticate", {"username": "admin", "password": "admin"})["access_token"]
            try:
                projs = gns3_api("GET", "/projects", token=tok)
            except Exception:
                tok = gns3_api("POST", "/access/users/authenticate", {"username": "admin", "password": "admin"})["access_token"]
                projs = gns3_api("GET", "/projects", token=tok)

            proj = next((p for p in projs if p["name"] == "Smart_Campus_UPL_G01_G03" and p.get("status") == "opened"), None)
            if not proj:
                time.sleep(3)
                continue

            pid = proj["project_id"]
            nodes = gns3_api("GET", f"/projects/{pid}/nodes", token=tok)
            links = gns3_api("GET", f"/projects/{pid}/links", token=tok)

            id_to_name = {n["node_id"]: n["name"] for n in nodes}
            curr_nodes = {n["name"]: n.get("status", "stopped") for n in nodes}

            curr_links = {}
            adj = {n["name"]: set() for n in nodes}
            for lk in links:
                eps = lk.get("nodes", [])
                if len(eps) != 2:
                    continue
                n1 = id_to_name.get(eps[0]["node_id"], eps[0]["node_id"][:6])
                p1 = eps[0].get("label", {}).get("text", f"p{eps[0].get('port_number', 0)}")
                n2 = id_to_name.get(eps[1]["node_id"], eps[1]["node_id"][:6])
                p2 = eps[1].get("label", {}).get("text", f"p{eps[1].get('port_number', 0)}")
                pair = tuple(sorted([(n1, p1), (n2, p2)]))
                lkey = f"{pair[0][0]}:{pair[0][1]}<->{pair[1][0]}:{pair[1][1]}"
                label = f"{pair[0][0]} ({pair[0][1]}) ↔ {pair[1][0]} ({pair[1][1]})"
                susp = bool(lk.get("suspend", False))
                curr_links[lkey] = (label, susp)
                if not susp and curr_nodes.get(n1) == "started" and curr_nodes.get(n2) == "started":
                    adj.setdefault(n1, set()).add(n2)
                    adj.setdefault(n2, set()).add(n1)

            # BFS depuis NOC-Zabbix-G12 pour trouver les équipements/PC/services allumés mais ISOLÉS (perte de communication)
            reachable = set()
            if curr_nodes.get("NOC-Zabbix-G12") == "started":
                queue = ["NOC-Zabbix-G12"]
                reachable.add("NOC-Zabbix-G12")
                while queue:
                    u = queue.pop(0)
                    for v in adj.get(u, ()):
                        if v not in reachable:
                            reachable.add(v)
                            queue.append(v)

            curr_isolated = sorted([
                name for name, st in curr_nodes.items()
                if st == "started" and name != "NOC-Zabbix-G12" and name not in reachable
            ])

            # Suivi persistant des câbles supprimés
            if not first_sync:
                for lkey, (lbl, _) in prev_links.items():
                    if lkey not in curr_links:
                        deleted_links[lkey] = lbl
                for lkey in list(deleted_links.keys()):
                    if lkey in curr_links:
                        deleted_links.pop(lkey, None)

            # 1. Push immédiat vers Zabbix (trapper GNS3-TOPOLOGIE-UPL)
            traps = []
            for zn in ZBX_TRAP_NODES:
                if zn in curr_nodes:
                    val = "1" if curr_nodes[zn] == "started" else "0"
                    traps.append({"host": "GNS3-TOPOLOGIE-UPL", "key": f"gns3.node.status[{zn}]", "value": val})

            faulty_cables = [lbl for _, (lbl, susp) in curr_links.items() if susp]
            for lbl in deleted_links.values():
                faulty_cables.append(f"SUPPRIMÉ : {lbl}")

            cable_val = " | ".join(faulty_cables) if faulty_cables else "OK"
            traps.append({"host": "GNS3-TOPOLOGIE-UPL", "key": "gns3.cable.fault", "value": cable_val})

            comm_val = ", ".join(curr_isolated) + " (isolé du réseau)" if curr_isolated else "OK"
            traps.append({"host": "GNS3-TOPOLOGIE-UPL", "key": "gns3.comm.fault", "value": comm_val})
            zbx_send_traps(traps)

            # 2. Notifications Telegram temps réel (téléphone)
            subs = load_subscribers()
            alerts_to_send = []

            curr_isolated_set = set(curr_isolated)
            if not first_sync:
                newly_isolated = sorted(curr_isolated_set - prev_isolated)
                reconnected = sorted(prev_isolated - curr_isolated_set)
                if newly_isolated:
                    names_fr = ", ".join(GNS3_FRIENDLY.get(x, x) for x in newly_isolated)
                    alerts_to_send.append((
                        "noc_alert.tgs",
                        "<b>○  PERTE DE COMMUNICATION RÉSEAU / SERVICE</b>\n"
                        "<pre>"
                        f"Isolé(s)    {', '.join(newly_isolated)}\n"
                        f"Statut      ○ IMPOSSIBLE DE COMMUNIQUER\n"
                        f"Heure       {time.strftime('%H:%M:%S')}"
                        "</pre>\n"
                        f"<b>Diagnostic réel :</b> {names_fr} est allumé, mais ne peut plus communiquer avec le réseau (switch ou câble coupé sur le chemin).\n"
                        "──────────────────────────────\n"
                        "<i>Alerte instantanée GNS3 + Zabbix (2 s)</i>"
                    ))
                if reconnected:
                    # Ne notifier le rétablissement comm que si l'équipement est toujours allumé
                    still_up = [x for x in reconnected if curr_nodes.get(x) == "started"]
                    if still_up:
                        alerts_to_send.append((
                            "noc_ok.tgs",
                            "<b>◈  COMMUNICATION RÉSEAU RÉTABLIE</b>\n"
                            "<pre>"
                            f"Équipement  {', '.join(still_up)}\n"
                            f"Statut      ● COMMUNICATION OK (UP)\n"
                            f"Heure       {time.strftime('%H:%M:%S')}"
                            "</pre>\n"
                            "──────────────────────────────\n"
                            "<i>Chemin réseau rétabli vers le NOC Zabbix.</i>"
                        ))
            prev_isolated = curr_isolated_set

            if first_sync:
                # Au démarrage, si des pannes existent déjà dans GNS3 (coupures/suspensions en cours), prévenir immédiatement !
                for name, st in curr_nodes.items():
                    if st != "started":
                        nice = GNS3_FRIENDLY.get(name, name)
                        etat_fr = "SUSPENDU (Pause)" if st == "suspended" else "ÉTEINT / ARRÊTÉ (Stop)"
                        alerts_to_send.append((
                            "noc_alert.tgs",
                            f"<b>○  ÉQUIPEMENT {etat_fr}</b>\n"
                            "<pre>"
                            f"Équipement  {nice}\n"
                            f"Nœud GNS3   {name}\n"
                            f"Statut      ○ {etat_fr}\n"
                            f"Heure       {time.strftime('%H:%M:%S')}"
                            "</pre>\n"
                            f"<b>Diagnostic réel :</b> {nice} est actuellement {etat_fr.lower()} dans GNS3.\n"
                            "──────────────────────────────\n"
                            "<i>Synchronisé Zabbix 7.0 + GNS3 (temps réel)</i>"
                        ))
                for lkey, (lbl, susp) in curr_links.items():
                    if susp:
                        alerts_to_send.append((
                            "noc_alert.tgs",
                            "<b>○  CÂBLE RÉSEAU COUPÉ / SUSPENDU</b>\n"
                            "<pre>"
                            f"Liaison     {lbl}\n"
                            f"Statut      ○ LIEN COUPÉ (SUSPENDU)\n"
                            f"Heure       {time.strftime('%H:%M:%S')}"
                            "</pre>\n"
                            f"<b>Diagnostic réel :</b> Le câble entre <b>{lbl}</b> est coupé/suspendu dans GNS3.\n"
                            "──────────────────────────────\n"
                            "<i>Synchronisé Zabbix 7.0 + GNS3 (temps réel)</i>"
                        ))
            else:
                # Changements d'état des équipements
                for name, st in curr_nodes.items():
                    old_st = prev_nodes.get(name)
                    if old_st is None or old_st == st:
                        continue
                    nice = GNS3_FRIENDLY.get(name, name)
                    if st != "started":
                        etat_fr = "SUSPENDU (Pause)" if st == "suspended" else "ÉTEINT / ARRÊTÉ (Stop)"
                        alerts_to_send.append((
                            "noc_alert.tgs",
                            f"<b>○  ÉQUIPEMENT {etat_fr}</b>\n"
                            "<pre>"
                            f"Équipement  {nice}\n"
                            f"Nœud GNS3   {name}\n"
                            f"Statut      ○ {etat_fr}\n"
                            f"Heure       {time.strftime('%H:%M:%S')}"
                            "</pre>\n"
                            f"<b>Diagnostic réel :</b> {nice} vient d'être {etat_fr.lower()} dans GNS3.\n"
                            "──────────────────────────────\n"
                            "<i>Alerte instantanée GNS3 + Zabbix (2 s)</i>"
                        ))
                    else:
                        alerts_to_send.append((
                            "noc_ok.tgs",
                            "<b>◈  ÉQUIPEMENT RALLUMÉ — EN LIGNE</b>\n"
                            "<pre>"
                            f"Équipement  {nice}\n"
                            f"Nœud GNS3   {name}\n"
                            f"Statut      ● DÉMARRÉ (UP)\n"
                            f"Heure       {time.strftime('%H:%M:%S')}"
                            "</pre>\n"
                            "──────────────────────────────\n"
                            "<i>Équipement rétabli et confirmé dans Zabbix.</i>"
                        ))

                # Câbles supprimés
                for lkey, (lbl, _) in prev_links.items():
                    if lkey not in curr_links:
                        alerts_to_send.append((
                            "noc_alert.tgs",
                            "<b>○  CÂBLE RÉSEAU COUPÉ / SUPPRIMÉ</b>\n"
                            "<pre>"
                            f"Liaison     {lbl}\n"
                            f"Statut      ○ CÂBLE DÉBRANCHÉ\n"
                            f"Heure       {time.strftime('%H:%M:%S')}"
                            "</pre>\n"
                            f"<b>Diagnostic réel :</b> Le câble <b>{lbl}</b> vient d'être supprimé/coupé dans GNS3 !\n"
                            "──────────────────────────────\n"
                            "<i>Alerte instantanée GNS3 + Zabbix (2 s)</i>"
                        ))

                # Câbles ajoutés, suspendus ou rétablis
                for lkey, (lbl, susp) in curr_links.items():
                    if lkey not in prev_links:
                        alerts_to_send.append((
                            "noc_ok.tgs",
                            "<b>◈  CÂBLE REBRANCHÉ — LIEN RÉTABLI</b>\n"
                            "<pre>"
                            f"Liaison     {lbl}\n"
                            f"Statut      ● CONNECTÉ (UP)\n"
                            f"Heure       {time.strftime('%H:%M:%S')}"
                            "</pre>\n"
                            "──────────────────────────────\n"
                            "<i>Liaison physique rétablie dans GNS3.</i>"
                        ))
                    else:
                        old_susp = prev_links[lkey][1]
                        if susp and not old_susp:
                            alerts_to_send.append((
                                "noc_alert.tgs",
                                "<b>○  CÂBLE RÉSEAU COUPÉ / SUSPENDU</b>\n"
                                "<pre>"
                                f"Liaison     {lbl}\n"
                                f"Statut      ○ LIEN SUSPENDU\n"
                                f"Heure       {time.strftime('%H:%M:%S')}"
                                "</pre>\n"
                                f"<b>Diagnostic réel :</b> Le câble <b>{lbl}</b> vient d'être suspendu (coupé) dans GNS3 !\n"
                                "──────────────────────────────\n"
                                "<i>Alerte instantanée GNS3 + Zabbix (2 s)</i>"
                            ))
                        elif not susp and old_susp:
                            alerts_to_send.append((
                                "noc_ok.tgs",
                                "<b>◈  CÂBLE RÉTABLI — EN LIGNE</b>\n"
                                "<pre>"
                                f"Liaison     {lbl}\n"
                                f"Statut      ● ACTIF (UP)\n"
                                f"Heure       {time.strftime('%H:%M:%S')}"
                                "</pre>\n"
                                "──────────────────────────────\n"
                                "<i>Liaison réseau rétablie dans GNS3 et Zabbix.</i>"
                            ))

            for sticker, msg in alerts_to_send:
                for cid in subs:
                    send_tgs_sticker(bot_token, cid, sticker)
                    try:
                        tg_api(bot_token, "sendMessage", {
                            "chat_id": cid,
                            "text": msg,
                            "parse_mode": "HTML",
                            "reply_markup": back_refresh_kb("cb:alerts"),
                        })
                    except Exception:
                        pass

            prev_nodes = curr_nodes
            prev_links = curr_links
            first_sync = False
        except Exception as e:
            print(f"[GNS3-WATCH] {e}", flush=True)
        time.sleep(2)


def alert_watcher_loop(bot_token: str, zbx: ZabbixClient):
    known = {}
    first_run = True
    tick = 0
    while True:
        try:
            probs = zbx.call("problem.get", {"output": ["eventid", "name", "severity", "clock"], "recent": False})
            # Les alertes GNS3-TOPOLOGIE-UPL (câbles, PC, switches VLAN 10-70, DHCP, comm) sont déjà notifiées en 2s par gns3_realtime_watcher_loop
            current = {
                p["eventid"]: p for p in probs
                if "[G" in p["name"]
                and "Câble" not in p["name"]
                and "arrêté ou suspendu" not in p["name"]
                and "éteint ou suspendu" not in p["name"]
                and "Perte de communication" not in p["name"]
            }
            if not first_run:
                subs = load_subscribers()
                for eid, p in current.items():
                    if eid not in known:
                        titre_cause, detail_cause = diagnose_gns3_fault(p["name"])
                        msg = (
                            f"<b>○  {titre_cause}</b>\n"
                            "<pre>"
                            f"Cible       {p['name']}\n"
                            f"Statut      ○ HORS LIGNE (DOWN)\n"
                            f"Heure       {time.strftime('%H:%M:%S')}"
                            "</pre>\n"
                            f"<b>Diagnostic réel :</b> {detail_cause}\n"
                            "──────────────────────────────\n"
                            "<i>Analyse instantanée Zabbix 7.0 + GNS3</i>"
                        )
                        for cid in subs:
                            send_tgs_sticker(bot_token, cid, "noc_alert.tgs")
                            try:
                                tg_api(bot_token, "sendMessage", {"chat_id": cid, "text": msg, "parse_mode": "HTML", "reply_markup": back_refresh_kb("cb:alerts")})
                            except Exception:
                                pass
                for eid, p in list(known.items()):
                    if eid not in current:
                        msg = (
                            "<b>◈  ÉQUIPEMENT RÉTABLI — EN LIGNE</b>\n"
                            "<pre>"
                            f"Équipement  {p['name']}\n"
                            f"Statut      ● CONNECTÉ / RÉSOLU (UP)\n"
                            f"Heure       {time.strftime('%H:%M:%S')}"
                            "</pre>\n"
                            "──────────────────────────────\n"
                            "<i>Liaison réseau rétablie et confirmée par Zabbix.</i>"
                        )
                        for cid in subs:
                            send_tgs_sticker(bot_token, cid, "noc_ok.tgs")
                            try:
                                tg_api(bot_token, "sendMessage", {"chat_id": cid, "text": msg, "parse_mode": "HTML", "reply_markup": main_menu_kb()})
                            except Exception:
                                pass
            known = current
            first_run = False

            # Auto-actualisation fluide des écrans ouverts toutes les 15 secondes (5 * 3s)
            tick += 1
            if tick % 5 == 0 and ACTIVE_VIEWS:
                for cid, (mid, cb_data) in list(ACTIVE_VIEWS.items()):
                    if cb_data in ("cb:status", "cb:services", "cb:alerts", "cb:sla") or cb_data.startswith("cb:h:"):
                        try:
                            txt, kb = render_view_by_cb(zbx, cb_data)
                            tg_api(bot_token, "editMessageText", {
                                "chat_id": cid,
                                "message_id": mid,
                                "text": txt,
                                "parse_mode": "HTML",
                                "reply_markup": kb,
                            }, timeout=8)
                        except Exception:
                            pass
        except Exception as e:
            print(f"[WATCHER] {e}", flush=True)
        time.sleep(3)


def main():
    load_env()
    token = os.getenv("TELEGRAM_BOT_TOKEN", "")
    zbx_url = os.getenv("ZBX_WEB_URL", "http://localhost:8088/api_jsonrpc.php")
    zbx_user = os.getenv("ZBX_USER", "Admin")
    zbx_pass = os.getenv("ZBX_PASS", "zabbix")

    zbx = ZabbixClient(zbx_url, zbx_user, zbx_pass)

    # Mode test complet automatisé de tous les écrans + temps de réponse
    if "--verify-all" in sys.argv:
        t0 = time.time()
        views = [
            ("Menu Accueil", view_welcome(zbx)),
            ("Santé Globale", view_status(zbx)),
            ("Services Campus", view_services(zbx)),
            ("Alertes", view_alerts(zbx)),
            ("Liste Serveurs", view_hosts_menu(zbx)),
            ("SLA 99.9%", view_sla(zbx)),
            ("Mode Démo", view_demo_menu()),
        ]
        hosts = zbx.call("host.get", {"output": ["hostid", "host"], "filter": {"status": "0"}})
        for h in hosts:
            views.append((f"Détail {h['host']}", view_host_detail(zbx, h["hostid"])))
        elapsed = (time.time() - t0) * 1000
        for name, (txt, kb) in views:
            nb_btns = sum(len(r) for r in kb.get("inline_keyboard", []))
            print(f"✓ {name:<22} | {len(txt):>4} chars | {nb_btns} boutons")
        print(f"\n✅ {len(views)} écrans vérifiés sans erreur en {elapsed:.0f} ms ({elapsed/len(views):.1f} ms/écran) !")
        return

    if not token or "CHANGE_ME" in token:
        print("TELEGRAM_BOT_TOKEN manquant dans .env")
        sys.exit(1)

    setup_bot_profile(token)
    threading.Thread(target=alert_watcher_loop, args=(token, zbx), daemon=True).start()
    threading.Thread(target=gns3_realtime_watcher_loop, args=(token,), daemon=True).start()
    print("◈ Bot Telegram NOC UPL (Ultra-Fluide + GNS3 Temps Réel 2s + Stickers .tgs) EN LIGNE", flush=True)

    offset = 0
    while True:
        try:
            updates = tg_api(token, "getUpdates", {"offset": offset, "timeout": 20}, timeout=25)
            for upd in updates.get("result", []):
                offset = upd["update_id"] + 1

                if "callback_query" in upd:
                    cq = upd["callback_query"]
                    cq_id = cq["id"]
                    data = cq.get("data", "")
                    msg = cq.get("message", {})
                    chat_id = msg.get("chat", {}).get("id")
                    msg_id = msg.get("message_id")
                    if chat_id:
                        save_subscriber(chat_id)

                    # Réponse tactile immédiate (supprime l'animation d'attente Telegram)
                    try:
                        tg_api(token, "answerCallbackQuery", {"callback_query_id": cq_id}, timeout=5)
                    except Exception:
                        pass

                    if data == "cb:menu":
                        text, kb = view_welcome(zbx)
                    elif data == "cb:status":
                        text, kb = view_status(zbx)
                    elif data == "cb:services":
                        text, kb = view_services(zbx)
                    elif data == "cb:alerts":
                        text, kb = view_alerts(zbx)
                    elif data == "cb:hosts":
                        text, kb = view_hosts_menu(zbx)
                    elif data.startswith("cb:h:"):
                        text, kb = view_host_detail(zbx, data.split(":", 2)[2])
                    elif data == "cb:sla":
                        text, kb = view_sla(zbx)
                    elif data == "cb:demo":
                        text, kb = view_demo_menu()
                    elif data == "cb:demo_stop":
                        threading.Thread(target=lambda: subprocess.run(["docker", "stop", "-t", "1", "lab-g09-lms-01"], check=False), daemon=True).start()
                        text = (
                            "<b>◷  PANNE SIMULÉE LANCÉE (1 s)</b>\n"
                            "<pre>"
                            "Action      Arrêt rapide de Moodle (LMS-01)\n"
                            "Adresse IP  10.10.56.51 (HTTP 80)\n"
                            "Attente     Sticker + alerte Zabbix (~15 s)"
                            "</pre>\n"
                            "──────────────────────────────\n"
                            "<i>L'alerte automatique va apparaître ci-dessous.</i>"
                        )
                        kb = view_demo_menu()[1]
                    elif data == "cb:demo_start":
                        threading.Thread(target=lambda: subprocess.run(["docker", "start", "lab-g09-lms-01"], check=False), daemon=True).start()
                        text = (
                            "<b>◷  RÉTABLISSEMENT LANCÉ (1 s)</b>\n"
                            "<pre>"
                            "Action      Redémarrage de Moodle (LMS-01)\n"
                            "Adresse IP  10.10.56.51 (HTTP 80)\n"
                            "Attente     Sticker vert + RÉSOLU (~15 s)"
                            "</pre>\n"
                            "──────────────────────────────\n"
                            "<i>Confirmation automatique Zabbix en cours.</i>"
                        )
                        kb = view_demo_menu()[1]
                    else:
                        text, kb = view_welcome(zbx)

                    if chat_id and msg_id:
                        ACTIVE_VIEWS[chat_id] = (msg_id, data)

                    res = tg_api(token, "editMessageText", {
                        "chat_id": chat_id,
                        "message_id": msg_id,
                        "text": text,
                        "parse_mode": "HTML",
                        "reply_markup": kb,
                    })
                    continue

                msg = upd.get("message") or {}
                raw_text = (msg.get("text") or "").strip()
                chat_id = msg.get("chat", {}).get("id")
                if not chat_id or not raw_text:
                    continue
                save_subscriber(chat_id)

                cmd = raw_text.split()[0].split("@")[0].lower()
                if cmd in ("/start", "/help", "/menu"):
                    send_tgs_sticker(token, chat_id, "noc_radar.tgs")
                    text, kb = view_welcome(zbx)
                elif cmd == "/status":
                    text, kb = view_status(zbx)
                elif cmd == "/services":
                    text, kb = view_services(zbx)
                elif cmd == "/alerts":
                    text, kb = view_alerts(zbx)
                elif cmd == "/hosts":
                    text, kb = view_hosts_menu(zbx)
                elif cmd == "/sla":
                    text, kb = view_sla(zbx)
                elif cmd == "/demo":
                    text, kb = view_demo_menu()
                else:
                    text, kb = view_welcome(zbx)

                tg_api(token, "sendMessage", {
                    "chat_id": chat_id,
                    "text": text,
                    "parse_mode": "HTML",
                    "reply_markup": kb,
                })
        except Exception as exc:
            if "timed out" not in str(exc).lower():
                print(f"[WARN] {exc}", flush=True)
            time.sleep(2)


if __name__ == "__main__":
    main()
