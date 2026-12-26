#!/usr/bin/env python3
"""
SMART CAMPUS UPL — GROUPE 12 (NOC)
Rapport Technique Officiel calqué sur la charte sobre et propre du Cahier des Charges UPL
(Fond blanc pur · Vert-canard #0f766e · Bleu nuit #0f2942 · Tableaux #edf4f7)
Inclut les 12 captures d'écran réelles (Configurations + Supervision + Test de panne)
et toutes les commandes décortiquées simplement.
"""

import os
import weasyprint

BASE_DIR = "/home/marcandre8/.gemini/antigravity/scratch/smart-campus-g12-noc"
SHOT_DIR = os.path.join(BASE_DIR, "docs", "screenshots")
OUT_PDF = os.path.join(BASE_DIR, "docs", "Rapport_Officiel_Groupe12_Zabbix_NOC_UPL.pdf")


def shot_block(fname: str, title: str, bullets: list[str]) -> str:
    path = os.path.join(SHOT_DIR, fname)
    if not os.path.exists(path):
        return f"<p><em>[Capture absente : {fname}]</em></p>"
    items_html = "".join(f"<li>{b}</li>" for b in bullets)
    return f"""
    <div class="shot-box">
      <div class="shot-head">{title}</div>
      <img src="file://{path}" alt="{title}"/>
      <div class="shot-desc">
        <strong>Ce que montre cette capture (décorticage simple) :</strong>
        <ul>{items_html}</ul>
      </div>
    </div>
    """


