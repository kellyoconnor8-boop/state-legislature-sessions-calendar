#!/usr/bin/env python3
"""
generate_calendar.py
Builds an .ics calendar with all 50 U.S. state legislative sessions
based on NCSL data (2025 edition). Updates regularly when NCSL changes data.
"""

import requests
import re
import pdfplumber
from datetime import datetime, timedelta
from dateutil import parser
from icalendar import Calendar, Event

# NCSL PDF source (update each year if they publish a new one)
PDF_URL = "https://documents.ncsl.org/wwwncsl/About-State-Legislatures/2025-session-calendar1.pdf"

OUT_FILE = "state_legislatures_sessions_2025.ics"

def parse_date(text):
    try:
        return parser.parse(text).date()
    except Exception:
        return None

def build_calendar():
    print("Downloading NCSL session calendar...")
    r = requests.get(PDF_URL)
    r.raise_for_status()
    with open("ncsl.pdf", "wb") as f:
        f.write(r.content)

    print("Extracting session data...")
    text = ""
    with pdfplumber.open("ncsl.pdf") as pdf:
        for p in pdf.pages:
            text += p.extract_text() + "\n"

    # Simple regex parse for rows: "State ... Jan. 8 ... May 5"
    state_pattern = re.compile(r"^(?P<state>[A-Z][A-Za-z\s]+)\s+(?P<start>(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.? \d{1,2})\s+(?P<end>(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.? \d{1,2})?", re.MULTILINE)
    matches = state_pattern.findall(text)

    cal = Calendar()
    cal.add("prodid", "-//State Legislatures Sessions 2025//mx//")
    cal.add("version", "2.0")

    for match in matches:
        state, start_text, end_text = match
        start_date = parse_date(start_text + " 2025")
        end_date = parse_date(end_text + " 2025") if end_text else None
        if not start_date:
            continue

        ev = Event()
        ev.add("summary", f"{state.strip()} Legislature in Session")
        ev.add("dtstart", start_date)
        ev.add("dtend", (end_date + timedelta(days=1)) if end_date else (start_date + timedelta(days=120)))
        ev.add("description", f"{state.strip()} regular session ({start_text} to {end_text or 'TBD'})")
        ev.add("uid", f"{state.lower().strip().replace(' ','')}-{start_date.isoformat()}@sessions")
        cal.add_component(ev)

    with open(OUT_FILE, "wb") as f:
        f.write(cal.to_ical())

    print(f"Wrote {OUT_FILE}")

if __name__ == "__main__":
    build_calendar()
