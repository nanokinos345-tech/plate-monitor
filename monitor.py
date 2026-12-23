import json
import os
from urllib.parse import urljoin
import requests
from playwright.sync_api import sync_playwright

TOKEN = os.environ["TG_TOKEN"]
CHAT_ID = os.environ["TG_CHAT_ID"]

SITES = [
    ("https://9999.lv/auto-numuri/", "/sludinajums/"),
    ("https://numurzime.lv/sludinajumi", "/sludinajums/"),
    ("https://numur1.lv/auto-numuri-un-numura-zimes", "/auto-numuri-un-numura-zimes/pardod/"),
]

DB_FILE = "seen_plates.json"

def send_tg(text):
    requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data={"chat_id": CHAT_ID, "text": text},
    )

def load_seen():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f:
            return set(json.load(f))
    return set()

def save_seen(seen):
    with open(DB_FILE, "w") as f:
        json.dump(sorted(list(seen)), f)

def check_sites():
    seen = load_seen()
    first_run = len(seen) == 0
    new_found = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        for url, pattern in SITES:
            try:
                page.goto(url, wait_until="networkidle", timeout=30000)
                for a in page.query_selector_all("a"):
                    href = a.get_attribute("href")
                    if href and pattern in href and not href.startswith("javascript:"):
                        full_url = urljoin(url, href)
                        if full_url not in seen:
                            seen.add(full_url)
                            if not first_run:
                                new_found.append(f"🚗 Новое объявление:\n{full_url}")
            except Exception as e:
                print(f"Ошибка на {url}: {e}")

        browser.close()

    save_seen(seen)
    for msg in new_found:
        send_tg(msg)

if __name__ == "__main__":
    check_sites()