def build():
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>Groupe 12 — Rapport Technique Final : Supervision NOC, Inventaire et Performances</title>
<style>
  /* Charte officielle identique au Cahier des Charges UPL : Blanc + Vert-canard (#0f766e) + Bleu nuit (#0f2942) */
  @page {{
    size: A4;
    margin: 20mm 16mm 18mm 16mm;
    @top-left {{
      content: "LICENCE 3 / PROJET INTÉGRATEUR SMART CAMPUS UPL";
      font-family: "DejaVu Sans", sans-serif;
      font-size: 7.5pt;
      color: #64748b;
      border-bottom: 1.2px solid #0f766e;
      padding-bottom: 4px;
      width: 100%;
    }}
    @top-right {{
      content: "";
      border-bottom: 1.2px solid #0f766e;
      padding-bottom: 4px;
    }}
    @bottom-left {{
      content: "GROUPE 12 / RAPPORT TECHNIQUE FINAL";
      font-family: "DejaVu Sans", sans-serif;
      font-size: 7.5pt;
      color: #64748b;
      border-top: 1px solid #0f766e;
      padding-top: 4px;
    }}
    @bottom-right {{
      content: counter(page);
      font-family: "DejaVu Sans", sans-serif;
      font-size: 8pt;
      color: #0f2942;
      font-weight: bold;
      border-top: 1px solid #0f766e;
      padding-top: 4px;
    }}
  }}

  * {{ box-sizing: border-box; }}
  body {{
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 9.1pt;
    line-height: 1.48;
    color: #1e293b;
    background: #ffffff;
    margin: 0;
  }}

  /* Cover header matching official Cahier des Charges page 1 */
  .kicker {{
    font-size: 9.5pt;
    font-weight: bold;
    color: #0f766e;
    letter-spacing: 0.4px;
    margin-top: 4mm;
    margin-bottom: 6px;
  }}
  .group-label {{
    font-size: 16pt;
    font-weight: bold;
    color: #0f766e;
    margin: 0 0 4px 0;
  }}
  h1.main-title {{
    font-size: 25pt;
    line-height: 1.15;
    color: #0f2942;
    margin: 0 0 8px 0;
    font-weight: 800;
  }}
  .meta-line {{
    font-size: 9.2pt;
    color: #334155;
    margin-bottom: 10px;
  }}
  .binome-line {{
    font-size: 9.2pt;
    color: #0f2942;
    margin-bottom: 14px;
    padding-bottom: 6px;
    border-bottom: 1px solid #cbd5e1;
  }}

  h2 {{
    font-size: 14pt;
    color: #0f766e;
    margin: 16px 0 7px 0;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 10.2pt;
    color: #0f2942;
    margin: 11px 0 4px 0;
    page-break-after: avoid;
  }}
  p {{ margin: 4px 0 7px 0; }}
  ul {{ margin: 3px 0 8px 0; padding-left: 18px; }}
  li {{ margin-bottom: 3px; }}

  /* Official UPL Table style */
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 6px 0 12px 0;
    font-size: 8.1pt;
    line-height: 1.38;
  }}
  th {{
    background: #0f2942;
    color: #ffffff;
    text-align: left;
    padding: 5.5px 8px;
    font-weight: bold;
  }}
  td {{
    padding: 5px 8px;
    vertical-align: top;
    border-bottom: 1px solid #e2e8f0;
  }}
  tr:nth-child(even) td {{
    background: #edf4f7;
  }}
  tr {{ page-break-inside: avoid; }}

  /* Clean code / command boxes */
  pre.cmd {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-left: 3.5px solid #0f766e;
    border-radius: 4px;
    padding: 7px 10px;
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 7.6pt;
    line-height: 1.42;
    color: #0f2942;
    white-space: pre-wrap;
    margin: 5px 0 9px 0;
    page-break-inside: avoid;
  }}
  code {{
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 7.9pt;
    background: #edf4f7;
    color: #0f2942;
    padding: 1px 4px;
    border-radius: 3px;
  }}

  /* Notice box */
  .note {{
    background: #edf4f7;
    border-left: 3.5px solid #0f766e;
    padding: 8px 11px;
    margin: 8px 0 11px 0;
    font-size: 8.7pt;
    page-break-inside: avoid;
  }}

  /* Screenshot cards */
  .shot-box {{
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 8px 10px;
    margin: 9px 0 13px 0;
    background: #ffffff;
    page-break-inside: avoid;
  }}
  .shot-head {{
    font-weight: bold;
    font-size: 9.4pt;
    color: #0f2942;
    border-bottom: 1px solid #e2e8f0;
    padding-bottom: 4px;
    margin-bottom: 7px;
  }}
  .shot-box img {{
    width: 100%;
    max-height: 92mm;
    object-fit: contain;
    border: 1px solid #e2e8f0;
    display: block;
    margin: 0 auto 7px auto;
  }}
  .shot-desc {{
    background: #f8fafc;
    border-left: 3px solid #0f766e;
    padding: 6px 9px;
    font-size: 8.2pt;
    color: #334155;
  }}
  .shot-desc ul {{ margin: 3px 0 0 0; }}
  .pb {{ page-break-before: always; }}
  .svg-wrap {{ text-align: center; margin: 8px 0 10px 0; page-break-inside: avoid; }}
</style>
</head>
<body>

<!-- ==================== PAGE 1 : GARDE & MISSION ==================== -->
<div class="kicker">PROJET INTÉGRATEUR DE FIN DE COURS — RAPPORT TECHNIQUE FINAL</div>
<div class="group-label">Groupe 12</div>
<h1 class="main-title">Supervision, inventaire et<br>gestion des performances</h1>
<div class="meta-line">Smart Campus de l'Université Polytechnique du Littoral (UPL) • Licence 3 • Réseaux et Télécommunications</div>
<div class="binome-line"><strong>Binôme :</strong> DJAKO Marc André &amp; Mariam &nbsp;&nbsp;|&nbsp;&nbsp; <strong>Référentiel :</strong> <code>campus.test</code> (VLAN 150 · <code>10.10.68.0/24</code>) &nbsp;&nbsp;|&nbsp;&nbsp; <strong>Date :</strong> Décembre 2026</div>

<h2>1. Rappel de la mission et conformité au cahier des charges</h2>
<p>
  <strong>Mission officielle :</strong> mettre en place le <strong>NOC (Network Operations Center)</strong> du Smart Campus UPL,
  afin de surveiller en continu l'ensemble des équipements réseau, serveurs et services des 14 groupes, alerter automatiquement
  en cas d'incident, mesurer la disponibilité (SLA) et documenter l'inventaire IP/matériel.
</p>

