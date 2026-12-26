#!/usr/bin/env python3
"""
SMART CAMPUS UPL — GROUPE 12 (NOC)
Script automatisé de captures d'écran Zabbix 7.0 + Test de panne en direct (Test de réception)
Utilise Playwright + Chromium headless sur http://localhost:8088
"""

import os
import subprocess
import time
from playwright.sync_api import sync_playwright

BASE_URL = "http://localhost:8088"
OUT_DIR = "/home/marcandre8/.gemini/antigravity/scratch/smart-campus-g12-noc/docs/screenshots"
os.makedirs(OUT_DIR, exist_ok=True)


def wait_and_shot(page, url: str, filename: str, wait_ms: int = 3500):
    page.goto(url, wait_until="load", timeout=30000)
    page.wait_for_timeout(wait_ms)
    path = os.path.join(OUT_DIR, filename)
    page.screenshot(path=path, full_page=False)
    print(f"✓ Capture enregistrée : {filename} ({os.path.getsize(path)} octets)")


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path="/usr/bin/chromium",
            headless=True,
            args=["--no-sandbox", "--disable-gpu"],
        )
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()

        # 1. Page de connexion + Login
        page.goto(f"{BASE_URL}/index.php", wait_until="load", timeout=30000)
        page.fill('input[name="name"]', "Admin")
        page.fill('input[name="password"]', "zabbix")
        page.click('button[type="submit"]')
        page.wait_for_load_state("load", timeout=30000)
        page.wait_for_timeout(3000)
        print("✓ Connecté à l'interface Web Zabbix 7.0")

        # 2. Dashboard NOC (Smart Campus UPL)
        page.goto(f"{BASE_URL}/zabbix.php?action=dashboard.list", wait_until="load")
        page.wait_for_timeout(2000)
        link = page.locator("a", has_text="Smart Campus UPL - Tour de Controle NOC G12")
        if link.count() > 0:
            link.first.click()
            page.wait_for_load_state("load")
            page.wait_for_timeout(4000)
            path = os.path.join(OUT_DIR, "01_dashboard_noc.png")
            page.screenshot(path=path)
            print(f"✓ Capture enregistrée : 01_dashboard_noc.png ({os.path.getsize(path)} octets)")
        else:
            wait_and_shot(page, f"{BASE_URL}/zabbix.php?action=dashboard.view", "01_dashboard_noc.png")

        # 3. Hôtes supervisés (Monitoring -> Hosts)
        wait_and_shot(page, f"{BASE_URL}/zabbix.php?action=host.view", "02_hosts_campus.png")

        # 4. Dernières données collectées (Monitoring -> Latest data)
        wait_and_shot(page, f"{BASE_URL}/zabbix.php?action=latest.view&filter_set=1", "03_latest_data.png")

        # 5. Services & SLA 99.9%
        wait_and_shot(page, f"{BASE_URL}/zabbix.php?action=service.list", "04_sla_services.png")

        # 6. Media Types (Telegram NOC UPL)
        wait_and_shot(page, f"{BASE_URL}/zabbix.php?action=mediatype.list", "05_telegram_mediatype.png")

        # 7. TEST DE RÉCEPTION : Coupure volontaire de LMS-01 (Moodle G09) -> Alerte rouge en direct !
        print("▶ TEST DE PANNE : arrêt volontaire de lab-g09-lms-01 (Moodle G09)...")
        subprocess.run(["docker", "stop", "lab-g09-lms-01"], check=True)
        time.sleep(22)  # Attendre un cycle de poll (15s) + déclenchement trigger
        wait_and_shot(page, f"{BASE_URL}/zabbix.php?action=problem.view", "06_test_panne_alerte_rouge.png", 3000)

        # 8. Rétablissement du service -> Retour au vert !
        print("▶ RÉTABLISSEMENT : redémarrage de lab-g09-lms-01...")
        subprocess.run(["docker", "start", "lab-g09-lms-01"], check=True)
        time.sleep(20)
        wait_and_shot(page, f"{BASE_URL}/zabbix.php?action=problem.view", "07_retablissement_ok.png", 3000)

        browser.close()
    print("\n🎉 TOUTES LES 7 CAPTURES ZABBIX + TEST DE PANNE TERMINÉS !")


if __name__ == "__main__":
    main()
