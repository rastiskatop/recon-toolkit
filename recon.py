#!/usr/bin/env python3
"""
Recon Toolkit
-------------
OSINT-інструмент для пошуку публічної інформації про нік / ім'я / email.

ВАЖЛИВО: Використовуй лише для розвідки по собі або з явного дозволу
власника даних. Інструмент не обходить жодних приватних налаштувань —
він лише перевіряє публічну доступність сторінок та формує посилання
для ручного пошуку.
"""

import argparse
import json
import sqlite3
import csv
from datetime import datetime
from pathlib import Path
from urllib.parse import quote_plus

import requests

BASE_DIR = Path(__file__).resolve().parent
SITES_FILE = BASE_DIR / "sites.json"
DB_FILE = BASE_DIR / "recon.db"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    )
}
TIMEOUT = 6


def load_sites() -> dict:
    with open(SITES_FILE, encoding="utf-8") as f:
        return json.load(f)


def check_username(username: str, sites: dict) -> list[dict]:
    """Перевіряє, чи існує публічний профіль з таким ніком на кожній платформі."""
    results = []
    for platform, template in sites.items():
        url = template.format(username)
        try:
            resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT, allow_redirects=True)
            found = resp.status_code == 200
        except requests.RequestException:
            found = False
        results.append({"platform": platform, "url": url, "found": found})
        print(f"  [{'+' if found else '-'}] {platform:<12} {url}")
    return results


def google_dorks(query: str) -> list[dict]:
    """Формує готові Google Dork посилання для ручного поглибленого пошуку."""
    dorks = [
        (f'"{query}"', "Точний збіг фрази"),
        (f'"{query}" site:linkedin.com', "Профілі LinkedIn"),
        (f'"{query}" filetype:pdf', "Документи PDF зі згадкою"),
        (f'"{query}" site:pastebin.com', "Витоки на Pastebin"),
        (f'intitle:"{query}"', "Сторінки із заголовком"),
    ]
    links = []
    for dork, label in dorks:
        url = f"https://www.google.com/search?q={quote_plus(dork)}"
        links.append({"label": label, "query": dork, "url": url})
        print(f"  [dork] {label:<28} {url}")
    return links


def init_db():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            target TEXT NOT NULL,
            scan_type TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scan_id INTEGER NOT NULL,
            label TEXT,
            url TEXT,
            found INTEGER,
            FOREIGN KEY (scan_id) REFERENCES scans (id)
        )
    """)
    conn.commit()
    return conn


def save_results(conn, target: str, scan_type: str, results: list[dict]):
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO scans (target, scan_type, created_at) VALUES (?, ?, ?)",
        (target, scan_type, datetime.now().isoformat(timespec="seconds")),
    )
    scan_id = cur.lastrowid
    for r in results:
        cur.execute(
            "INSERT INTO results (scan_id, label, url, found) VALUES (?, ?, ?, ?)",
            (
                scan_id,
                r.get("platform") or r.get("label"),
                r["url"],
                int(r.get("found", False)),
            ),
        )
    conn.commit()
    return scan_id


def export_json(results: list[dict], out_path: Path):
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


def export_csv(results: list[dict], out_path: Path):
    if not results:
        return
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)


def main():
    parser = argparse.ArgumentParser(description="Recon Toolkit — OSINT username & dork scanner")
    parser.add_argument("--username", help="Нік для перевірки на платформах")
    parser.add_argument("--dork", help="Ім'я / email / фраза для Google Dork запитів")
    parser.add_argument("--export", choices=["json", "csv"], help="Формат експорту звіту")
    args = parser.parse_args()

    if not args.username and not args.dork:
        parser.error("Вкажи --username і/або --dork")

    conn = init_db()
    all_results = []

    if args.username:
        print(f"\n[*] Перевірка ніку '{args.username}' на {len(load_sites())} платформах...")
        results = check_username(args.username, load_sites())
        save_results(conn, args.username, "username", results)
        all_results.extend(results)

    if args.dork:
        print(f"\n[*] Google Dork запити для '{args.dork}'...")
        results = google_dorks(args.dork)
        save_results(conn, args.dork, "dork", results)
        all_results.extend(results)

    if args.export:
        out_path = BASE_DIR / f"report.{args.export}"
        if args.export == "json":
            export_json(all_results, out_path)
        else:
            export_csv(all_results, out_path)
        print(f"\n[*] Звіт збережено: {out_path}")

    conn.close()
    print("\n[*] Готово. Результати також збережено в recon.db (SQLite).")


if __name__ == "__main__":
    main()
