"""Synthetic calendar tests. No real feed address, account or calendar data."""
import base64
import hashlib
import json
import os
import subprocess
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from document_reader import read_document

TORONTO = ZoneInfo("America/Toronto")


def fixture():
    today = datetime.now(TORONTO).date()
    start = datetime.combine(today, datetime.min.time(), timezone.utc) + timedelta(hours=13, minutes=30)
    fmt = "%Y%m%dT%H%M%SZ"
    raw = ("\r\n".join([
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Fixture//Calendar//EN",
        "BEGIN:VEVENT", "UID:fixture", f"DTSTART:{start:{fmt}}",
        f"DTEND:{start + timedelta(hours=1):{fmt}}",
        "RRULE:FREQ=WEEKLY;COUNT=3", f"EXDATE:{start + timedelta(days=7):{fmt}}",
        "SUMMARY:Fixture Class", "END:VEVENT", "END:VCALENDAR",
    ]) + "\r\n").encode()
    payload = {
        "format": "ics",
        "size": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "base64": base64.b64encode(raw).decode(),
    }
    return payload, start.astimezone(TORONTO).isoformat()


class CalendarTests(unittest.TestCase):
    def check_fixture(self, result, start):
        self.assertEqual(result["format"], "ics")
        self.assertEqual(len(result["events"]), 1)
        self.assertEqual(result["events"][0]["start"], start)
        self.assertEqual(result["events"][0]["title"], "Fixture Class")

    def test_worker_expands_recurrence_and_honors_exceptions(self):
        # Only preconstructed synthetic data is passed directly to the worker.
        # Real documents must use the in-app guarded reader.
        payload, start = fixture()
        if sys.platform == "darwin":
            self.skipTest("macOS worker requires the real supervisor; use the isolated check")
        run = subprocess.run(
            [sys.executable, "-I", "-B", str(ROOT / "document_worker.py")],
            input=json.dumps(payload), text=True, capture_output=True, check=True, timeout=10,
        )
        self.check_fixture(json.loads(run.stdout), start)

    @unittest.skipUnless(os.environ.get("VERIFY_DOCUMENT_ISOLATION") == "1",
                         "opt in on a host with its document runtime configured")
    def test_calendar_through_protected_reader(self):
        payload, start = fixture()
        self.check_fixture(read_document(payload), start)


if __name__ == "__main__":
    unittest.main()
