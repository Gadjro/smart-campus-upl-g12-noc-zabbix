#!/usr/bin/env bash
set -e
if [[ -x /etc/upl-init.sh ]]; then
    /etc/upl-init.sh
fi
exec /bin/bash