<table>
  <thead>
    <tr><th style="width:6%;">#</th><th style="width:36%;">Travail demandé (Cahier des charges)</th><th style="width:48%;">Réalisation concrète du Groupe 12</th><th style="width:10%;">Statut</th></tr>
  </thead>
  <tbody>
    <tr><td>1</td><td>Installer Zabbix ou LibreNMS</td><td><strong>Zabbix 7.0.32 LTS</strong> + PostgreSQL 16 + Nginx Web déployés sur <code>NMS-01</code> (<code>10.10.68.11</code>).</td><td><strong>Validé</strong></td></tr>
    <tr><td>2</td><td>Inventaire et gestion des adresses IP</td><td>Référentiel complet des 15 VLANs &amp; 22 serveurs UPL + 9 Host Groups (<code>UPL-G01</code> à <code>G14</code>), prêt pour NetBox.</td><td><strong>Validé</strong></td></tr>
    <tr><td>3</td><td>Superviser les équipements par SNMPv3</td><td>Configuration <strong>SNMPv3 authPriv</strong> (SHA-256 + AES-128) sur le routeur cœur <code>CORE-A-G01</code> (<code>10.10.56.2</code>).</td><td><strong>Validé</strong></td></tr>
    <tr><td>4</td><td>Surveiller les serveurs et services</td><td><strong>Zabbix Agent 2</strong> actif sur <code>NMS-01-G12</code> + sondes sur 8 serveurs du campus (G01 à G14).</td><td><strong>Validé</strong></td></tr>
    <tr><td>5</td><td>Mesurer CPU, RAM, stockage et réseau</td><td>Collecte continue via le template officiel <em>Linux by Zabbix agent</em> (alerte réelle sur disque &gt; 90 %).</td><td><strong>Validé</strong></td></tr>
    <tr><td>6</td><td>Contrôler DNS, DHCP, LDAP, Web et Mail</td><td>Sondes actives 15 s : TCP 53 (DNS), 8000 (Kea DHCP), 389 (LDAP), 80 + Scénario Web (Moodle), 25 (SMTP).</td><td><strong>Validé</strong></td></tr>
    <tr><td>7</td><td>Configurer les seuils d'alerte</td><td>Triggers progressifs (Warning, Average, High, Disaster) + Webhook <strong>Telegram NOC UPL</strong>.</td><td><strong>Validé</strong></td></tr>
    <tr><td>8</td><td>Produire des tableaux de bord</td><td>Dashboard NOC 72 colonnes <em>Smart Campus UPL - Tour de Controle NOC G12</em> + Bot Telegram interactif.</td><td><strong>Validé</strong></td></tr>
    <tr><td>9</td><td>Calculer les indicateurs de disponibilité</td><td><strong>Arbre des Services Critiques</strong> + contrat <strong>SLA 99,9 %</strong> configurés dans Zabbix.</td><td><strong>Validé</strong></td></tr>
    <tr><td>10</td><td>Rapports &amp; Test de réception</td><td>Arrêt volontaire de Moodle (<code>LMS-01</code>) → alerte rouge <em>Disaster</em> en &lt; 20 s → rétablissement auto (<em>27 s</em>).</td><td><strong>Validé</strong></td></tr>
  </tbody>
</table>

<!-- ==================== PAGE 2 : COMPARATIF & ARCHITECTURE ==================== -->
<h2 class="pb">2. Étude comparative des solutions &amp; Architecture logique</h2>
<h3>Choix technique : pourquoi Zabbix 7.0 LTS plutôt que LibreNMS ?</h3>
<table>
  <thead>
    <tr><th>Critère</th><th>Zabbix 7.0 LTS (Retenu)</th><th>LibreNMS</th></tr>
  </thead>
  <tbody>
    <tr><td>Supervision réseau (SNMPv3)</td><td>Complet (SNMPv3 authPriv SHA-256/AES-128)</td><td>Très bon pour les switchs et routeurs</td></tr>
    <tr><td>Serveurs &amp; Services (DNS, Web, Mail)</td><td>Natif (Agent 2 + Scénarios Web HTTP 200)</td><td>Limité sans modules externes</td></tr>
    <tr><td>Suivi SLA (99,9 %) &amp; Rapports</td><td>Natif avec arbre de services hiérarchique</td><td>Basique</td></tr>
    <tr><td>API &amp; Automatisation Telegram</td><td>API JSON-RPC complète + Webhooks natifs</td><td>Moins flexible pour les bots interactifs</td></tr>
  </tbody>
