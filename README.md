# Smart Campus UPL — Groupe 12 : Supervision NOC (Zabbix 7.0 LTS), GNS3 & Bot Telegram Temps Réel

> **Projet Intégrateur — Licence 3 Réseaux & Télécommunications (UTT LOKO / Smart Campus UPL)**  
> **Auteurs :** `DJAKO GADJRO MARC ANDRE` & `TARNAGDA MARIAM`  
> **Domaine :** Supervision, Inventaire, SLA 99,9 % et Gestion des Performances (NOC)

---

## Présentation du Projet

Ce dépôt contient l'infrastructure complète du **Centre Opérationnel Réseau (NOC — Groupe 12)** conçu pour superviser en temps réel l'ensemble du **Smart Campus UPL**.

### Fonctionnalités principales
- **Zabbix 7.0 LTS** déployé sur Docker (PostgreSQL 16, Zabbix Server, Interface Web Nginx, Zabbix Agent 2) dans le **VLAN 150 (`10.10.68.0/24`)**.
- **Provisionnement automatisé via l'API JSON-RPC Zabbix** ([`scripts/setup_zabbix_noc.py`](scripts/setup_zabbix_noc.py)) :
  - 9 groupes d'hôtes normalisés (`UPL-G01-Reseau-Routage` à `UPL-G14-IoT-Edge`)
  - Arbre de services critiques et contrat **SLA Smart Campus UPL (99,9 %)**
  - Tableau de bord NOC 72 colonnes (*Tour de Contrôle NOC G12*)
  - Media Type Webhook Telegram
- **Intégration réelle avec le laboratoire réseau GNS3 v3** ([`gns3-lab/`](gns3-lab/) & [`scripts/link_gns3_to_zabbix.py`](scripts/link_gns3_to_zabbix.py)) :
  - Topologie complète multi-VLAN (`CORE-A` / `CORE-B` FRR OSPF + VRRP, `SW-VLAN10..150`, `DHCP-01/02` Kea HA)
  - Pont natif `NOC-Zabbix-G12` relié au switch `SW-VLAN150`
  - Supervision **ICMP (5 s)** + **Zabbix Trapper temps réel (2 s)** sur tous les équipements et tous les câbles
- **Bot Telegram NOC Temps Réel** ([`bot/telegram_noc_bot.py`](bot/telegram_noc_bot.py)) :
  - Interface *Minimaliste Éditorial* avec stickers animés Lottie `.tgs` (60 fps) générés dans [`bot/stickers/`](bot/stickers/)
  - Diagnostic intelligent de la **cause réelle** en 2 secondes : distinction exacte entre *Équipement arrêté/suspendu*, *Câble coupé/supprimé*, *Câble suspendu*, *Panne en cascade (Switch NOC)* et *Interface DOWN / erreur IP*
  - Tableaux de bord interactifs auto-actualisés toutes les 15 secondes
- **Documentation officielle** ([`docs/`](docs/)) : rapports PDF professionnels et captures de preuves Zabbix.

---

## Architecture & Plan d'Adressage (VLAN 150 — `10.10.68.0/24`)

```mermaid
flowchart LR
    subgraph GNS3["Laboratoire GNS3 — Smart Campus UPL"]
        CA["CORE-A-Master\n10.10.68.2"] <--> SW150["SW-VLAN150\n10.10.68.4"]
        CB["CORE-B-Backup\n10.10.68.3"] <--> SW150
        SW150 <--> CLOUD["Cloud Bridge\nNOC-Zabbix-G12"]
    end

    subgraph NOC["Stack Docker NOC — VLAN 150 (10.10.68.0/24)"]
        DB["g12-zabbix-db\nPostgreSQL 16\n10.10.68.10"]
        SRV["g12-nms-01\nZabbix Server 7.0\n10.10.68.11"]
        WEB["g12-zabbix-web\nInterface Web\n10.10.68.13 (:8088)"]
        AGT["g12-nms-agent\nZabbix Agent 2\n10.10.68.14"]
        BOT["Bot Telegram NOC\nWatcher GNS3 2s + Zabbix"]
    end

    CLOUD <--> SRV
    SRV <--> DB
    WEB <--> SRV
    AGT --> SRV
    BOT <--> SRV
    BOT <--> GNS3
    BOT --> TG["Téléphone Admin\nAlertes Telegram Temps Réel"]
```

