#!/usr/bin/env bash
set -e
sysctl -w net.ipv4.ip_forward=1 >/dev/null 2>&1 || true

# Start FRR if configured
/usr/lib/frr/frrinit.sh start >/dev/null 2>&1 || true

# Execute custom startup script if present (injected per router in /etc/upl-init.sh)
if [[ -x /etc/upl-init.sh ]]; then
    /etc/upl-init.sh
fi

exec /bin/bash
