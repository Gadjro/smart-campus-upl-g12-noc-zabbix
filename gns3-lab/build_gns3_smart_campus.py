#!/usr/bin/env python3
"""
SMART CAMPUS UPL — Constructeur Automatique GNS3 v3
Construit proprement dans GNS3 (http://localhost:3080/v3) :
  - Groupe 01 : Cœur redondant CORE-A & CORE-B (FRRouting OSPF + VRRP + Inter-VLAN + Relais DHCP)
  - Groupe 03 : Serveurs Kea DHCP HA Hot-Standby (DHCP-01 10.10.56.11 & DHCP-02 10.10.56.12)
  - Décorations visuelles colorées et encadrées pour chaque VLAN + 5 Switchs + 4 PC clients VPCS
"""

import json
import subprocess
import time
import urllib.request
import urllib.error

GNS3_URL = "http://localhost:3080/v3"
PROJECT_NAME = "Smart_Campus_UPL_G01_G03"


def api(method: str, path: str, data=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = json.dumps(data).encode("utf-8") if data is not None else None
    req = urllib.request.Request(GNS3_URL + path, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"HTTP {e.code} {method} {path}: {err_body}") from e


def make_zone_svg(w: int, h: int, title: str, subtitle: str, bg: str, border: str, title_bg: str):
    return (
        f'<svg width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg">'
        f'<rect x="2" y="2" width="{w-4}" height="{h-4}" rx="12" ry="12" '
        f'fill="{bg}" fill-opacity="0.92" stroke="{border}" stroke-width="2.5"/>'
        f'<rect x="2" y="2" width="{w-4}" height="44" rx="10" ry="10" fill="{title_bg}"/>'
        f'<rect x="2" y="34" width="{w-4}" height="12" fill="{title_bg}"/>'
        f'<text x="{w//2}" y="21" text-anchor="middle" font-family="Sans-Serif" '
        f'font-size="11" font-weight="bold" fill="#ffffff">{title}</text>'
        f'<text x="{w//2}" y="38" text-anchor="middle" font-family="Sans-Serif" '
        f'font-size="9.5" fill="#e2e8f0">{subtitle}</text>'
        f'</svg>'
    )


def make_banner_svg(w: int, h: int, title: str, subtitle: str):
    return (
        f'<svg width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg">'
        f'<rect x="0" y="0" width="{w}" height="{h}" rx="10" ry="10" fill="#0f172a"/>'
        f'<text x="{w//2}" y="26" text-anchor="middle" font-family="Sans-Serif" '
        f'font-size="15" font-weight="bold" fill="#ffffff">{title}</text>'
        f'<text x="{w//2}" y="46" text-anchor="middle" font-family="Sans-Serif" '
        f'font-size="10.5" fill="#5eead4">{subtitle}</text>'
        f'</svg>'
    )


def ensure_template(token: str, name: str, image: str, adapters: int, symbol: str, category: str):
    templates = api("GET", "/templates", token=token)
    for t in templates:
        if t.get("name") == name:
            return t["template_id"]
    payload = {
        "name": name,
        "template_type": "docker",
        "compute_id": "local",
        "image": image,
        "adapters": adapters,
        "start_command": "",
        "console_type": "telnet",
        "symbol": symbol,
        "category": category,
        "extra_volumes": ["/etc"],
    }
    created = api("POST", "/templates", data=payload, token=token)
    return created["template_id"]


def build():
    # 1. Authenticate
    auth = api("POST", "/access/users/authenticate", {"username": "admin", "password": "admin"})
    token = auth["access_token"]
    print("✓ Connecté à GNS3 v3 API")

    # 2. Ensure Docker templates exist
    tpl_router = ensure_template(
        token,
        name="UPL-FRR-Router",
        image="upl-frr-router:latest",
        adapters=6,
        symbol=":/symbols/classic/router.svg",
        category="router",
    )
    tpl_dhcp = ensure_template(
        token,
        name="UPL-Kea-DHCP-HA",
        image="upl-kea-dhcp:latest",
        adapters=1,
        symbol=":/symbols/classic/server.svg",
        category="guest",
    )
    tpl_switch = ensure_template(
        token,
        name="UPL-L2-Switch",
        image="upl-switch:latest",
        adapters=6,
        symbol=":/symbols/classic/ethernet_switch.svg",
        category="switch",
    )
    print(f"✓ Templates prêts : Router={tpl_router}, DHCP={tpl_dhcp}, Switch={tpl_switch}")

    # 3. Delete existing project with same name if present, then create fresh
    projects = api("GET", "/projects", token=token)
    for p in projects:
        if p.get("name") == PROJECT_NAME:
            try:
                api("POST", f"/projects/{p['project_id']}/close", token=token)
            except Exception:
                pass
            api("DELETE", f"/projects/{p['project_id']}", token=token)
            print(f"✓ Ancien projet {PROJECT_NAME} remplacé")

    proj = api(
        "POST",
        "/projects",
        {"name": PROJECT_NAME, "scene_width": 2000, "scene_height": 1200, "show_grid": False},
        token=token,
    )
    pid = proj["project_id"]
    print(f"✓ Projet créé : {PROJECT_NAME} ({pid})")

    # 4. Draw color-coded VLAN frames and header banner (z=0 so behind nodes)
    drawings = [
        (-635, -455, make_banner_svg(
            1270, 58,
            "SMART CAMPUS UPL — GROUPE 01 (CŒUR OSPF · VRRP · INTER-VLAN) & GROUPE 03 (KEA DHCP HA)",
            "Référentiel Officiel campus.test · Redondance Active/Standby · Relais DHCP · Prêt pour intégration NOC G12 (VLAN 150)"
        )),
        (-340, -375, make_zone_svg(
            680, 215,
            "GROUPE 01 · CŒUR DE RÉSEAU REDONDANT",
            "FRRouting OSPF Area 0 (10.255.0.0/30) · VRRP VIP .1 · Relais DHCP vers 10.10.56.11 & .12",
            "#eff6ff", "#1d4ed8", "#1e3a8a"
        )),
        (-635, -110, make_zone_svg(
            230, 355,
            "VLAN 10 · ADMINISTRATION",
            "10.10.10.0/24 · GW VRRP .10.1",
            "#eef2ff", "#4f46e5", "#3730a3"
        )),
        (-385, -110, make_zone_svg(
            230, 355,
            "VLAN 20 · ENSEIGNANTS",
            "10.10.20.0/24 · GW VRRP .20.1",
            "#faf5ff", "#7e22ce", "#6b21a8"
        )),
        (-135, -110, make_zone_svg(
            230, 355,
            "VLAN 30 · ÉTUDIANTS",
            "10.10.32.0/20 · GW VRRP .32.1",
            "#ecfeff", "#0891b2", "#155e75"
        )),
        (115, -110, make_zone_svg(
            280, 355,
            "VLAN 70 · SERVEURS (G03 DHCP HA)",
            "10.10.56.0/24 · DHCP-01 .11 & DHCP-02 .12",
            "#ecfdf5", "#059669", "#065f46"
        )),
        (415, -110, make_zone_svg(
            220, 355,
            "VLAN 150 · SUPERVISION NOC",
            "10.10.68.0/24 · GW .68.1 (G12)",
            "#fffbeb", "#d97706", "#b45309"
        )),
    ]
    for x, y, svg in drawings:
        api("POST", f"/projects/{pid}/drawings", {"svg": svg, "x": x, "y": y, "z": 0}, token=token)
    print(f"✓ {len(drawings)} cadres décoratifs VLAN ajoutés")

    # 5. Create nodes
    def add_tpl_node(tpl_id, name, x, y):
        node = api("POST", f"/projects/{pid}/templates/{tpl_id}", {"x": x, "y": y, "compute_id": "local"}, token=token)
        api("PUT", f"/projects/{pid}/nodes/{node['node_id']}", {"name": name}, token=token)
        return node["node_id"]

    def add_builtin(node_type, name, x, y, symbol=None):
        payload = {"name": name, "node_type": node_type, "compute_id": "local", "x": x, "y": y}
        if symbol:
            payload["symbol"] = symbol
        node = api("POST", f"/projects/{pid}/nodes", payload, token=token)
        return node["node_id"]

    core_a = add_tpl_node(tpl_router, "CORE-A-Master", -210, -275)
    core_b = add_tpl_node(tpl_router, "CORE-B-Backup", 140, -275)

    sw10 = add_tpl_node(tpl_switch, "SW-VLAN10", -555, -15)
    sw20 = add_tpl_node(tpl_switch, "SW-VLAN20", -305, -15)
    sw30 = add_tpl_node(tpl_switch, "SW-VLAN30", -55, -15)
    sw70 = add_tpl_node(tpl_switch, "SW-VLAN70", 220, -15)
    sw150 = add_tpl_node(tpl_switch, "SW-VLAN150", 490, -15)

    pc_admin = add_builtin("vpcs", "PC-Admin", -555, 140)
    pc_prof = add_builtin("vpcs", "PC-Prof", -305, 140)
    pc_etud = add_builtin("vpcs", "PC-Etudiant", -55, 140)
    dhcp1 = add_tpl_node(tpl_dhcp, "DHCP-01", 145, 140)
    dhcp2 = add_tpl_node(tpl_dhcp, "DHCP-02", 295, 140)
    pc_noc = add_builtin("vpcs", "PC-NOC-G12", 490, 140)

    print("✓ Tous les équipements placés (2 Routeurs Cœur, 5 Switchs, 2 Kea DHCP HA, 4 PC)")

    # 6. Wire links
    def link(n1, a1, p1, n2, a2, p2):
        api("POST", f"/projects/{pid}/links", {
            "nodes": [
                {"node_id": n1, "adapter_number": a1, "port_number": p1},
                {"node_id": n2, "adapter_number": a2, "port_number": p2},
            ]
        }, token=token)

    # Inter-core OSPF link (eth0 <-> eth0)
    link(core_a, 0, 0, core_b, 0, 0)

    # CORE-A & CORE-B to all 5 VLAN switches (switch adapters 0 & 1)
    for adapter_idx, sw in [(1, sw10), (2, sw20), (3, sw30), (4, sw70), (5, sw150)]:
        link(core_a, adapter_idx, 0, sw, 0, 0)
        link(core_b, adapter_idx, 0, sw, 1, 0)

    # End devices to switches (switch adapters 2 & 3)
    link(pc_admin, 0, 0, sw10, 2, 0)
    link(pc_prof, 0, 0, sw20, 2, 0)
    link(pc_etud, 0, 0, sw30, 2, 0)
    link(dhcp1, 0, 0, sw70, 2, 0)
    link(dhcp2, 0, 0, sw70, 3, 0)
    link(pc_noc, 0, 0, sw150, 2, 0)
    print("✓ Tous les câbles tirés proprement")

    # 7. Start all nodes
    api("POST", f"/projects/{pid}/nodes/start", token=token)
    print("✓ Démarrage de tous les nœuds en cours...")
    time.sleep(6)

    # 8. Get Docker container IDs for CORE-A, CORE-B, DHCP-01, DHCP-02 and inject real configs!
    nodes = api("GET", f"/projects/{pid}/nodes", token=token)
    by_name = {n["name"]: n for n in nodes}

    def cid(name):
        return by_name[name]["properties"]["container_id"]

    def docker_write_and_run(container_id: str, script_text: str):
        subprocess.run(
            ["docker", "exec", "-i", container_id, "sh", "-c", "cat > /etc/upl-init.sh && chmod +x /etc/upl-init.sh && /etc/upl-init.sh"],
            input=script_text.encode("utf-8"),
            check=True,
        )

    def router_script(hostname, router_id, oct_last, prio, state):
        return f"""#!/usr/bin/env bash
set -e
hostname {hostname}
sysctl -w net.ipv4.ip_forward=1 >/dev/null 2>&1 || true

# IP Configuration for Inter-Core OSPF & 5 Campus VLANs
ip addr flush dev eth0 || true; ip addr add 10.255.0.{oct_last-1}/30 dev eth0; ip link set eth0 up
ip addr flush dev eth1 || true; ip addr add 10.10.10.{oct_last}/24 dev eth1; ip link set eth1 up
ip addr flush dev eth2 || true; ip addr add 10.10.20.{oct_last}/24 dev eth2; ip link set eth2 up
ip addr flush dev eth3 || true; ip addr add 10.10.32.{oct_last}/20 dev eth3; ip link set eth3 up
ip addr flush dev eth4 || true; ip addr add 10.10.56.{oct_last}/24 dev eth4; ip link set eth4 up
ip addr flush dev eth5 || true; ip addr add 10.10.68.{oct_last}/24 dev eth5; ip link set eth5 up

# FRRouting OSPF Area 0
cat > /etc/frr/frr.conf <<'EOF'
frr defaults traditional
hostname {hostname}
!
router ospf
 ospf router-id {router_id}
 network 10.255.0.0/30 area 0
 network 10.10.10.0/24 area 0
 network 10.10.20.0/24 area 0
 network 10.10.32.0/20 area 0
 network 10.10.56.0/24 area 0
 network 10.10.68.0/24 area 0
 passive-interface eth1
 passive-interface eth2
 passive-interface eth3
 passive-interface eth4
 passive-interface eth5
!
line vty
!
EOF
chown frr:frr /etc/frr/frr.conf
/usr/lib/frr/frrinit.sh restart >/dev/null 2>&1 || true

# VRRP via Keepalived (Virtual Gateways .1 for every VLAN)
cat > /etc/keepalived/keepalived.conf <<'EOF'
global_defs {{
    router_id {hostname}
}}
vrrp_instance VI_VLAN10 {{
    state {state}
    interface eth1
    virtual_router_id 10
    priority {prio}
    advert_int 1
    virtual_ipaddress {{ 10.10.10.1/24 }}
}}
vrrp_instance VI_VLAN20 {{
    state {state}
    interface eth2
    virtual_router_id 20
    priority {prio}
    advert_int 1
    virtual_ipaddress {{ 10.10.20.1/24 }}
}}
vrrp_instance VI_VLAN30 {{
    state {state}
    interface eth3
    virtual_router_id 30
    priority {prio}
    advert_int 1
    virtual_ipaddress {{ 10.10.32.1/20 }}
}}
vrrp_instance VI_VLAN70 {{
    state {state}
    interface eth4
    virtual_router_id 70
    priority {prio}
    advert_int 1
    virtual_ipaddress {{ 10.10.56.1/24 }}
}}
vrrp_instance VI_VLAN150 {{
    state {state}
    interface eth5
    virtual_router_id 150
    priority {prio}
    advert_int 1
    virtual_ipaddress {{ 10.10.68.1/24 }}
}}
EOF
pkill keepalived 2>/dev/null || true
keepalived -f /etc/keepalived/keepalived.conf

# DHCP Relay towards BOTH Kea DHCP HA servers (G03)
pkill dhcp-helper 2>/dev/null || true
dhcp-helper -s 10.10.56.11 -s 10.10.56.12 -b eth4
"""

    def kea_script(hostname, ip_addr, this_server_name):
        kea_cfg = {
            "Dhcp4": {
                "interfaces-config": {"interfaces": ["eth0"]},
                "control-socket": {"socket-type": "unix", "socket-name": "/var/run/kea/kea4-ctrl-socket"},
                "lease-database": {"type": "memfile", "persist": True, "name": "/var/lib/kea/kea-leases4.csv"},
                "valid-lifetime": 3600,
                "renew-timer": 900,
                "rebind-timer": 1800,
                "option-data": [
                    {"name": "domain-name-servers", "data": "10.10.56.21, 10.10.56.22"},
                    {"name": "domain-name", "data": "campus.test"},
                ],
                "hooks-libraries": [
                    {"library": "/usr/lib/kea/hooks/libdhcp_lease_cmds.so"},
                    {
                        "library": "/usr/lib/kea/hooks/libdhcp_ha.so",
                        "parameters": {
                            "high-availability": [{
                                "this-server-name": this_server_name,
                                "mode": "hot-standby",
                                "heartbeat-delay": 5000,
                                "max-response-delay": 10000,
                                "max-ack-delay": 5000,
                                "max-unacked-clients": 1,
                                "peers": [
                                    {"name": "dhcp-01", "url": "http://10.10.56.11:8000/", "role": "primary", "auto-failover": True},
                                    {"name": "dhcp-02", "url": "http://10.10.56.12:8000/", "role": "standby", "auto-failover": True},
                                ],
                            }]
                        },
                    },
                ],
                "subnet4": [
                    {
                        "id": 10, "subnet": "10.10.10.0/24",
                        "pools": [{"pool": "10.10.10.100 - 10.10.10.200"}],
                        "option-data": [{"name": "routers", "data": "10.10.10.1"}],
                    },
                    {
                        "id": 20, "subnet": "10.10.20.0/24",
                        "pools": [{"pool": "10.10.20.100 - 10.10.20.200"}],
                        "option-data": [{"name": "routers", "data": "10.10.20.1"}],
                    },
                    {
                        "id": 30, "subnet": "10.10.32.0/20",
                        "pools": [{"pool": "10.10.32.100 - 10.10.32.250"}],
                        "option-data": [{"name": "routers", "data": "10.10.32.1"}],
                    },
                    {
                        "id": 70, "subnet": "10.10.56.0/24",
                        "pools": [{"pool": "10.10.56.200 - 10.10.56.240"}],
                        "option-data": [{"name": "routers", "data": "10.10.56.1"}],
                    },
                    {
                        "id": 150, "subnet": "10.10.68.0/24",
                        "pools": [{"pool": "10.10.68.100 - 10.10.68.150"}],
                        "option-data": [{"name": "routers", "data": "10.10.68.1"}],
                    },
                ],
            }
        }
        ctrl_cfg = {
            "Control-agent": {
                "http-host": ip_addr,
                "http-port": 8000,
                "control-sockets": {
                    "dhcp4": {"socket-type": "unix", "socket-name": "/var/run/kea/kea4-ctrl-socket"}
                },
            }
        }
        return f"""#!/usr/bin/env bash
set -e
hostname {hostname}
ip addr flush dev eth0 || true
ip addr add {ip_addr}/24 dev eth0
ip link set eth0 up
ip route replace default via 10.10.56.1

cat > /etc/kea/kea-dhcp4.conf <<'EOF'
{json.dumps(kea_cfg, indent=2)}
EOF

cat > /etc/kea/kea-ctrl-agent.conf <<'EOF'
{json.dumps(ctrl_cfg, indent=2)}
EOF

pkill kea-dhcp4 2>/dev/null || true
pkill kea-ctrl-agent 2>/dev/null || true
rm -f /var/run/kea/kea4-ctrl-socket
kea-dhcp4 -c /etc/kea/kea-dhcp4.conf -d >/var/log/kea/dhcp4.log 2>&1 &
sleep 1
kea-ctrl-agent -c /etc/kea/kea-ctrl-agent.conf -d >/var/log/kea/ctrl.log 2>&1 &
"""

    docker_write_and_run(cid("CORE-A-Master"), router_script("CORE-A", "1.1.1.1", 2, 150, "MASTER"))
    print("✓ CORE-A configuré (OSPF + VRRP Master + Relais DHCP)")
    docker_write_and_run(cid("CORE-B-Backup"), router_script("CORE-B", "2.2.2.2", 3, 100, "BACKUP"))
    print("✓ CORE-B configuré (OSPF + VRRP Backup + Relais DHCP)")
    docker_write_and_run(cid("DHCP-01"), kea_script("DHCP-01", "10.10.56.11", "dhcp-01"))
    print("✓ DHCP-01 (10.10.56.11) configuré — Kea DHCPv4 HA Primary")
    docker_write_and_run(cid("DHCP-02"), kea_script("DHCP-02", "10.10.56.12", "dhcp-02"))
    print("✓ DHCP-02 (10.10.56.12) configuré — Kea DHCPv4 HA Standby")

    print("\n🎉 TOPOLOGIE SMART CAMPUS UPL (G01 + G03) PRÊTE DANS GNS3 !")
    print(f"   Ouvre le projet '{PROJECT_NAME}' dans GNS3 (File -> Open project) !")


if __name__ == "__main__":
    build()