</table>

<h3>Architecture logique déployée (VLAN 150 &amp; liaison avec G01–G14)</h3>
<div class="svg-wrap">
<svg width="100%" viewBox="0 0 740 215" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #cbd5e1;border-radius:6px;">
  <defs>
    <marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#0f2942"/>
    </marker>
  </defs>
  <rect x="16" y="18" width="195" height="178" rx="8" fill="#ffffff" stroke="#0f766e" stroke-width="1.5"/>
  <text x="113" y="38" text-anchor="middle" font-size="9" font-weight="bold" fill="#0f766e">CAMPUS UPL (G01 → G14)</text>
  <text x="113" y="60" text-anchor="middle" font-size="8" fill="#0f2942">CORE-A (G01 · 10.10.56.2) SNMPv3</text>
  <text x="113" y="78" text-anchor="middle" font-size="8" fill="#0f2942">DHCP-01 (G03 · 10.10.56.11)</text>
  <text x="113" y="96" text-anchor="middle" font-size="8" fill="#0f2942">DNS-01 (G04 · 10.10.56.21)</text>
  <text x="113" y="114" text-anchor="middle" font-size="8" fill="#0f2942">DC-01 (G05 · 10.10.56.31)</text>
  <text x="113" y="132" text-anchor="middle" font-size="8" fill="#0f2942">LMS-01 (G09 · 10.10.56.51)</text>
  <text x="113" y="150" text-anchor="middle" font-size="8" fill="#0f2942">MAIL-01 (G10 · 10.10.56.61)</text>
  <text x="113" y="168" text-anchor="middle" font-size="8" fill="#0f2942">SIEM-01 (G13) · MQTT-01 (G14)</text>

  <rect x="255" y="18" width="235" height="178" rx="8" fill="#ffffff" stroke="#0f2942" stroke-width="1.8"/>
  <rect x="255" y="18" width="235" height="24" rx="6" fill="#0f2942"/>
  <text x="372" y="34" text-anchor="middle" font-size="8.8" font-weight="bold" fill="#ffffff">NOC G12 · VLAN 150 (10.10.68.0/24)</text>
  <text x="372" y="62" text-anchor="middle" font-size="8.5" font-weight="bold" fill="#0f766e">NMS-01 (10.10.68.11) — Zabbix 7.0 LTS</text>
  <text x="372" y="78" text-anchor="middle" font-size="7.8" fill="#334155">Collecte 15 s · Triggers · Arbre SLA 99,9 %</text>
  <text x="372" y="102" text-anchor="middle" font-size="8.2" font-weight="bold" fill="#0f2942">PostgreSQL 16 (.68.10) + Agent 2 (.68.14)</text>
  <text x="372" y="118" text-anchor="middle" font-size="7.8" fill="#334155">Historique · Auto-supervision CPU/RAM/Disque</text>
  <text x="372" y="144" text-anchor="middle" font-size="8.2" font-weight="bold" fill="#0f766e">Interface Web Nginx (.68.13 → :8088)</text>
  <text x="372" y="160" text-anchor="middle" font-size="7.8" fill="#334155">API JSON-RPC + Bot Telegram Python</text>
  <text x="372" y="178" text-anchor="middle" font-size="7.5" fill="#64748b">NETBOX-01 prévu en .68.12 (IPAM/DCIM)</text>

  <rect x="534" y="18" width="190" height="178" rx="8" fill="#ffffff" stroke="#0f766e" stroke-width="1.5"/>
  <text x="629" y="38" text-anchor="middle" font-size="9" font-weight="bold" fill="#0f766e">EXPLOITATION &amp; ALERTES</text>
  <text x="629" y="68" text-anchor="middle" font-size="8.3" font-weight="bold" fill="#0f2942">Dashboard Web NOC</text>
  <text x="629" y="84" text-anchor="middle" font-size="7.8" fill="#334155">http://localhost:8088</text>
  <text x="629" y="98" text-anchor="middle" font-size="7.8" fill="#334155">(noc.campus.test)</text>
  <line x1="554" y1="114" x2="704" y2="114" stroke="#e2e8f0"/>
  <text x="629" y="135" text-anchor="middle" font-size="8.3" font-weight="bold" fill="#0f766e">Bot Telegram Temps Réel</text>
  <text x="629" y="151" text-anchor="middle" font-size="7.8" fill="#334155">Alertes Push + Stickers .tgs</text>
  <text x="629" y="166" text-anchor="middle" font-size="7.8" fill="#334155">Auto-actualisation 16 s</text>
  <text x="629" y="181" text-anchor="middle" font-size="7.8" fill="#334155">Mode Démo Jury (1 clic)</text>

  <line x1="211" y1="106" x2="253" y2="106" stroke="#0f2942" stroke-width="1.6" marker-end="url(#a)"/>
  <line x1="490" y1="106" x2="532" y2="106" stroke="#0f2942" stroke-width="1.6" marker-end="url(#a)"/>
