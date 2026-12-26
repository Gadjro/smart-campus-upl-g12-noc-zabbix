#!/usr/bin/env python3
"""
RAPPORT TECHNIQUE FINAL — GROUPE 12 (NOC)
UTT LOKO — Université Tertiaire & Technologique · République de Côte d'Ivoire
Participants : DJAKO GADJRO MARC ANDRE & TARNAGDA MARIAM

Design :
  - Page de garde officielle avec logos UTT LOKO + Armoiries Côte d'Ivoire
  - Strictement 2 couleurs : Blanc (#ffffff) + Bleu Marine (#1e3a8a) et nuances douces
  - Mise en page très aérée, fluide, jamais étouffée (1 figure bien espacée par bloc)
  - Motif technologique géométrique discret en bas à droite de chaque page
  - Schéma d'architecture épuré (sans surcharge VLAN)
  - Zéro mention de kit/script externe, zéro fiche Q&A, zéro checklist
"""

import os
import weasyprint

BASE_DIR = "/home/marcandre8/.gemini/antigravity/scratch/smart-campus-g12-noc"
SHOT_DIR = os.path.join(BASE_DIR, "docs", "screenshots")
OUT_PDF = os.path.join(BASE_DIR, "docs", "Rapport_Final_Projet_G12_NOC_Zabbix_UPL.pdf")

LOGO_LOKO = "/home/marcandre8/.gemini/antigravity/brain/910fa43e-8e0c-439e-8d17-05e01033e474/.user_uploaded/media_1797552829869.png"
LOGO_CI = "/home/marcandre8/.gemini/antigravity/brain/910fa43e-8e0c-439e-8d17-05e01033e474/.user_uploaded/media_1797552851605.png"


def shot_page(filename: str, fig_num: int, title: str, intro: str, interpretation: str) -> str:
    path = os.path.join(SHOT_DIR, filename)
    if not os.path.exists(path):
        return f'<div class="callout">Capture manquante : {filename}</div>'
    return f"""
    <div class="shot-section">
      <h3>Figure {fig_num} — {title}</h3>
      <p class="lead-p">{intro}</p>
      <div class="shot-frame">
        <img src="file://{path}" alt="{title}"/>
      </div>
      <div class="interp-box">
        <div class="interp-lbl">Interprétation</div>
        <p style="margin:0;">{interpretation}</p>
      </div>
    </div>
    """


