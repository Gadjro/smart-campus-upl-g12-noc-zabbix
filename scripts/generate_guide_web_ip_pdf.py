#!/usr/bin/env python3
"""
Génère le Guide PDF Ultra-Propre (Strictement 2 couleurs : Blanc + Bleu Marine)
1) Explication détaillée de chaque menu de l'interface Web Zabbix 7.0 LTS
2) Plan d'adressage complet des 15 VLANs (pourquoi chaque sous-réseau & masque)
3) Plan d'adressage complet des 22 serveurs officiels (G01 à G14) & règle des dizaines
"""

import os
import weasyprint

OUT_PDF = "/home/marcandre8/.gemini/antigravity/scratch/smart-campus-g12-noc/docs/Guide_Interface_Zabbix_et_Plan_IP_SmartCampus_UPL.pdf"

HTML = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>Guide Interface Web Zabbix & Plan d'Adressage IP — Smart Campus UPL</title>
<style>
  /* STRICTEMENT 2 COULEURS : Blanc (#ffffff) + Bleu Marine (#1e3a8a) et ses nuances douces */
  @page {
    size: A4;
    margin: 18mm 15mm 18mm 15mm;
    @top-left {
      content: "SMART CAMPUS UPL · GUIDE INTERFACE ZABBIX & PLAN IP OFFICIEL";
      font-family: "DejaVu Sans", sans-serif;
      font-size: 7.4pt;
      color: #64748b;
    }
    @top-right {
      content: "Groupe 12 · Licence 3 R&T";
      font-family: "DejaVu Sans", sans-serif;
      font-size: 7.4pt;
      font-weight: bold;
      color: #1e3a8a;
    }
    @bottom-left {
      content: "Université Polytechnique du Littoral (UPL) · Référentiel campus.test";
      font-family: "DejaVu Sans", sans-serif;
      font-size: 7.4pt;
      color: #94a3b8;
    }
    @bottom-right {
      content: "Page " counter(page) " / " counter(pages);
      font-family: "DejaVu Sans", sans-serif;
      font-size: 7.6pt;
      font-weight: bold;
      color: #1e3a8a;
    }
  }
  @page :first {
    margin: 0;
    @top-left { content: none; }
    @top-right { content: none; }
    @bottom-left { content: none; }
    @bottom-right { content: none; }
  }

  * { box-sizing: border-box; }
  body {
    font-family: "DejaVu Sans", sans-serif;
    font-size: 9.2pt;
    line-height: 1.52;
    color: #1e293b;
    background: #ffffff;
    margin: 0;
  }

  /* Cover (2 colors: White + Navy Blue) */
  .cover {
    width: 210mm;
    height: 297mm;
    background: #ffffff;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    page-break-after: always;
  }
  .cover-band {
    height: 14mm;
    background: #1e3a8a;
  }
  .cover-main {
    padding: 22mm 20mm 16mm 20mm;
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .tag {
    display: inline-block;
    background: #eff6ff;
    color: #1e3a8a;
    border: 1px solid #bfdbfe;
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 8.4pt;
    font-weight: bold;
    letter-spacing: 0.4px;
    text-transform: uppercase;
  }
  .cover h1 {
    font-size: 27pt;
    line-height: 1.18;
    color: #0f172a;
    margin: 20px 0 12px 0;
  }
  .cover h1 span { color: #1e3a8a; }
  .cover .lead {
    font-size: 11.2pt;
    color: #475569;
    max-width: 162mm;
    line-height: 1.58;
  }
  .cover-grid {
    display: flex;
    gap: 12px;
    margin: 22px 0;
  }
  .c-card {
    flex: 1;
    background: #f8fafc;
    border: 1px solid #dbeafe;
    border-top: 4px solid #1e3a8a;
    border-radius: 8px;
    padding: 14px;
  }
  .c-card .k { font-size: 7.4pt; font-weight: bold; color: #1e3a8a; text-transform: uppercase; margin-bottom: 4px; }
  .c-card .v { font-size: 10.8pt; font-weight: bold; color: #0f172a; margin-bottom: 4px; }
  .c-card .d { font-size: 8.1pt; color: #475569; }
  .cover-box {
    background: #eff6ff;
    border-left: 4px solid #1e3a8a;
    border-radius: 6px;
    padding: 14px 16px;
    font-size: 9pt;
    color: #1e3a8a;
  }
  .cover-foot {
    padding: 10mm 20mm;
    background: #f8fafc;
    border-top: 1px solid #e2e8f0;
    display: flex;
    justify-content: space-between;
    font-size: 8.4pt;
    color: #64748b;
  }

  /* Typography */
  h2 {
    font-size: 13.8pt;
    color: #1e3a8a;
    border-bottom: 2px solid #dbeafe;
    padding-bottom: 5px;
    margin: 18px 0 10px 0;
    page-break-after: avoid;
  }
  h2 .num {
    display: inline-block;
    background: #1e3a8a;
    color: #ffffff;
    font-size: 9.2pt;
    padding: 2px 9px;
    border-radius: 4px;
    margin-right: 7px;
    vertical-align: middle;
  }
  h3 {
    font-size: 10.3pt;
    color: #1e3a8a;
    margin: 13px 0 5px 0;
    page-break-after: avoid;
  }
  p { margin: 4px 0 8px 0; }
  ul { margin: 4px 0 9px 0; padding-left: 18px; }
  li { margin-bottom: 3.5px; }
  code {
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 7.8pt;
    background: #eff6ff;
    color: #1e3a8a;
    padding: 1px 4.5px;
    border-radius: 3px;
  }

  /* Modern 2-color cards & callouts */
  .callout {
    background: #eff6ff;
    border-left: 4px solid #1e3a8a;
    border-radius: 6px;
    padding: 10px 13px;
    margin: 10px 0;
    page-break-inside: avoid;
  }
  .menu-card {
    background: #ffffff;
    border: 1px solid #dbeafe;
    border-left: 4px solid #1e3a8a;
    border-radius: 7px;
    padding: 9px 13px;
    margin-bottom: 8px;
    page-break-inside: avoid;
  }
  .menu-title {
    font-weight: bold;
    font-size: 9.8pt;
    color: #1e3a8a;
    margin-bottom: 3px;
  }
  .chain {
    display: flex;
    gap: 6px;
    margin: 10px 0 14px 0;
    page-break-inside: avoid;
  }
  .chain-step {
    flex: 1;
    background: #f8fafc;
    border: 1px solid #bfdbfe;
    border-radius: 6px;
    padding: 7px 6px;
    text-align: center;
  }
  .chain-step .t { font-weight: bold; font-size: 8.2pt; color: #1e3a8a; }
  .chain-step .s { font-size: 7.2pt; color: #475569; margin-top: 2px; }

  /* Modern clean tables */
  .tbl-wrap {
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    overflow: hidden;
    margin: 8px 0 14px 0;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 8pt;
    line-height: 1.4;
  }
  th {
    background: #1e3a8a;
    color: #ffffff;
    padding: 6.5px 8px;
    text-align: left;
    font-weight: bold;
    letter-spacing: 0.2px;
  }
  td {
    border-bottom: 1px solid #e2e8f0;
    padding: 5.2px 8px;
    vertical-align: top;
  }
  tr:last-child td { border-bottom: none; }
  tr:nth-child(even) td { background: #f8fafc; }
  tr { page-break-inside: avoid; }
  .vlan-badge {
    display: inline-block;
    background: #eff6ff;
    color: #1e3a8a;
    border: 1px solid #bfdbfe;
    font-weight: bold;
    font-size: 7.5pt;
    padding: 1px 6px;
    border-radius: 10px;
  }
  .pb { page-break-before: always; }
</style>
</head>
<body>

<!-- ==================== PAGE 1 : COUVERTURE ==================== -->
<div class="cover">
  <div class="cover-band"></div>
  <div class="cover-main">
    <div>
      <div class="tag">Smart Campus UPL · Manuel Pratique &amp; Référentiel Officiel</div>
      <h1>Guide Complet : <span>Interface Web Zabbix</span> &amp; <span>Plan d'Adressage IP</span></h1>
      <p class="lead">
        Document de référence clair, structuré et facile à comprendre : visite détaillée de chaque menu de
        l'interface graphique <strong>Zabbix 7.0 LTS</strong> (<code>http://localhost:8088</code>), logique complète des
        <strong>15 VLANs</strong> et table officielle des <strong>22 serveurs (Groupes 01 à 14)</strong> avec
        l'explication simple du rôle de chaque adresse IP.
      </p>

      <div class="cover-grid">
        <div class="c-card">
          <div class="k">Partie 1 · Interface Web</div>
          <div class="v">Zabbix 7.0 LTS</div>
          <div class="d">Chaque onglet du menu gauche expliqué clairement pour configurer et démontrer en soutenance.</div>
        </div>
        <div class="c-card">
          <div class="k">Partie 2 · Réseau Campus</div>
          <div class="v">15 VLANs Officiels</div>
          <div class="d">De 10.10.10.0/24 à 10.10.68.0/24 : taille des masques (/24, /23, /22, /20) et rôles.</div>
        </div>
        <div class="c-card">
          <div class="k">Partie 3 · Serveurs</div>
          <div class="v">22 Serveurs · G01–G14</div>
          <div class="d">Toutes les IP fixes par groupe, la règle mnémotechnique des dizaines et les noms DNS.</div>
        </div>
      </div>
    </div>

    <div class="cover-box">
      <strong>Accès rapide à notre NOC (Groupe 12) :</strong><br>
      Interface Web : <code>http://localhost:8088</code> (<code>noc.campus.test</code>) &nbsp;|&nbsp;
      Serveur Zabbix : <code>NMS-01 (10.10.68.11)</code> &nbsp;|&nbsp;
      VLAN 150 : <code>10.10.68.0/24</code>
    </div>
  </div>
  <div class="cover-foot">
    <div><strong>Université Polytechnique du Littoral (UPL)</strong> · Licence 3 Réseaux &amp; Télécommunications</div>
    <div><strong>Groupe 12 (NOC)</strong> · Décembre 2026</div>
  </div>
</div>

<!-- ==================== PARTIE 1 : INTERFACE WEB ZABBIX ==================== -->
<h2><span class="num">1</span> Comprendre la logique interne de Zabbix (les 6 maillons)</h2>
<p>
  Avant de cliquer dans les menus, il suffit de retenir <strong>6 mots</strong> qui résument tout le fonctionnement
  de Zabbix, aussi bien pour notre Smart Campus que pour n'importe quelle grande entreprise :
</p>

<div class="chain">
  <div class="chain-step"><div class="t">1. Host</div><div class="s">La machine ou le routeur à surveiller</div></div>
  <div class="chain-step"><div class="t">2. Interface</div><div class="s">Son IP + Agent (10050) ou SNMPv3 (161)</div></div>
  <div class="chain-step"><div class="t">3. Item</div><div class="s">La question posée toutes les 15 s</div></div>
  <div class="chain-step"><div class="t">4. Trigger</div><div class="s">Le seuil d'alarme (si = 0 → Panne)</div></div>
  <div class="chain-step"><div class="t">5. Action</div><div class="s">Où prévenir (Telegram / Mail)</div></div>
  <div class="chain-step"><div class="t">6. SLA</div><div class="s">Le % de disponibilité (99,9 %)</div></div>
</div>

<h2><span class="num">2</span> Visite détaillée de chaque menu de l'interface Web Zabbix</h2>
<p>
  Lorsque tu ouvres <code>http://localhost:8088</code> (identifiants <code>Admin</code> / <code>zabbix</code>),
  le <strong>menu vertical bleu à gauche</strong> regroupe toutes les fonctions. Voici exactement à quoi sert chaque section :
</p>

<div class="menu-card">
  <div class="menu-title">1. Dashboards (Tableaux de bord)</div>
  <p style="margin:0;">
    <strong>Rôle :</strong> C'est l'écran principal de la tour de contrôle que l'on affiche en grand devant le jury.
    En cliquant sur <strong>« Smart Campus UPL - Tour de Controle NOC G12 »</strong>, tu vois sur une seule page :
    les alertes actives en temps réel, le nombre d'équipements disponibles, l'horloge du NOC (Abidjan),
    le tableau de disponibilité <strong>SLA 99,9 %</strong> et la répartition des incidents par groupe (G01 à G14).
  </p>
</div>

<div class="menu-card">
  <div class="menu-title">2. Monitoring (Observation en direct — lecture seule)</div>
  <ul style="margin:0;">
    <li><strong>Problems :</strong> Liste de toutes les pannes en cours (rouge = <em>Disaster</em>, orange = <em>Average/High</em>) et les incidents récemment résolus (vert = <em>RESOLVED</em>).</li>
    <li><strong>Hosts :</strong> Vue rapide de nos 9 équipements supervisés, leur statut, leurs tags (<code>groupe: G09</code>) et accès direct à leurs graphiques.</li>
    <li><strong>Latest data :</strong> Affiche les <strong>dernières valeurs exactes</strong> reçues toutes les 15 secondes (Ping <code>1</code> = UP, HTTP <code>1</code> = UP, CPU %, RAM libre, espace disque). Le bouton <em>Graph</em> trace la courbe historique.</li>
    <li><strong>Maps :</strong> Permet de dessiner une carte visuelle du campus avec des icônes reliées par des traits qui passent au rouge en cas de coupure.</li>
  </ul>
</div>

<div class="menu-card">
  <div class="menu-title">3. Services (Qualité de service &amp; SLA 99,9 %)</div>
  <ul style="margin:0;">
    <li><strong>Services :</strong> Contient notre <strong>Arbre des Services Critiques</strong> (<code>Smart Campus UPL</code> → G01 Réseau, G03 DHCP, G04 DNS, G05 LDAP, G09 Moodle, G10 Mail). Dès qu'un service tombe, la branche passe immédiatement en rouge.</li>
    <li><strong>SLA &amp; SLA report :</strong> Calcule automatiquement le pourcentage réel de disponibilité par semaine/mois face à notre objectif de <strong>99,9 %</strong>.</li>
  </ul>
</div>

<div class="menu-card">
  <div class="menu-title">4. Data collection (Atelier de configuration — là où tout se crée)</div>
  <ul style="margin:0;">
    <li><strong>Host groups :</strong> Les dossiers qui rangent proprement les serveurs par groupe (<code>UPL-G01-Reseau-Routage</code> jusqu'à <code>UPL-G14-IoT-Edge</code>).</li>
    <li><strong>Templates :</strong> Modèles prêts à l'emploi (ex. <em>Linux by Zabbix agent</em> applique d'un coup +50 sondes CPU, RAM, disques et interfaces réseau).</li>
    <li><strong>Hosts :</strong> C'est ici qu'on clique sur <em>Create host</em> pour ajouter une machine (Nom, Groupe, IP, Interface Agent ou SNMPv3). Sur chaque hôte, on gère :
      <strong>Items</strong> (les sondes de mesure), <strong>Triggers</strong> (les règles d'alerte) et <strong>Web</strong> (les scénarios HTTP vérifiant le code <code>200 OK</code> et le texte de la page Moodle).</li>
  </ul>
</div>

<div class="menu-card">
  <div class="menu-title">5. Alerts, Users &amp; Administration (Notifications, comptes et réglages)</div>
  <ul style="margin:0;">
    <li><strong>Alerts → Media types :</strong> Contient notre Webhook <strong>« Telegram NOC UPL »</strong> (script qui appelle <code>api.telegram.org</code>) et les modèles de messages formatés.</li>
    <li><strong>Alerts → Actions → Trigger actions :</strong> Règle qui relie un incident (Trigger) à l'envoi automatique sur Telegram ou email.</li>
    <li><strong>Users :</strong> Gère les comptes administrateurs, leurs mots de passe, leurs permissions et leurs canaux d'alerte.</li>
    <li><strong>Administration :</strong> Réglages globaux du serveur (fuseau horaire <code>Africa/Abidjan</code>, rétention de l'historique, clés API).</li>
  </ul>
</div>

<!-- ==================== PARTIE 2 : LES 15 VLANS ==================== -->
<h2 class="pb"><span class="num">3</span> Plan d'Adressage Officiel : Les 15 VLANs du Campus</h2>
<p>
  Tout le Smart Campus UPL utilise la plage privée <strong><code>10.10.0.0/16</code></strong>, découpée en
  <strong>15 VLANs isolés</strong> pour séparer les usagers, les serveurs et l'administration.
  <strong>Pourquoi les masques changent (<code>/24</code>, <code>/23</code>, <code>/22</code>, <code>/20</code>) ?</strong>
  Tout simplement selon le <strong>nombre d'appareils</strong> attendus dans chaque zone ! Et dans chaque VLAN,
  l'adresse <strong><code>.1</code></strong> est toujours réservée à la <strong>passerelle virtuelle VRRP</strong> (Groupe 01).
</p>

<div class="tbl-wrap">
<table>
  <thead>
    <tr>
      <th style="width:9%;">VLAN</th>
      <th style="width:19%;">Affectation</th>
      <th style="width:17%;">Sous-réseau IPv4</th>
      <th style="width:10%;">Nb IP</th>
      <th style="width:45%;">Pourquoi ce VLAN et cette taille de sous-réseau ?</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><span class="vlan-badge">10</span></td><td><strong>Administration</strong></td><td><code>10.10.10.0/24</code></td><td>254</td><td>Postes des bureaux administratifs, strictement isolés des étudiants et des invités.</td></tr>
    <tr><td><span class="vlan-badge">20</span></td><td><strong>Enseignants</strong></td><td><code>10.10.20.0/24</code></td><td>254</td><td>Postes et Wi-Fi des professeurs (autorisés à utiliser le VPN distant G06).</td></tr>
    <tr><td><span class="vlan-badge">30</span></td><td><strong>Étudiants</strong></td><td><code>10.10.32.0/20</code></td><td><strong>4 094</strong></td><td><strong>Le plus grand masque (<code>/20</code>)</strong> car des milliers de PC et téléphones étudiants se connectent en même temps.</td></tr>
    <tr><td><span class="vlan-badge">40</span></td><td><strong>Résidences</strong></td><td><code>10.10.48.0/22</code></td><td><strong>1 022</strong></td><td>Masque <code>/22</code> pour fournir une IP à chaque chambre des résidences universitaires.</td></tr>
    <tr><td><span class="vlan-badge">50</span></td><td><strong>Vidéosurveillance</strong></td><td><code>10.10.52.0/24</code></td><td>254</td><td>Caméras IP isolées pour empêcher toute personne non autorisée d'accéder aux flux vidéo.</td></tr>
    <tr><td><span class="vlan-badge">60</span></td><td><strong>IoT (Capteurs)</strong></td><td><code>10.10.54.0/23</code></td><td><strong>510</strong></td><td>Capteurs ESP32/Raspberry Pi et passerelle <code>EDGE-01</code> isolés car les objets IoT sont sensibles.</td></tr>
    <tr><td><span class="vlan-badge">70</span></td><td><strong>Serveurs internes</strong></td><td><code>10.10.56.0/24</code></td><td>254</td><td><strong>Cœur informatique privé</strong> : DHCP, DNS, AD, RADIUS, PKI, Moodle, Base de données, Fichiers, MQTT.</td></tr>
    <tr><td><span class="vlan-badge">80</span></td><td><strong>Téléphonie IP</strong></td><td><code>10.10.57.0/24</code></td><td>254</td><td>Téléphones VoIP isolés afin que le routeur G01 applique une <strong>QoS prioritaire</strong> (voix fluide).</td></tr>
    <tr><td><span class="vlan-badge">90</span></td><td><strong>Management</strong></td><td><code>10.10.58.0/24</code></td><td>254</td><td>Réseau réservé exclusivement à l'administration des routeurs, switchs, bornes Wi-Fi et Proxmox.</td></tr>
    <tr><td><span class="vlan-badge">100</span></td><td><strong>Invités (Wi-Fi)</strong></td><td><code>10.10.60.0/22</code></td><td><strong>1 022</strong></td><td>Visiteurs totalement isolés : accès Internet uniquement, aucun accès aux serveurs du campus.</td></tr>
    <tr><td><span class="vlan-badge">110</span></td><td><strong>DMZ</strong></td><td><code>10.10.64.0/24</code></td><td>254</td><td><strong>Zone tampon semi-publique</strong> pour les serveurs exposés sur Internet (<code>WEB-01/02</code>, <code>MAIL-01</code>).</td></tr>
    <tr><td><span class="vlan-badge">120</span></td><td><strong>Stockage &amp; Backup</strong></td><td><code>10.10.65.0/24</code></td><td>254</td><td>Isole le trafic très lourd des sauvegardes (<code>BACKUP-01</code>) pour ne pas ralentir le réseau usagers.</td></tr>
    <tr><td><span class="vlan-badge">130</span></td><td><strong>Laboratoires</strong></td><td><code>10.10.66.0/24</code></td><td>254</td><td>Salles de travaux pratiques informatiques et réseaux.</td></tr>
    <tr><td><span class="vlan-badge">140</span></td><td><strong>Cluster Proxmox</strong></td><td><code>10.10.67.0/24</code></td><td>254</td><td>Réseau privé très rapide dédié à la synchronisation et migration HA des machines virtuelles (G02).</td></tr>
    <tr><td><span class="vlan-badge">150</span></td><td><strong>Supervision &amp; Sécu</strong></td><td><code>10.10.68.0/24</code></td><td>254</td><td><strong>NOTRE VLAN (G12 NOC + G13 SOC)</strong> : zone protégée pour surveiller tout le campus 24h/24.</td></tr>
  </tbody>
</table>
</div>

<!-- ==================== PARTIE 3 : LES 22 SERVEURS ==================== -->
<h2 class="pb"><span class="num">4</span> Plan d'Adressage Officiel : Les 22 Serveurs (Groupes 01 à 14)</h2>

<div class="callout">
  <strong>L'astuce magique pour retenir toutes les IP en 1 minute (la règle des dizaines) :</strong><br>
  Dans le <strong>VLAN 70 (<code>10.10.56.x</code>)</strong>, chaque groupe possède sa propre dizaine :<br>
  <code>.11–.12</code> = <strong>G03 DHCP</strong> &nbsp;·&nbsp;
  <code>.21–.22</code> = <strong>G04 DNS</strong> &nbsp;·&nbsp;
  <code>.31–.32</code> = <strong>G05 AD/LDAP</strong> &nbsp;·&nbsp;
  <code>.41–.43</code> = <strong>G07 RADIUS/PKI</strong> &nbsp;·&nbsp;
  <code>.51–.52</code> = <strong>G09 Moodle/DB</strong> &nbsp;·&nbsp;
  <code>.71</code> = <strong>G11 Fichiers</strong> &nbsp;·&nbsp;
  <code>.101</code> = <strong>G14 MQTT</strong>.<br>
  Et dans notre <strong>VLAN 150 (<code>10.10.68.x</code>)</strong> :
  <code>.11–.12</code> = <strong>G12 (NOC &amp; NetBox)</strong> &nbsp;·&nbsp;
  <code>.21–.22</code> = <strong>G13 (SOC Wazuh &amp; IDS Suricata)</strong>.
</div>

<div class="tbl-wrap">
<table>
  <thead>
    <tr>
      <th style="width:9%;">Groupe</th>
      <th style="width:15%;">Serveur</th>
      <th style="width:16%;">Adresse IP</th>
      <th style="width:9%;">VLAN</th>
      <th style="width:19%;">Nom DNS</th>
      <th style="width:32%;">Rôle &amp; justification de l'IP</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><strong>G01</strong></td><td><code>CORE-A / B</code></td><td><code>10.10.X.1</code> (.2/.3)</td><td>Tous</td><td>—</td><td><code>.1</code> = passerelle virtuelle VRRP partagée entre les 2 routeurs cœur OSPF.</td></tr>
    <tr><td><strong>G02</strong></td><td>Nœuds Proxmox</td><td>VLAN 90 / 140</td><td>90/140</td><td><code>cloud.campus.test</code></td><td>Héberge les VM de tous les groupes ; réplication cluster isolée sur VLAN 140.</td></tr>
    <tr><td><strong>G03</strong></td><td><code>DHCP-01 / 02</code></td><td><code>10.10.56.11</code> / <code>.12</code></td><td>70</td><td>—</td><td>Dizaine <code>.10</code> : 2 serveurs Kea DHCP en HA Hot Standby (continuité d'attribution IP).</td></tr>
    <tr><td><strong>G04</strong></td><td><code>DNS-01 / 02</code></td><td><code>10.10.56.21</code> / <code>.22</code></td><td>70</td><td><code>campus.test</code></td><td>Dizaine <code>.20</code> : 2 serveurs BIND9 redondants (zones directes/inverses + TSIG).</td></tr>
    <tr><td><strong>G05</strong></td><td><code>DC-01 / 02</code></td><td><code>10.10.56.31</code> / <code>.32</code></td><td>70</td><td><code>ad.campus.test</code></td><td>Dizaine <code>.30</code> : 2 contrôleurs Samba AD répliqués (comptes uniques LDAP/Kerberos).</td></tr>
    <tr><td><strong>G06</strong></td><td>OPNsense A/B</td><td>Périmètre / DMZ</td><td>Tous</td><td><code>vpn.campus.test</code></td><td>Double pare-feu CARP/pfsync filtrant Internet, DMZ, inter-VLAN et accès VPN.</td></tr>
    <tr><td><strong>G07</strong></td><td><code>RADIUS-01 / 02</code></td><td><code>10.10.56.41</code> / <code>.42</code></td><td>70</td><td>—</td><td>Dizaine <code>.40</code> : 2 serveurs FreeRADIUS 802.1X / EAP-TLS pour contrôler l'accès réseau.</td></tr>
    <tr><td><strong>G07</strong></td><td><code>PKI-ISSUING</code></td><td><code>10.10.56.43</code></td><td>70</td><td>—</td><td>Autorité de certification interne qui signe les certificats HTTPS des serveurs.</td></tr>
    <tr><td><strong>G08</strong></td><td>Bornes Wi-Fi</td><td>VLAN 90 (mgmt)</td><td>90</td><td>—</td><td>Points d'accès OpenWrt/hostapd diffusant les SSID Campus (WPA3) et Invités (VLAN 100).</td></tr>
    <tr><td><strong>G09</strong></td><td><code>WEB-01 / 02</code></td><td><code>10.10.64.11</code> / <code>.12</code></td><td><strong>110</strong></td><td><code>www / intranet</code></td><td>Frontaux Nginx placés en <strong>DMZ</strong> (répartition de charge + Reverse Proxy HTTPS).</td></tr>
    <tr><td><strong>G09</strong></td><td><code>LMS-01 / DB-01</code></td><td><code>10.10.56.51</code> / <code>.52</code></td><td>70</td><td><code>moodle.campus.test</code></td><td>Dizaine <code>.50</code> : Moodle et sa base PostgreSQL protégés en interne (jamais exposés en DMZ).</td></tr>
    <tr><td><strong>G10</strong></td><td><code>MAIL-01</code></td><td><code>10.10.64.21</code></td><td><strong>110</strong></td><td><code>mail / webmail</code></td><td>Messagerie Postfix/Dovecot/Roundcube en <strong>DMZ</strong> pour échanger les emails.</td></tr>
    <tr><td><strong>G11</strong></td><td><code>FILE-01</code></td><td><code>10.10.56.71</code></td><td>70</td><td><code>files.campus.test</code></td><td>Dizaine <code>.70</code> : serveur de fichiers Samba/NFS relié aux permissions de l'annuaire AD.</td></tr>
    <tr><td><strong>G11</strong></td><td><code>BACKUP-01</code></td><td><code>10.10.65.11</code></td><td><strong>120</strong></td><td>—</td><td>Isolé dans le <strong>VLAN 120 Backup</strong> pour les sauvegardes 3-2-1 de tous les groupes.</td></tr>
    <tr><td><strong>G12</strong></td><td><strong><code>NMS-01</code></strong></td><td><strong><code>10.10.68.11</code></strong></td><td><strong>150</strong></td><td><code>noc.campus.test</code></td><td><strong>NOTRE SERVEUR ZABBIX 7.0 LTS</strong> : cœur de la supervision, alertes, SLA et Bot Telegram.</td></tr>
    <tr><td><strong>G12</strong></td><td><strong><code>NETBOX-01</code></strong></td><td><strong><code>10.10.68.12</code></strong></td><td><strong>150</strong></td><td><code>netbox.campus.test</code></td><td><strong>NOTRE SERVEUR INVENTAIRE</strong> : gestion des 15 VLANs, IP (IPAM) et équipements (DCIM).</td></tr>
    <tr><td><strong>G13</strong></td><td><code>SIEM-01 / IDS-01</code></td><td><code>10.10.68.21</code> / <code>.22</code></td><td><strong>150</strong></td><td><code>soc.campus.test</code></td><td>Dizaine <code>.20</code> du VLAN 150 : Wazuh (SIEM) et Suricata (IDS) pour la cybersécurité.</td></tr>
    <tr><td><strong>G14</strong></td><td><code>MQTT-01</code></td><td><code>10.10.56.101</code></td><td>70</td><td><code>iot.campus.test</code></td><td>Broker Mosquitto central dans le VLAN 70 recevant les mesures environnementales.</td></tr>
    <tr><td><strong>G14</strong></td><td><code>EDGE-01</code></td><td><code>10.10.54.11</code></td><td><strong>60</strong></td><td>—</td><td>Passerelle Edge dans le <strong>VLAN 60 IoT</strong> qui filtre les données au plus près des capteurs.</td></tr>
  </tbody>
</table>
</div>

<h3>Résumé express pour briller le jour de la soutenance</h3>
<div class="callout">
  <strong>1.</strong> Les serveurs accessibles depuis l'extérieur (<code>WEB-01/02</code>, <code>MAIL-01</code>) sont toujours en <strong>DMZ (VLAN 110 · <code>10.10.64.x</code>)</strong>.<br>
  <strong>2.</strong> Les bases de données et services critiques internes (<code>DHCP</code>, <code>DNS</code>, <code>AD</code>, <code>LMS/DB</code>, <code>FILE</code>, <code>MQTT</code>) sont protégés dans le <strong>VLAN 70 (<code>10.10.56.x</code>)</strong>.<br>
  <strong>3.</strong> Notre supervision <strong>NOC (G12)</strong> et la sécurité <strong>SOC (G13)</strong> partagent le <strong>VLAN 150 (<code>10.10.68.x</code>)</strong>, isolé pour surveiller le campus sans compromission.<br>
  <strong>4.</strong> Dans Zabbix Web (<code>http://localhost:8088</code>) : <strong>Data collection</strong> sert à <em>configurer</em>, <strong>Monitoring</strong> sert à <em>observer</em>, <strong>Services</strong> calcule les <em>SLA 99,9 %</em>, et <strong>Alerts</strong> envoie vers <em>Telegram</em> !
</div>

</body>
</html>
"""

weasyprint.HTML(string=HTML).write_pdf(OUT_PDF)
print(f"✅ Guide 2 couleurs généré : {OUT_PDF} ({os.path.getsize(OUT_PDF)} octets)")