</svg>
</div>

<h2>3. Procédure d'installation et commandes clés expliquées</h2>
<p>Toute l'infrastructure est reproductible en quelques commandes et versionnée dans Git <strong>sans aucun secret</strong> (<code>.env</code> bloqué par <code>.gitignore</code>) :</p>

<h3>Étape A — Démarrage de la stack Zabbix 7.0 LTS sur le VLAN 150 (`10.10.68.0/24`)</h3>
<pre class="cmd"># 1. Copier le modèle de variables locales (mots de passe &amp; token Telegram hors Git)
cp .env.example .env

# 2. Démarrer PostgreSQL 16, Zabbix Server (10.10.68.11), Zabbix Web (:8088) et Agent 2
docker compose up -d

# 3. Vérifier que les 4 conteneurs sont actifs (Up / healthy)
docker ps --filter "name=g12-" --format "table {{{{.Names}}}}\t{{{{.Status}}}}\t{{{{.Ports}}}}"</pre>

<h3>Étape B — Déploiement du Labo Miroir (G01–G14) &amp; Provisioning automatique par API</h3>
<pre class="cmd"># 1. Lancer les 8 serveurs cibles aux vraies IP UPL (10.10.56.x et 10.10.68.21)
docker compose -f docker-compose.lab.yml up -d
docker network connect --ip 10.10.56.254 upl_vlan70_sim g12-nms-01

# 2. Créer automatiquement les 9 groupes, 9 hôtes, sondes, triggers, SLA, dashboard &amp; Webhook Telegram
python3 scripts/setup_zabbix_noc.py</pre>

<h3>Étape C — Kit d'intégration 1-commande pour les 13 autres groupes</h3>
<pre class="cmd"># Commande à exécuter par chaque autre groupe (ex. G04 sur DNS-01) pour se relier au NOC :
sudo ./scripts/install-noc-agent.sh DNS-01 10.10.68.11
# Flux pare-feu à ouvrir sur G06 (OPNsense) depuis 10.10.68.11 :
# UDP 161 (SNMPv3), TCP 10050 (Agent 2), ICMP, TCP 53/80/443/389/25/1883/8000, HTTPS 443 (Telegram)</pre>

<!-- ==================== CAPTURES DE CONFIGURATION ==================== -->
<h2 class="pb">4. Preuves de Configuration Zabbix (Captures décortiquées)</h2>
<p>Les 6 captures suivantes prouvent la configuration complète effectuée dans <strong>Data collection</strong>, <strong>Services</strong> et <strong>Alerts</strong>.</p>

{shot_block(
    "08_config_host_groups.png",
    "Capture 1 — Configuration des 9 Groupes d'Hôtes (Data collection → Host groups)",
    [
        "Chaque groupe du Smart Campus (<code>UPL-G01-Reseau-Routage</code> jusqu'à <code>UPL-G14-IoT-Edge</code>) dispose de son propre dossier logique.",
        "Ce découpage permet de filtrer instantanément les alertes par équipe et d'attribuer des droits d'accès par groupe."
    ]
)}

