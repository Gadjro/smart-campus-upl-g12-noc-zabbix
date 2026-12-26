#!/usr/bin/env python3
"""Start and configure existing Smart_Campus_UPL_G01_G03 project in GNS3 v3."""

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
        with urllib.request.urlopen(req, timeout=45) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"HTTP {e.code} {method} {path}: {err_body}") from e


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

ip addr flush dev eth0 || true; ip addr add 10.255.0.{oct_last-1}/30 dev eth0; ip link set eth0 up
ip addr flush dev eth1 || true; ip addr add 10.10.10.{oct_last}/24 dev eth1; ip link set eth1 up
ip addr flush dev eth2 || true; ip addr add 10.10.20.{oct_last}/24 dev eth2; ip link set eth2 up
ip addr flush dev eth3 || true; ip addr add 10.10.32.{oct_last}/20 dev eth3; ip link set eth3 up
ip addr flush dev eth4 || true; ip addr add 10.10.56.{oct_last}/24 dev eth4; ip link set eth4 up
ip addr flush dev eth5 || true; ip addr add 10.10.68.{oct_last}/24 dev eth5; ip link set eth5 up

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
keepalived --vrrp -f /etc/keepalived/keepalived.conf --dont-fork >/var/log/keepalived.log 2>&1 &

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
                {"id": 10, "subnet": "10.10.10.0/24", "pools": [{"pool": "10.10.10.100 - 10.10.10.200"}], "option-data": [{"name": "routers", "data": "10.10.10.1"}]},
                {"id": 20, "subnet": "10.10.20.0/24", "pools": [{"pool": "10.10.20.100 - 10.10.20.200"}], "option-data": [{"name": "routers", "data": "10.10.20.1"}]},
                {"id": 30, "subnet": "10.10.32.0/20", "pools": [{"pool": "10.10.32.100 - 10.10.32.250"}], "option-data": [{"name": "routers", "data": "10.10.32.1"}]},
                {"id": 70, "subnet": "10.10.56.0/24", "pools": [{"pool": "10.10.56.200 - 10.10.56.240"}], "option-data": [{"name": "routers", "data": "10.10.56.1"}]},
                {"id": 150, "subnet": "10.10.68.0/24", "pools": [{"pool": "10.10.68.100 - 10.10.68.150"}], "option-data": [{"name": "routers", "data": "10.10.68.1"}]},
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


def main():
    token = api("POST", "/access/users/authenticate", {"username": "admin", "password": "admin"})["access_token"]
    projects = api("GET", "/projects", token=token)
    pid = next(p["project_id"] for p in projects if p["name"] == PROJECT_NAME)
    api("POST", f"/projects/{pid}/open", token=token)
    print(f"✓ Projet ouvert : {PROJECT_NAME} ({pid})")

    api("POST", f"/projects/{pid}/nodes/stop", token=token)
    time.sleep(3)
    api("POST", f"/projects/{pid}/nodes/start", token=token)
    print("✓ Tous les nœuds redémarrés avec uBridge ! Attente des interfaces eth0..eth5...")

    nodes = api("GET", f"/projects/{pid}/nodes", token=token)
    by_name = {n["name"]: n for n in nodes}
    cid = lambda name: by_name[name]["properties"]["container_id"]

    # Wait up to 20s for eth0 to be attached by uBridge
    for _ in range(20):
        res = subprocess.run(["docker", "exec", cid("CORE-A-Master"), "ip", "link", "show", "eth0"], capture_output=True)
        if res.returncode == 0:
            break
        time.sleep(1)

    # Re-run switch bridge script now that eth0..eth5 are attached
    for sw_name in ["SW-VLAN10", "SW-VLAN20", "SW-VLAN30", "SW-VLAN70", "SW-VLAN150"]:
        subprocess.run(["docker", "exec", cid(sw_name), "sh", "-c", "ip link add name br0 type bridge stp_state 1 2>/dev/null || true; ip link set br0 up; for i in eth0 eth1 eth2 eth3 eth4 eth5; do ip link show $i >/dev/null 2>&1 && ip link set $i master br0 && ip link set $i up; done"], check=False)
    print("✓ Les 5 switchs L2 (br0 + STP) sont actifs")

    docker_write_and_run(cid("CORE-A-Master"), router_script("CORE-A", "1.1.1.1", 2, 150, "MASTER"))
    print("✓ CORE-A-Master configuré (OSPF + VRRP Master + Relais DHCP)")
    docker_write_and_run(cid("CORE-B-Backup"), router_script("CORE-B", "2.2.2.2", 3, 100, "BACKUP"))
    print("✓ CORE-B-Backup configuré (OSPF + VRRP Backup + Relais DHCP)")
    docker_write_and_run(cid("DHCP-01"), kea_script("DHCP-01", "10.10.56.11", "dhcp-01"))
    print("✓ DHCP-01 (10.10.56.11) configuré — Kea DHCPv4 HA Primary")
    docker_write_and_run(cid("DHCP-02"), kea_script("DHCP-02", "10.10.56.12", "dhcp-02"))
    print("✓ DHCP-02 (10.10.56.12) configuré — Kea DHCPv4 HA Standby")

    time.sleep(5)
    print("\n=== VÉRIFICATION VRRP (CORE-A) ===")
    subprocess.run(["docker", "exec", cid("CORE-A-Master"), "sh", "-c", "ip -4 addr show | grep 'inet 10\\.10\\.'"], check=False)
    print("\n=== VÉRIFICATION OSPF (CORE-A) ===")
    subprocess.run(["docker", "exec", cid("CORE-A-Master"), "vtysh", "-c", "show ip ospf neighbor"], check=False)
    print("\n=== VÉRIFICATION KEA HA (DHCP-01) ===")
    subprocess.run([
        "docker", "exec", cid("DHCP-01"), "curl", "-s", "-X", "POST",
        "-H", "Content-Type: application/json",
        "-d", '{"command":"status-get","service":["dhcp4"]}',
        "http://10.10.56.11:8000/"
    ], check=False)
    print()


if __name__ == "__main__":
    main()
