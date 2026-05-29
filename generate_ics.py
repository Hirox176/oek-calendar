import hashlib
import os
from datetime import datetime

import requests
from bs4 import BeautifulSoup
from dateutil import parser
from icalendar import Calendar, Event

BASE_URL = "https://www.oek.jp"
LIST_URL = "https://www.oek.jp/ev_list"
OUTPUT_FILE = "output/oek_schedule.ics"

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}


def fetch_event_links():
    response = requests.get(LIST_URL, headers=HEADERS, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "lxml")

    links = []

    for a in soup.select("a"):
        href = a.get("href")

        if not href:
            continue

        if "/ev_detail" in href:
            full_url = BASE_URL + href if href.startswith("/") else href

            if full_url not in links:
                links.append(full_url)

    return links



def extract_text(el):
    if el:
        return " ".join(el.get_text(" ", strip=True).split())
    return ""



def parse_event(url):
    response = requests.get(url, headers=HEADERS, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "lxml")

    title = ""
    date_text = ""
    venue = ""
    description = ""

    h1 = soup.find(["h1", "h2"])
    if h1:
        title = extract_text(h1)

    all_text = soup.get_text("\n", strip=True)

    lines = [line.strip() for line in all_text.splitlines() if line.strip()]

    for line in lines:
        if any(keyword in line for keyword in ["2026", "2027", "2025"]):
            if "開演" in line or ":" in line:
                date_text = line
                break

    for line in lines:
        if "石川県立音楽堂" in line or "ホール" in line:
            venue = line
            break

    description = url
    main()
