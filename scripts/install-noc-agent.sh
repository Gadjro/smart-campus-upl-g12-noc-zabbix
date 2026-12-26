#!/usr/bin/env bash
# ==============================================================================
# SMART CAMPUS UPL — GROUPE 12 (NOC)
# Kit d'intégration en 1 commande pour les 13 autres groupes (G01 à G14)
# Installe et configure Zabbix Agent 2 sur Debian / Ubuntu / Kali Linux
# Usage : sudo ./install-noc-agent.sh <NOM_DU_SERVEUR> [IP_ZABBIX_SERVER]
# Exemple : sudo ./install-noc-agent.sh DNS-01 10.10.68.11
# ==============================================================================

set -euo pipefail

HOST_NAME="${1:-$(hostname -s)}"
ZBX_SERVER="${2:-10.10.68.11}"

if [[ $EUID -ne 0 ]]; then
  echo "[ERREUR] Lance ce script avec sudo : sudo $0 $HOST_NAME $ZBX_SERVER"
  exit 1
fi

echo "=== [G12 NOC] Installation de Zabbix Agent 2 pour $HOST_NAME -> $ZBX_SERVER ==="

apt-get update -qq
apt-get install -y -qq zabbix-agent2 || apt-get install -y -qq zabbix-agent

if [[ -f /etc/zabbix/zabbix_agent2.conf ]]; then
  CONF="/etc/zabbix/zabbix_agent2.conf"
  SVC="zabbix-agent2"
else
  CONF="/etc/zabbix/zabbix_agentd.conf"
  SVC="zabbix-agent"
fi

cp -n "$CONF" "${CONF}.bak"
sed -i "s/^Server=.*/Server=${ZBX_SERVER}/" "$CONF"
sed -i "s/^ServerActive=.*/ServerActive=${ZBX_SERVER}/" "$CONF"
sed -i "s/^Hostname=.*/Hostname=${HOST_NAME}/" "$CONF"

systemctl enable --now "$SVC"
systemctl restart "$SVC"

echo "✅ [OK] $SVC actif sur $HOST_NAME et connecté au NOC ($ZBX_SERVER)."
echo "   Port à ouvrir sur le pare-feu local / G06 : TCP 10050 depuis $ZBX_SERVER."