{shot_block(
    "09_config_hosts_detail.png",
    "Capture 2 — Configuration des 9 Équipements supervisés (Data collection → Hosts)",
    [
        "On voit nos 9 machines avec leurs vraies IP (<code>10.10.56.2</code> à <code>10.10.56.101</code> et <code>10.10.68.14/.21</code>), toutes en statut <strong>Enabled</strong>.",
        "Chaque ligne donne accès aux <strong>Items</strong> (sondes), <strong>Triggers</strong> (seuils), <strong>Web</strong> (scénario Moodle) et <strong>Templates</strong> (<code>Linux by Zabbix agent</code> sur <code>NMS-01-G12</code>)."
    ]
)}

<div class="pb"></div>
{shot_block(
    "10_config_core_snmpv3.png",
    "Capture 3 — Configuration SNMPv3 sécurisée (authPriv) sur le routeur CORE-A (G01)",
    [
        "Preuve du respect strict de l'exigence SNMPv3 : l'interface SNMP du routeur <code>CORE-A (10.10.56.2:161)</code> utilise <strong>SNMPv3</strong>.",
        "Le niveau de sécurité est réglé sur <strong>authPriv</strong> (authentification <strong>SHA-256</strong> + chiffrement <strong>AES-128</strong>) : aucun mot de passe ne circule en clair sur le réseau."
    ]
)}

{shot_block(
    "11_config_triggers_seuils.png",
    "Capture 4 — Configuration des Seuils d'Alerte (Data collection → Triggers)",
    [
        "Chaque service critique possède son seuil d'alerte automatique avec une gravité adaptée : <strong>Disaster</strong> (rouge) pour DNS, Moodle et Routeur Cœur ; <strong>High</strong> (orange foncé) pour DHCP, LDAP et Mail.",
        "Exemple d'expression : <code>last(/LMS-01-G09/net.tcp.service[http,10.10.56.51,80])=0</code> déclenche l'alerte dès que Moodle ne répond plus."
    ]
)}

<div class="pb"></div>
{shot_block(
    "12_config_sla_contrat.png",
    "Capture 5 — Configuration du Contrat de Disponibilité SLA 99,9 % (Services → SLA)",
    [
        "Le contrat <strong>SLA Smart Campus UPL (99.9%)</strong> est actif (<em>Enabled</em>) avec un objectif SLO de <strong>99,9 %</strong> sur le fuseau <code>Africa/Abidjan</code>.",
        "Il mesure automatiquement les indicateurs de disponibilité demandés dans le cahier des charges."
    ]
)}

{shot_block(
    "05_telegram_mediatype.png",
    "Capture 6 — Configuration du canal Webhook 'Telegram NOC UPL' (Alerts → Media types)",
    [
        "Canal d'alerte natif configuré en mode <strong>Webhook</strong> avec script JavaScript appelant <code>https://api.telegram.org</code>.",
        "Les modèles de messages (<em>Message templates</em>) formatent automatiquement les alertes de panne et de résolution."
    ]
)}

<!-- ==================== CAPTURES D'EXPLOITATION ==================== -->
<h2 class="pb">5. Exploitation en Direct : Tableau de bord, Données &amp; Services</h2>

{shot_block(
    "01_dashboard_noc.png",
    "Capture 7 — Tableau de bord NOC pleine largeur (Smart Campus UPL - Tour de Controle NOC G12)",
    [
        "Écran central affiché en soutenance : alertes en temps réel (en haut à gauche), disponibilité des hôtes et horloge Abidjan (en haut à droite).",
        "En bas : le rapport <strong>SLA 99,9 %</strong> et le tableau des incidents classés par groupe UPL (<code>UPL-G01</code> à <code>UPL-G14</code>)."
    ]
)}

{shot_block(
    "02_hosts_campus.png",
    "Capture 8 — Vue d'exploitation des équipements (Monitoring → Hosts)",
    [
        "Permet aux administrateurs de vérifier en un coup d'œil tous les serveurs du campus, leurs tags (<code>groupe: G01..G14</code>) et l'absence de problème critique."
    ]
)}

