# SPDX-License-Identifier: MIT
"""Show that two officers cannot both decide the same request (Week 5-6: race conditions).

Two threads try to decide the same pending Bursary request at the same moment:
one approves, one rejects. Exactly one must succeed; the other must be refused
with a clear message, and only one decision is recorded.

Run from the project root, on demo data:
    python manage.py migrate && python manage.py seed_demo
    python scripts/race_check.py
"""

import os
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django  # noqa: E402

django.setup()

from django.db import connections  # noqa: E402

from accounts.models import User  # noqa: E402
from clearance import services  # noqa: E402
from clearance.models import ClearanceItem  # noqa: E402


def main() -> None:
    item = ClearanceItem.objects.filter(status="pending", unit__code="bursary").first()
    if item is None:
        sys.exit("No pending Bursary request. Reset the demo data: delete db.sqlite3, migrate, seed_demo.")
    officer = User.objects.get(username="bursary")
    start_line = threading.Barrier(2)
    outcomes = []

    def officer_clicks(approve: bool) -> None:
        try:
            start_line.wait()  # both threads press the button at the same moment
            services.decide(item.pk, officer, approve=approve, remark="" if approve else "Unpaid fees")
            outcomes.append(f"{'Approve' if approve else 'Reject'}: accepted")
        except Exception as exc:  # show whatever happened, including database errors
            outcomes.append(f"{'Approve' if approve else 'Reject'}: refused ({type(exc).__name__}: {exc})")
        finally:
            connections.close_all()

    threads = [threading.Thread(target=officer_clicks, args=(choice,)) for choice in (True, False)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    item.refresh_from_db()
    decisions = item.events.exclude(action="submitted").count()
    print(f"Request {item.pk} ({item.clearance.student.matric_no}, {item.unit.name})")
    for line in outcomes:
        print("  " + line)
    print(f"Final status: {item.status}; decisions recorded: {decisions}")
    print("PASS" if decisions == 1 else "FAIL: more than one decision was recorded")


if __name__ == "__main__":
    main()