| Composant | Conteneur / Hôte | Rôle | Adresse IP |
| :--- | :--- | :--- | :--- |
| Base de données | `g12-zabbix-db` | PostgreSQL 16 | `10.10.68.10` |
| Serveur NOC | `g12-nms-01` | Zabbix Server 7.0 LTS (`:10051`) | `10.10.68.11` |
| Interface Web | `g12-zabbix-web` | Console Web Nginx (`http://localhost:8088`) | `10.10.68.13` |
| Agent Supervision | `g12-nms-agent` (`NMS-01-G12`) | Zabbix Agent 2 | `10.10.68.14` |
| Routeur Principal | `GNS3-CORE-A` | Routeur FRR OSPF/VRRP Master | `10.10.68.2` |
| Routeur Secours | `GNS3-CORE-B` | Routeur FRR OSPF/VRRP Backup | `10.10.68.3` |
| Switch NOC | `GNS3-SW-NOC` | Switch L2 VLAN 150 | `10.10.68.4` |

---

## Structure du Dépôt

```text
smart-campus-g12-noc/
├── docker-compose.yml               # Stack Zabbix 7.0 LTS (VLAN 150)
├── docker-compose.lab.yml           # Environnement simulé multi-groupes (optionnel)
├── .env.example                     # Modèle de configuration (sans secrets)
├── bot/
│   ├── telegram_noc_bot.py          # Bot Telegram NOC + watcher temps réel GNS3 (2s)
│   ├── generate_tgs_stickers.py     # Générateur de stickers Lottie .tgs 60fps
│   └── stickers/                    # Stickers animés (noc_radar, noc_alert, noc_ok)
├── gns3-lab/
│   ├── build_gns3_smart_campus.py   # Construction automatisée de la topologie GNS3
│   ├── start_and_configure_gns3.py  # Configuration OSPF, VRRP, Switch & Kea DHCP HA
│   ├── Dockerfile.frr               # Image Alpine FRR + Keepalived
│   ├── Dockerfile.kea               # Image Alpine Kea DHCPv4 HA
│   └── Dockerfile.switch            # Image Alpine Switch L2
├── scripts/
│   ├── setup_zabbix_noc.py          # Provisionnement complet Zabbix via API JSON-RPC
│   ├── link_gns3_to_zabbix.py       # Pont réseau GNS3 <-> Zabbix NOC
│   ├── install-noc-agent.sh         # Script d'installation Agent Zabbix pour les autres groupes
│   ├── capture_zabbix_proofs.py     # Captures automatisées de preuves Web Zabbix
│   └── generate_rapport_*.py        # Génération des rapports PDF officiels
└── docs/
    ├── Rapport_Final_Projet_G12_NOC_Zabbix_UPL.pdf
    ├── Guide_Interface_Zabbix_et_Plan_IP_SmartCampus_UPL.pdf
    └── screenshots/                 # Captures d'écran de configuration et tests
```

---

## Démarrage Rapide

### 1. Configurer les variables d'environnement
```bash
cp .env.example .env
# Éditez .env avec vos propres mots de passe et votre TELEGRAM_BOT_TOKEN
```

### 2. Lancer la stack Zabbix 7.0 LTS
```bash
docker compose up -d
```
- Console Web : **`http://localhost:8088`**
- Identifiants par défaut : `Admin` / `zabbix` *(à modifier en production)*

### 3. Provisionner les groupes, tableaux de bord et SLA Zabbix
```bash
python3 scripts/setup_zabbix_noc.py
```

### 4. Lancer le Bot Telegram Temps Réel (Zabbix + GNS3)
```bash
python3 -u bot/telegram_noc_bot.py
```

---

## Sécurité

- Aucun secret, mot de passe réel ou token Telegram n'est versionné dans ce dépôt.
- Les fichiers sensibles (`.env`, `bot/subscribers.json`, clés privées, logs locaux) sont strictement exclus via [`.gitignore`](.gitignore).