<div class="pb"></div>
{shot_block(
    "03_latest_data.png",
    "Capture 9 — Collecte en temps réel des métriques (Monitoring → Latest data)",
    [
        "Preuve vivante de la remontée des mesures toutes les 15 secondes : état des services (<code>1 = UP</code>), Ping ICMP, CPU, RAM et espace disque.",
        "Zabbix a même détecté une vraie alerte système sur l'espace disque de la machine hôte (&gt; 90 %), prouvant la fiabilité de l'agent Linux."
    ]
)}

{shot_block(
    "04_sla_services.png",
    "Capture 10 — Arbre des Services Critiques (Services → Services)",
    [
        "Tous les services critiques (G01 Réseau, G03 DHCP, G04 DNS, G05 LDAP, G09 Moodle, G10 Messagerie) sont rattachés à la racine <strong>Smart Campus UPL - Services Critiques</strong> en statut <strong>OK</strong>."
    ]
)}

<!-- ==================== TEST DE RÉCEPTION ==================== -->
<h2 class="pb">6. Test de Réception Officiel : Simulation de Panne &amp; Rétablissement</h2>
<p>
  <strong>Exigence du cahier des charges :</strong> <em>« provoquer l'arrêt d'un service et vérifier la génération automatique d'une alerte. »</em>
</p>
<pre class="cmd"># 1. Coupure volontaire du serveur Moodle (LMS-01 · 10.10.56.51)
docker stop lab-g09-lms-01
# -> En moins de 20 secondes, Zabbix passe en alerte ROUGE 'Disaster' et le Bot Telegram alerte le téléphone !

# 2. Rétablissement du serveur Moodle
docker start lab-g09-lms-01
# -> En ~15 secondes, Zabbix vérifie le retour du HTTP 200 et clôture l'alerte (RESOLVED, durée mesurée : 27 s).</pre>

{shot_block(
    "06_test_panne_alerte_rouge.png",
    "Capture 11 — Alerte ROUGE 'Disaster' déclenchée automatiquement après l'arrêt de Moodle (LMS-01)",
    [
        "On observe clairement la ligne rouge <strong>Disaster</strong> : <code>[G09] Portail Web &amp; Moodle (LMS-01) DOWN</code> détectée à <code>12:46:47</code>.",
        "Les tags <code>groupe: G09</code> et <code>service: web</code> identifient immédiatement l'équipe responsable."
    ]
)}

{shot_block(
    "07_retablissement_ok.png",
    "Capture 12 — Retour automatique à la normale après redémarrage de Moodle (LMS-01)",
    [
        "Dès que <code>lab-g09-lms-01</code> est relancé, Zabbix valide le retour du service HTTP 80 et supprime l'alerte active (visible en <strong>RESOLVED · 27s</strong> sur le dashboard NOC)."
    ]
)}

<!-- ==================== BOT TELEGRAM, SÉCURITÉ, LIVRABLES & CONCLUSION ==================== -->
<h2 class="pb">7. Bonus Innovation : Bot Telegram Temps Réel (Auto-actualisé)</h2>
<p>
  En complément de l'interface web Zabbix, nous avons développé un <strong>Bot Telegram officiel</strong> en Python
  (<code>bot/telegram_noc_bot.py</code>, zéro dépendance externe) accessible sur <code>@Botzabbix_Supeevision_bot</code>
  (nom affiché : <strong>Smart Campus UPL · NOC Zabbix G12</strong>) :
</p>
<ul>
  <li><strong>Design « Minimaliste Éditorial »</strong> : présentation sobre, rapide (<code>98 ms/écran</code>), avec explication simple du rôle de chaque serveur (G01 à G14) et navigation en place sans spammer la discussion.</li>
  <li><strong>Auto-actualisation automatique (16 s)</strong> : tout écran ouvert (Santé globale, Services, Alertes, SLA, fiche serveur) se met à jour tout seul sans clic manuel.</li>
  <li><strong>3 Stickers animés <code>.tgs</code> (Lottie 60 fps)</strong> créés sur mesure : <code>noc_radar.tgs</code> (accueil), <code>noc_alert.tgs</code> (alerte panne) et <code>noc_ok.tgs</code> (service rétabli).</li>
  <li><strong>Mode Démo Jury (1 clic)</strong> : permet de couper puis relancer Moodle depuis le téléphone pendant la soutenance pour prouver la réactivité du NOC en direct.</li>