def build_pdf():
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>Rapport Final — Groupe 12 : Supervision NOC (DJAKO &amp; TARNAGDA)</title>
<style>
  /* STRICTEMENT 2 COULEURS : Blanc (#ffffff) + Bleu Marine (#1e3a8a) et ses nuances douces */
  @page {{
    size: A4;
    margin: 22mm 18mm 24mm 18mm;
    @top-left {{
      content: "UTT LOKO · LICENCE 3 RÉSEAUX & TÉLÉCOMMUNICATIONS";
      font-family: "DejaVu Sans", sans-serif;
      font-size: 7.4pt;
      color: #64748b;
      letter-spacing: 0.4px;
    }}
    @top-right {{
      content: "GROUPE 12 · SUPERVISION NOC";
      font-family: "DejaVu Sans", sans-serif;
      font-size: 7.4pt;
      font-weight: bold;
      color: #1e3a8a;
    }}
    @bottom-left {{
      content: "Projet Intégrateur Smart Campus — Zabbix 7.0 LTS & Bot Telegram";
      font-family: "DejaVu Sans", sans-serif;
      font-size: 7.4pt;
      color: #94a3b8;
    }}
    @bottom-right {{
      content: "Page " counter(page) " / " counter(pages);
      font-family: "DejaVu Sans", sans-serif;
      font-size: 7.8pt;
      font-weight: bold;
      color: #1e3a8a;
      padding-right: 16mm;
    }}
  }}
  @page :first {{
    margin: 0;
    @top-left {{ content: none; }}
    @top-right {{ content: none; }}
    @bottom-left {{ content: none; }}
    @bottom-right {{ content: none; }}
  }}

  * {{ box-sizing: border-box; }}
  body {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 9.8pt;
    line-height: 1.65;
    color: #1e293b;
    background: #ffffff;
    margin: 0;
  }}

  /* Motif technologique géométrique très discret en bas à droite de chaque page */
  .tech-motif {{
    position: fixed;
    bottom: -14mm;
    right: -12mm;
    width: 32mm;
    height: 32mm;
    z-index: -1;
    opacity: 0.18;
  }}

  /* ===== PAGE DE GARDE OFFICIELLE (UTT LOKO + CÔTE D'IVOIRE) ===== */
  .cover {{
    width: 210mm;
    height: 297mm;
    background: #ffffff;
    padding: 18mm 20mm 16mm 20mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    page-break-after: always;
    position: relative;
  }}
  .cover-border {{
    position: absolute;
    top: 10mm;
    left: 10mm;
    right: 10mm;
    bottom: 10mm;
    border: 1.5px solid #dbeafe;
    border-top: 5px solid #1e3a8a;
    pointer-events: none;
  }}
  .cover-header {{
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    padding-bottom: 10mm;
    border-bottom: 1px solid #dbeafe;
  }}
  .hdr-col {{
    width: 44%;
    text-align: center;
  }}
  .hdr-col img {{
    height: 22mm;
    object-fit: contain;
    margin-bottom: 4px;
  }}
  .hdr-title {{
    font-size: 8.4pt;
    font-weight: bold;
    color: #1e3a8a;
    text-transform: uppercase;
    letter-spacing: 0.3px;
  }}
  .hdr-sub {{
    font-size: 7.6pt;
    color: #64748b;
    font-style: italic;
  }}

  .cover-mid {{
    text-align: center;
    padding: 12mm 6mm;
  }}
  .cover-label {{
    display: inline-block;
    background: #eff6ff;
    color: #1e3a8a;
    border: 1px solid #bfdbfe;
    padding: 6px 18px;
    border-radius: 20px;
    font-size: 8.8pt;
    font-weight: bold;
    letter-spacing: 0.7px;
    text-transform: uppercase;
    margin-bottom: 14mm;
  }}
  .theme-box {{
    background: #f8fafc;
    border: 1px solid #dbeafe;
    border-left: 5px solid #1e3a8a;
    border-right: 5px solid #1e3a8a;
    border-radius: 8px;
    padding: 12mm 10mm;
    margin-bottom: 12mm;
  }}
  .theme-kicker {{
    font-size: 8.5pt;
    font-weight: bold;
    color: #1e3a8a;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 6px;
  }}
  .theme-box h1 {{
    font-size: 21pt;
    line-height: 1.28;
    color: #0f172a;
    margin: 0 0 8px 0;
  }}
  .theme-box .sub {{
    font-size: 10.2pt;
    color: #475569;
    margin: 0;
  }}

  .authors-box {{
    display: inline-block;
    text-align: left;
    background: #ffffff;
    border: 1px solid #bfdbfe;
    border-radius: 8px;
    padding: 12px 24px;
    min-width: 118mm;
  }}
  .authors-lbl {{
    font-size: 8pt;
    font-weight: bold;
    color: #1e3a8a;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    margin-bottom: 6px;
    border-bottom: 1px solid #eff6ff;
    padding-bottom: 4px;
  }}
  .author-name {{
    font-size: 10.8pt;
    font-weight: bold;
    color: #0f172a;
    margin: 4px 0;
  }}

  .cover-bottom {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 8mm;
    border-top: 1px solid #dbeafe;
    font-size: 8.8pt;
    color: #475569;
  }}
  .cover-bottom strong {{ color: #1e3a8a; }}

  /* ===== TITRES & TEXTE AÉRÉ ===== */
  h2 {{
    font-size: 14.5pt;
    color: #1e3a8a;
    border-bottom: 1.8px solid #dbeafe;
    padding-bottom: 6px;
    margin: 0 0 14px 0;
    page-break-after: avoid;
  }}
  h2 .num {{
    display: inline-block;
    background: #1e3a8a;
    color: #ffffff;
    font-size: 9.5pt;
    padding: 2px 9px;
    border-radius: 4px;
    margin-right: 8px;
    vertical-align: middle;
  }}
  h3 {{
    font-size: 11pt;
    color: #1e3a8a;
    margin: 14px 0 8px 0;
    page-break-after: avoid;
  }}
  p {{ margin: 0 0 11px 0; }}
  ul {{ margin: 4px 0 12px 0; padding-left: 20px; }}
  li {{ margin-bottom: 5px; }}
  code {{
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 8.3pt;
    background: #eff6ff;
    color: #1e3a8a;
    padding: 1.5px 5px;
    border-radius: 3px;
  }}

  .callout {{
    background: #eff6ff;
    border-left: 4px solid #1e3a8a;
    border-radius: 6px;
    padding: 12px 16px;
    margin: 14px 0;
    page-break-inside: avoid;
  }}

  /* ===== SOMMAIRE AÉRÉ ===== */
  .toc {{
    background: #f8fafc;
    border: 1px solid #dbeafe;
    border-radius: 8px;
    padding: 16px 20px;
    margin: 14px 0 18px 0;
  }}
  .toc-row {{
    display: flex;
    justify-content: space-between;
    padding: 7px 0;
    border-bottom: 1px dashed #dbeafe;
    font-size: 9.5pt;
  }}
  .toc-row:last-child {{ border-bottom: none; }}
  .toc-tag {{ color: #1e3a8a; font-weight: bold; font-size: 8.6pt; }}

  /* ===== TABLEAUX MODERNES AÉRÉS (2 COULEURS) ===== */
  .tbl-wrap {{
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    overflow: hidden;
    margin: 12px 0 18px 0;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.6pt;
    line-height: 1.5;
  }}
  th {{
    background: #1e3a8a;
    color: #ffffff;
    padding: 8px 10px;
    text-align: left;
    font-weight: bold;
  }}
  td {{
    border-bottom: 1px solid #e2e8f0;
    padding: 7px 10px;
    vertical-align: top;
  }}
  tr:last-child td {{ border-bottom: none; }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  tr {{ page-break-inside: avoid; }}
  .pill {{
    display: inline-block;
    background: #eff6ff;
    color: #1e3a8a;
    border: 1px solid #bfdbfe;
    font-weight: bold;
    font-size: 7.6pt;
    padding: 2px 8px;
    border-radius: 10px;
  }}

  /* ===== CAPTURES AÉRÉES (1 GRANDE FIGURE PAR BLOC) ===== */
  .shot-section {{
    margin-bottom: 16px;
    page-break-inside: avoid;
  }}
  .lead-p {{
    font-size: 9.2pt;
    color: #475569;
    margin-bottom: 10px;
  }}
  .shot-frame {{
    background: #ffffff;
    border: 1px solid #bfdbfe;
    border-radius: 8px;
    padding: 8px;
    margin-bottom: 12px;
    text-align: center;
  }}
  .shot-frame img {{
    width: 100%;
    max-height: 128mm;
    object-fit: contain;
    border-radius: 4px;
    display: block;
    margin: 0 auto;
  }}
  .interp-box {{
    background: #f8fafc;
    border: 1px solid #dbeafe;
    border-left: 4px solid #1e3a8a;
    border-radius: 6px;
    padding: 11px 14px;
    font-size: 9.2pt;
  }}
  .interp-lbl {{
    font-size: 8.2pt;
    font-weight: bold;
    color: #1e3a8a;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 4px;
  }}

  .grid-2 {{
    display: flex;
    gap: 14px;
    margin: 14px 0;
    page-break-inside: avoid;
  }}
  .box-col {{
    flex: 1;
    background: #f8fafc;
    border: 1px solid #dbeafe;
    border-top: 3.5px solid #1e3a8a;
    border-radius: 8px;
    padding: 14px 16px;
  }}
  .svg-wrap {{
    text-align: center;
    margin: 16px 0 18px 0;
    page-break-inside: avoid;
  }}
  .pb {{ page-break-before: always; }}
</style>
</head>
<body>

<!-- MOTIF TECHNOLOGIQUE DISCRET EN BAS À DROITE DE CHAQUE PAGE -->
<div class="tech-motif">
  <svg viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg">
    <g stroke="#1e3a8a" stroke-width="1.6" fill="none">
      <path d="M120 22 L84 22 L68 38 L68 64"/>
      <path d="M120 50 L94 50 L80 64 L80 120"/>
      <path d="M120 78 L100 78 L100 120"/>
      <path d="M44 120 L44 90 L58 76 L58 48"/>
      <circle cx="68" cy="64" r="3.8" fill="#1e3a8a"/>
      <circle cx="58" cy="48" r="3.2" fill="#1e3a8a"/>
      <circle cx="84" cy="22" r="3" fill="#ffffff"/>
      <circle cx="100" cy="78" r="3.2" fill="#ffffff"/>
      <rect x="38" y="86" width="12" height="12" rx="2" fill="#eff6ff"/>
    </g>
  </svg>
</div>

<!-- ==================== PAGE 1 : PAGE DE GARDE OFFICIELLE ==================== -->
<div class="cover">
  <div class="cover-border"></div>

  <div class="cover-header">
    <div class="hdr-col">
      <img src="file://{LOGO_LOKO}" alt="UTT LOKO"/>
      <div class="hdr-title">Université Tertiaire &amp; Technologique LOKO</div>
      <div class="hdr-sub">Filière Réseaux et Télécommunications</div>
    </div>
    <div class="hdr-col">
      <img src="file://{LOGO_CI}" alt="République de Côte d'Ivoire"/>
      <div class="hdr-title">République de Côte d'Ivoire</div>
      <div class="hdr-sub">Union – Discipline – Travail</div>
    </div>
  </div>

  <div class="cover-mid">
    <div class="cover-label">Projet Intégrateur · Smart Campus · Groupe 12</div>

    <div class="theme-box">
      <div class="theme-kicker">Thème du Projet</div>
      <h1>Supervision, Inventaire et Gestion des Performances d'un Smart Campus</h1>
      <p class="sub">
        Mise en place du Centre d'Opérations Réseau (NOC) sous <strong>Zabbix 7.0 LTS</strong>
        avec système d'alertes temps réel par <strong>Bot Telegram</strong>
      </p>
    </div>

    <div class="authors-box">
      <div class="authors-lbl">Réalisé par le binôme (Groupe 12)</div>
      <div class="author-name">• DJAKO GADJRO MARC ANDRE</div>
      <div class="author-name">• TARNAGDA MARIAM</div>
    </div>
  </div>

  <div class="cover-bottom">
    <div><strong>Niveau :</strong> Licence 3 · Réseaux &amp; Télécommunications</div>
    <div><strong>Année Académique :</strong> 2025 – 2026</div>
  </div>
</div>

<!-- ==================== PAGE 2 : SOMMAIRE ==================== -->
<h2><span class="num">0</span> Sommaire</h2>
<div class="toc">
  <div class="toc-row"><span><strong>1.</strong> Présentation du projet et respect du cahier des charges (Groupe 12)</span><span class="toc-tag">Introduction</span></div>
  <div class="toc-row"><span><strong>2.</strong> Étude comparative des solutions de supervision (Zabbix vs LibreNMS)</span><span class="toc-tag">Choix technique</span></div>
  <div class="toc-row"><span><strong>3.</strong> Architecture logique épurée du NOC et fonctionnement global</span><span class="toc-tag">Architecture</span></div>
  <div class="toc-row"><span><strong>4.</strong> Supervision transversale des services du Smart Campus</span><span class="toc-tag">Périmètre</span></div>
  <div class="toc-row"><span><strong>5.</strong> Déploiement, preuves de configuration et interprétation des captures</span><span class="toc-tag">Figures 1 à 7</span></div>
  <div class="toc-row"><span><strong>6.</strong> Alerting mobile temps réel : conception du Bot Telegram NOC</span><span class="toc-tag">Innovation</span></div>
  <div class="toc-row"><span><strong>7.</strong> Sécurité, sauvegarde et continuité de service (PRA)</span><span class="toc-tag">Résilience</span></div>
  <div class="toc-row"><span><strong>8.</strong> Conclusion générale</span><span class="toc-tag">Bilan</span></div>
</div>

<div class="callout" style="margin-top:22px;">
  <strong>Objectif de ce rapport :</strong> Présenter de manière claire, structurée et accessible l'ensemble des
  travaux réalisés par le <strong>Groupe 12</strong> pour doter le Smart Campus d'une plateforme de supervision
  moderne, fiable et entièrement validée par des tests en conditions réelles.
</div>

<!-- ==================== PAGE 3 : CAHIER DES CHARGES ==================== -->
<h2 class="pb"><span class="num">1</span> Présentation du Projet &amp; Cahier des Charges</h2>
<p>
  Dans une infrastructure universitaire moderne regroupant des services réseau, pédagogiques, collaboratifs et de
  sécurité, il est indispensable de disposer d'une vision centralisée en temps réel. La mission confiée au
  <strong>Groupe 12</strong> est de mettre en place le <strong>NOC (Network Operations Center)</strong> du campus.
</p>
<p>
  Concrètement, notre plateforme surveille en permanence la santé des équipements et des services critiques,
  mesure leurs performances (CPU, mémoire, stockage, disponibilité) et déclenche automatiquement une alerte dès
  qu'une panne survient.
</p>

<h3>Conformité aux 10 exigences du cahier des charges</h3>
<div class="tbl-wrap">
<table>
  <thead>
    <tr><th style="width:6%;">#</th><th style="width:40%;">Exigence du cahier des charges</th><th style="width:42%;">Réalisation du Groupe 12</th><th style="width:12%;">Statut</th></tr>
  </thead>
  <tbody>
    <tr><td>1</td><td>Installer Zabbix ou LibreNMS</td><td>Déploiement de <strong>Zabbix 7.0.32 LTS</strong> avec PostgreSQL 16 et serveur Web Nginx.</td><td><span class="pill">Validé</span></td></tr>
    <tr><td>2</td><td>Organiser l'inventaire et les adresses IP</td><td>Structuration des équipements par groupes et adresses IP officielles du référentiel.</td><td><span class="pill">Validé</span></td></tr>
    <tr><td>3</td><td>Superviser les équipements en SNMPv3</td><td>Configuration <strong>SNMPv3 authPriv</strong> (SHA-256 + AES-128) sur le routeur cœur.</td><td><span class="pill">Validé</span></td></tr>
    <tr><td>4</td><td>Surveiller les serveurs et services</td><td>Déploiement de <strong>Zabbix Agent 2</strong> et de sondes actives sur les services clés.</td><td><span class="pill">Validé</span></td></tr>
    <tr><td>5</td><td>Mesurer CPU, RAM, stockage et réseau</td><td>Collecte continue des métriques système avec seuils d'alerte automatiques.</td><td><span class="pill">Validé</span></td></tr>
    <tr><td>6</td><td>Contrôler DNS, DHCP, LDAP, Web et Mail</td><td>Sondes dédiées actives toutes les 15 secondes + scénario Web HTTP 200 sur Moodle.</td><td><span class="pill">Validé</span></td></tr>
    <tr><td>7</td><td>Configurer les seuils d'alerte</td><td>Déclencheurs classés par sévérité (Warning, Average, High, Disaster).</td><td><span class="pill">Validé</span></td></tr>
    <tr><td>8</td><td>Produire des tableaux de bord</td><td>Tableau de bord NOC centralisé (72 colonnes) + vue mobile temps réel sur Telegram.</td><td><span class="pill">Validé</span></td></tr>
    <tr><td>9</td><td>Calculer la disponibilité (SLA)</td><td>Arbre des services critiques et contrat <strong>SLA à 99,9 %</strong> suivis en direct.</td><td><span class="pill">Validé</span></td></tr>
    <tr><td>10</td><td>Réaliser le test de réception</td><td>Coupure simulée de Moodle : alerte rouge immédiate puis rétablissement automatique.</td><td><span class="pill">Validé</span></td></tr>
  </tbody>
</table>
</div>

<!-- ==================== PAGE 4 : COMPARATIF & ARCHITECTURE ÉPURÉE ==================== -->
<h2 class="pb"><span class="num">2</span> Étude Comparative : Zabbix 7.0 LTS vs LibreNMS</h2>
<p>
  Le cahier des charges propose deux solutions open-source de référence. Le tableau ci-dessous résume pourquoi
  <strong>Zabbix 7.0 LTS</strong> a été retenu comme socle central de notre NOC :
</p>
<div class="tbl-wrap">
<table>
  <thead>
    <tr><th style="width:24%;">Critère</th><th style="width:38%;">Zabbix 7.0 LTS (Choix retenu)</th><th style="width:38%;">LibreNMS</th></tr>
  </thead>
  <tbody>
    <tr><td><strong>Équipements réseau</strong></td><td>Support complet SNMPv3 chiffré et supervision des interfaces.</td><td>Très spécialisé sur les routeurs et commutateurs.</td></tr>
    <tr><td><strong>Serveurs &amp; services</strong></td><td><strong>Complet :</strong> Agent 2 léger, tests DNS/DHCP/LDAP/SMTP et scénarios Web HTTP 200.</td><td>Orienté réseau ; nécessite des extensions pour les applications.</td></tr>
    <tr><td><strong>Suivi SLA &amp; Alerting</strong></td><td><strong>Calcul SLA 99,9 % natif</strong>, API JSON-RPC et Webhook Telegram intégré.</td><td>Fonctions SLA et automatisations plus basiques.</td></tr>
  </tbody>
</table>
</div>

<h2 style="margin-top:20px;"><span class="num">3</span> Architecture Logique du NOC</h2>
<p>
  Notre architecture suit une logique simple et fluide en trois étapes : la <strong>collecte</strong> auprès des
  équipements du campus, le <strong>traitement centralisé</strong> sur la plateforme Zabbix, puis la
  <strong>restitution en temps réel</strong> vers les administrateurs.
</p>

<div class="svg-wrap">
<svg width="100%" viewBox="0 0 740 235" xmlns="http://www.w3.org/2000/svg" style="background:#ffffff;border:1px solid #dbeafe;border-radius:8px;">
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1e3a8a"/>
    </marker>
  </defs>

  <!-- Bloc 1 : Campus -->
  <rect x="20" y="24" width="195" height="186" rx="10" fill="#f8fafc" stroke="#bfdbfe" stroke-width="1.5"/>
  <rect x="20" y="24" width="195" height="30" rx="8" fill="#eff6ff"/>
  <text x="117" y="43" text-anchor="middle" font-size="9.5" font-weight="bold" fill="#1e3a8a">INFRASTRUCTURE CAMPUS</text>
  <rect x="34" y="66" width="167" height="36" rx="6" fill="#ffffff" stroke="#dbeafe"/>
  <text x="117" y="88" text-anchor="middle" font-size="8.6" fill="#0f172a">Réseau &amp; Sécurité (SNMPv3)</text>
  <rect x="34" y="112" width="167" height="36" rx="6" fill="#ffffff" stroke="#dbeafe"/>
  <text x="117" y="134" text-anchor="middle" font-size="8.6" fill="#0f172a">Services Critiques (DNS, Web, Mail)</text>
  <rect x="34" y="158" width="167" height="36" rx="6" fill="#ffffff" stroke="#dbeafe"/>
  <text x="117" y="180" text-anchor="middle" font-size="8.6" fill="#0f172a">Serveurs, SOC &amp; IoT (Agent / TCP)</text>

  <!-- Bloc 2 : Cœur NOC -->
  <rect x="268" y="24" width="204" height="186" rx="10" fill="#ffffff" stroke="#1e3a8a" stroke-width="2"/>
  <rect x="268" y="24" width="204" height="30" rx="8" fill="#1e3a8a"/>
  <text x="370" y="43" text-anchor="middle" font-size="9.5" font-weight="bold" fill="#ffffff">PLATEFORME NOC (G12)</text>
  <rect x="284" y="66" width="172" height="40" rx="6" fill="#eff6ff" stroke="#1e3a8a"/>
  <text x="370" y="83" text-anchor="middle" font-size="9" font-weight="bold" fill="#1e3a8a">Zabbix Server 7.0 LTS</text>
  <text x="370" y="97" text-anchor="middle" font-size="7.6" fill="#334155">Collecte · Triggers · SLA 99,9 %</text>
  <rect x="284" y="116" width="172" height="36" rx="6" fill="#f8fafc" stroke="#cbd5e1"/>
  <text x="370" y="138" text-anchor="middle" font-size="8.5" fill="#0f172a">Base de données PostgreSQL 16</text>
  <rect x="284" y="162" width="172" height="36" rx="6" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="370" y="184" text-anchor="middle" font-size="8.5" fill="#1e3a8a">Interface Web Nginx &amp; API</text>

  <!-- Bloc 3 : Exploitation -->
  <rect x="525" y="24" width="195" height="186" rx="10" fill="#f8fafc" stroke="#bfdbfe" stroke-width="1.5"/>
  <rect x="525" y="24" width="195" height="30" rx="8" fill="#eff6ff"/>
  <text x="622" y="43" text-anchor="middle" font-size="9.5" font-weight="bold" fill="#1e3a8a">EXPLOITATION &amp; ALERTES</text>
  <rect x="539" y="68" width="167" height="54" rx="6" fill="#ffffff" stroke="#dbeafe"/>
  <text x="622" y="90" text-anchor="middle" font-size="8.8" font-weight="bold" fill="#1e3a8a">Tableau de Bord NOC</text>
  <text x="622" y="106" text-anchor="middle" font-size="7.6" fill="#475569">Vue globale, courbes &amp; SLA</text>
  <rect x="539" y="136" width="167" height="56" rx="6" fill="#ffffff" stroke="#1e3a8a" stroke-width="1.2"/>
  <text x="622" y="159" text-anchor="middle" font-size="8.8" font-weight="bold" fill="#1e3a8a">Bot Telegram Temps Réel</text>
  <text x="622" y="175" text-anchor="middle" font-size="7.6" fill="#475569">Alertes push &amp; suivi mobile</text>

  <!-- Liaisons fluides -->
  <line x1="215" y1="117" x2="265" y2="117" stroke="#1e3a8a" stroke-width="1.8" marker-end="url(#arr)"/>
  <line x1="472" y1="95" x2="522" y2="95" stroke="#1e3a8a" stroke-width="1.8" marker-end="url(#arr)"/>
  <line x1="472" y1="164" x2="522" y2="164" stroke="#1e3a8a" stroke-width="1.8" marker-end="url(#arr)"/>
</svg>
</div>

<!-- ==================== PAGE 5 : PÉRIMÈTRE DES SERVICES SUPERVISÉS ==================== -->
<h2 class="pb"><span class="num">4</span> Périmètre des Services Supervisés sur le Campus</h2>
<p>
  Notre serveur de supervision (<code>NMS-01</code>, adresse <code>10.10.68.11</code>) centralise la surveillance de
  l'ensemble des briques critiques du Smart Campus. Chaque équipement est associé à des sondes précises afin de
  vérifier non seulement que la machine est allumée, mais surtout que le <strong>service rendu aux utilisateurs</strong>
  répond correctement.
</p>

<div class="tbl-wrap">
<table>
  <thead>
    <tr><th style="width:18%;">Domaine</th><th style="width:22%;">Équipement &amp; IP</th><th style="width:60%;">Contrôles assurés par notre NOC Zabbix</th></tr>
  </thead>
  <tbody>
    <tr><td><strong>Réseau Cœur (G01)</strong></td><td><code>CORE-A</code> (<code>10.10.56.2</code>)</td><td>Supervision chiffrée SNMPv3 <code>authPriv</code>, disponibilité ICMP et suivi de continuité réseau.</td></tr>
    <tr><td><strong>Attribution IP (G03)</strong></td><td><code>DHCP-01</code> (<code>10.10.56.11</code>)</td><td>Vérification du service Kea DHCP en haute disponibilité (port de contrôle 8000).</td></tr>
    <tr><td><strong>Résolution DNS (G04)</strong></td><td><code>DNS-01</code> (<code>10.10.56.21</code>)</td><td>Contrôle continu du service DNS BIND9 (port 53) pour la zone <code>campus.test</code>.</td></tr>
    <tr><td><strong>Annuaire AD (G05)</strong></td><td><code>DC-01</code> (<code>10.10.56.31</code>)</td><td>Disponibilité de l'annuaire centralisé LDAP (port 389) pour l'authentification unique.</td></tr>
    <tr><td><strong>Portail &amp; Moodle (G09)</strong></td><td><code>LMS-01</code> (<code>10.10.56.51</code>)</td><td>Test HTTP 80 et scénario Web complet validant le code <code>200 OK</code> et le contenu Moodle.</td></tr>
    <tr><td><strong>Messagerie (G10)</strong></td><td><code>MAIL-01</code> (<code>10.10.56.61</code>)</td><td>Surveillance permanente du service d'envoi SMTP (port 25).</td></tr>
    <tr><td><strong>Supervision NOC (G12)</strong></td><td><code>NMS-01</code> (<code>10.10.68.11</code>)</td><td>Auto-supervision complète par Zabbix Agent 2 (CPU, RAM, disques, santé du serveur).</td></tr>
    <tr><td><strong>Sécurité SOC (G13)</strong></td><td><code>SIEM-01</code> (<code>10.10.68.21</code>)</td><td>Contrôle continu du manager Wazuh (port 1514) assurant la surveillance sécurité.</td></tr>
    <tr><td><strong>Smart Campus IoT (G14)</strong></td><td><code>MQTT-01</code> (<code>10.10.56.101</code>)</td><td>Vérification du broker Mosquitto MQTT (port 1883) collectant les capteurs intelligents.</td></tr>
  </tbody>
</table>
</div>

<!-- ==================== PAGES 6 à 12 : LES 7 CAPTURES (1 PAR PAGE, BIEN ESPACÉE) ==================== -->
<h2 class="pb"><span class="num">5</span> Preuves de Configuration &amp; Interprétation des Captures</h2>
<p>
  Les figures suivantes présentent les preuves réelles issues de notre plateforme <strong>Zabbix 7.0.32 LTS</strong>
  en fonctionnement, accompagnées de leur interprétation claire.
</p>

{shot_page(
    "01_dashboard_noc.png", 1,
    "Tableau de bord central du NOC (Smart Campus)",
    "Vue de synthèse regroupant sur un seul écran les alertes en temps réel, la disponibilité globale des hôtes, l'horloge du NOC, le suivi SLA 99,9 % et la répartition des incidents par groupe.",
    "Ce tableau de bord offre une lecture instantanée de la santé du campus. On y observe la trace d'un incident résolu en 27 secondes sur Moodle ainsi que des alertes système réelles remontées automatiquement par Zabbix Agent 2 concernant l'occupation disque de la machine hôte, prouvant la réactivité réelle de notre supervision."
)}

<div class="pb"></div>
{shot_page(
    "02_hosts_campus.png", 2,
    "Inventaire des 9 équipements supervisés dans Zabbix",
    "Liste structurée des équipements du Smart Campus configurés dans Zabbix avec leurs noms normalisés, leurs groupes d'appartenance et leurs étiquettes (tags) d'identification.",
    "Le classement clair par domaine fonctionnel (UPL-G01 à UPL-G14) et par tags (groupe, service) permet d'identifier immédiatement l'équipe concernée lors d'une panne, réduisant ainsi le temps d'intervention."
)}

<div class="pb"></div>
{shot_page(
    "03_latest_data.png", 3,
    "Données collectées en temps réel (Latest Data)",
    "Affichage en direct des dernières mesures reçues toutes les 15 secondes depuis les sondes réseau, applicatives et système.",
    "Les horodatages récents et les valeurs actives (1 = service disponible, métriques CPU, mémoire et stockage) confirment que la chaîne complète entre Zabbix Server, les équipements supervisés et la base PostgreSQL fonctionne sans interruption."
)}

<div class="pb"></div>
{shot_page(
    "04_sla_services.png", 4,
    "Arbre des Services Critiques et contrat SLA (99,9 %)",
    "Organisation hiérarchique reliant le service global du campus aux 6 services critiques (Réseau Cœur, DHCP, DNS, LDAP, Moodle et Messagerie) associés à un objectif de disponibilité de 99,9 %.",
    "L'ensemble des branches affiche le statut OK. En cas de coupure d'un service critique, la branche correspondante passe automatiquement en état dégradé et le taux SLA est recalculé en temps réel."
)}

<div class="pb"></div>
{shot_page(
    "05_telegram_mediatype.png", 5,
    "Configuration du canal d'alerte Webhook Telegram",
    "Paramétrage du Media Type « Telegram NOC UPL » dans Zabbix afin d'envoyer automatiquement les alertes critiques et les messages de rétablissement vers l'API HTTPS de Telegram.",
    "Ce mécanisme rend la supervision véritablement proactive : les administrateurs sont prévenus sur leur téléphone dès les premières secondes d'un incident, sans avoir besoin de rester devant l'écran du NOC."
)}

<div class="pb"></div>
{shot_page(
    "06_test_panne_alerte_rouge.png", 6,
    "Test de réception (1/2) — Détection d'une panne simulée sur Moodle",
    "Conformément au test de réception demandé par le cahier des charges, nous avons volontairement arrêté le service Moodle (10.10.56.51, port HTTP 80) pour valider la réaction de Zabbix.",
    "En moins de 20 secondes, Zabbix détecte l'interruption du service et déclenche automatiquement une alerte critique de niveau Disaster : « [G09] Portail Web & Moodle (LMS-01) DOWN ». Le test de détection automatique est entièrement validé."
)}

<div class="pb"></div>
{shot_page(
    "07_retablissement_ok.png", 7,
    "Test de réception (2/2) — Rétablissement automatique du service",
    "Après confirmation de l'alerte, le service Moodle a été redémarré afin de vérifier la détection automatique du retour à la normale.",
    "Dès le cycle de contrôle suivant, Zabbix constate que Moodle répond à nouveau en HTTP 200 et clôture automatiquement l'alerte (statut RESOLVED), tout en conservant la durée exacte de la coupure (27 secondes) dans l'historique."
)}

<!-- ==================== SECTION 6 : BOT TELEGRAM ==================== -->
<h2 class="pb"><span class="num">6</span> Alerting Mobile Temps Réel : Conception du Bot Telegram</h2>
<p>
  Pour renforcer la réactivité de l'équipe NOC, nous avons développé un <strong>Bot Telegram dédié</strong>
  (<code>Smart Campus UPL · NOC Zabbix G12</code>), connecté en temps réel à l'API de Zabbix 7.0 LTS.
  Il permet de recevoir les alertes critiques sur mobile et de consulter la santé du campus à tout moment.
</p>

<div class="grid-2">
  <div class="box-col">
    <strong style="color:#1e3a8a;">Conception &amp; Fonctionnement</strong>
    <ul>
      <li>Création officielle du bot via <code>@BotFather</code> avec profil, description et menu de commandes intégrés.</li>
      <li>Stockage sécurisé du jeton API dans un fichier d'environnement local (<code>.env</code>), totalement exclu de Git.</li>
      <li>Veille continue en arrière-plan interrogeant Zabbix pour pousser automatiquement chaque panne et chaque rétablissement.</li>
    </ul>
  </div>
  <div class="box-col">
    <strong style="color:#1e3a8a;">Ergonomie &amp; Fluidité</strong>
    <ul>
      <li>Interface sobre et structurée : menus à boutons cliquables qui actualisent le même message en place (temps moyen mesuré : <code>98 ms / écran</code>).</li>
      <li><strong>Auto-actualisation automatique</strong> des écrans ouverts toutes les 16 secondes sans action manuelle.</li>
      <li>Accompagnement visuel par <strong>3 stickers animés 60 fps (<code>.tgs</code>)</strong> sur mesure (accueil radar, alerte critique, rétablissement OK).</li>
    </ul>
  </div>
</div>

<!-- ==================== SECTION 7 & 8 : SÉCURITÉ, PRA & CONCLUSION ==================== -->
<h2 style="margin-top:22px;"><span class="num">7</span> Sécurité, Sauvegarde &amp; Continuité de Service (PRA)</h2>
<div class="grid-2">
  <div class="box-col">
    <strong style="color:#1e3a8a;">Mesures de Sécurité</strong>
    <ul>
      <li><strong>SNMPv3 <code>authPriv</code> (SHA-256 + AES-128) :</strong> chiffrement complet des échanges de supervision réseau.</li>
      <li><strong>Protection des secrets :</strong> aucun mot de passe, clé ou token Telegram n'est enregistré dans le dépôt Git.</li>
      <li><strong>Cloisonnement réseau :</strong> séparation des flux de supervision et contrôle strict des accès administrateurs.</li>
    </ul>
  </div>
  <div class="box-col">
    <strong style="color:#1e3a8a;">Sauvegarde &amp; Plan de Reprise (PRA)</strong>
    <ul>
      <li>Sauvegarde quotidienne automatisée de la base PostgreSQL Zabbix (<code>pg_dump</code>) selon la règle 3-2-1.</li>
      <li>Configuration entièrement reproductible via Docker Compose et script d'initialisation API.</li>
      <li>Objectifs de reprise : <strong>RPO = 24 heures</strong> et <strong>RTO inférieur à 15 minutes</strong>.</li>
    </ul>
  </div>
</div>

<h2 class="pb"><span class="num">8</span> Conclusion Générale</h2>
<p>
  Ce projet nous a permis de concevoir, déployer et valider un véritable <strong>Centre d'Opérations Réseau (NOC)</strong>
  complet et opérationnel pour le Smart Campus. En combinant la puissance de <strong>Zabbix 7.0 LTS</strong>,
  l'automatisation de la configuration par API, la sécurité de <strong>SNMPv3</strong>, le suivi de disponibilité
  <strong>SLA à 99,9 %</strong> et notre <strong>Bot Telegram temps réel auto-actualisé</strong>, l'ensemble des
  objectifs fixés par le cahier des charges du Groupe 12 a été atteint avec rigueur.
</p>
<p>
  Le test de réception mené en conditions réelles — arrêt volontaire de la plateforme Moodle suivi de la génération
  instantanée d'une alerte critique puis de sa résolution automatique — confirme la fiabilité et la réactivité
  de la solution déployée.
</p>
<p>
  Enfin, l'architecture modulaire mise en place offre des perspectives d'évolution naturelles en environnement
  professionnel, notamment la synchronisation bidirectionnelle avec un référentiel <strong>NetBox</strong>,
  l'enrichissement graphique via <strong>Grafana</strong> et l'extension multi-sites par <strong>Zabbix Proxy</strong>.
</p>

</body>
</html>
"""
    weasyprint.HTML(string=html).write_pdf(OUT_PDF)
    print(f"✅ Rapport Final UTT LOKO (2 couleurs, aéré, logos officiels) généré : {OUT_PDF} ({os.path.getsize(OUT_PDF)} octets)")


if __name__ == "__main__":
    build_pdf()
