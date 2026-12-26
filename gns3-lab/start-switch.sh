#!/bin/sh
set -e
ip link add name br0 type bridge stp_state 1 2>/dev/null || true
ip link set br0 up
for iface in eth0 eth1 eth2 eth3 eth4 eth5; do
    if ip link show "$iface" >/dev/null 2>&1; then
        ip addr flush dev "$iface" 2>/dev/null || true
        ip link set "$iface" master br0
        ip link set "$iface" up
    fi
done
exec /bin/sh