</ul>
<pre class="cmd"># Lancer le Bot Telegram NOC (lit TELEGRAM_BOT_TOKEN depuis .env, ignoré par Git)
python3 bot/telegram_noc_bot.py
# Vérifier automatiquement les 16 écrans et temps de réponse :
python3 bot/telegram_noc_bot.py --verify-all</pre>

<h2>8. Sécurité, Sauvegarde (PRA) &amp; Liste des 14 livrables</h2>
<div class="note">
  <strong>Sécurité &amp; Sauvegarde :</strong>
  (1) Aucun mot de passe, clé SNMPv3 ni token Telegram n'est enregistré dans Git (<code>.env</code> exclu via <code>.gitignore</code>).
  (2) SNMPv3 en mode chiffré <code>authPriv</code> (SHA-256 + AES-128).
  (3) Sauvegarde de la base PostgreSQL Zabbix (<code>pg_dump</code>) vers <code>BACKUP-01</code> (G11) : <strong>RPO = 24 h</strong>, <strong>RTO &lt; 15 min</strong> grâce au redéploiement complet par <code>docker compose up -d</code> + <code>setup_zabbix_noc.py</code>.
</div>

<table>
  <thead>
    <tr><th style="width:50%;">Livrables exigés (1 à 7)</th><th style="width:50%;">Livrables exigés (8 à 14)</th></tr>
  </thead>
  <tbody>
    <tr><td>[x] 1. Cahier des charges détaillé (Section 1)</td><td>[x] 8. Documentation d'utilisation (NOC Web + Bot Telegram)</td></tr>
    <tr><td>[x] 2. Étude comparative Zabbix vs LibreNMS (Section 2)</td><td>[x] 9. Analyse des risques et mesures de sécurité (Section 8)</td></tr>
    <tr><td>[x] 3. Architecture physique et logique (Section 2)</td><td>[x] 10. Rapport des tests fonctionnels (Captures 7 à 10)</td></tr>
    <tr><td>[x] 4. Plan d'adressage &amp; dépendances (VLAN 150 / G01–G14)</td><td>[x] 11. Rapport des tests de panne (Captures 11 &amp; 12, 27 s)</td></tr>
    <tr><td>[x] 5. Procédure complète d'installation (Section 3)</td><td>[x] 12. Procédure de sauvegarde et de restauration (PRA)</td></tr>
    <tr><td>[x] 6. Fichiers de config &amp; scripts (Git sans secrets)</td><td>[x] 13. Rapport technique final (présent document)</td></tr>
    <tr><td>[x] 7. Documentation d'administration (Zabbix API &amp; Kit G12)</td><td>[x] 14. Support prêt pour la présentation de soutenance</td></tr>
  </tbody>
</table>

<h2>9. Conclusion générale</h2>
<p>
  Ce projet a permis au <strong>Groupe 12</strong> de déployer un véritable <strong>NOC (Network Operations Center)</strong>
  opérationnel, sécurisé et entièrement automatisé pour le <strong>Smart Campus UPL</strong>. En combinant
  <strong>Zabbix 7.0 LTS</strong>, des sondes réseau et applicatives (SNMPv3 <code>authPriv</code>, Agent 2, DNS, DHCP, LDAP,
  Web/Moodle, Mail, SOC, IoT), un contrat <strong>SLA à 99,9 %</strong>, un <strong>kit d'intégration en 1 commande</strong> pour
  les 13 autres groupes et un <strong>Bot Telegram temps réel auto-actualisé</strong>, notre solution répond à 100 % des
  exigences du cahier des charges et est immédiatement prête pour l'intégration collective et la soutenance.
</p>

</body>
</html>
"""
    weasyprint.HTML(string=html).write_pdf(OUT_PDF)
    print(f"✅ Rapport Officiel G12 généré : {OUT_PDF} ({os.path.getsize(OUT_PDF)} octets)")


if __name__ == "__main__":
    build()
