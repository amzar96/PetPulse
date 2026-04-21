from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.domains.users import models as _users  # noqa: F401
from src.domains.pets import models as _pets  # noqa: F401
from src.domains.services import models as _services  # noqa: F401
from src.domains.tasks import models as _tasks  # noqa: F401
from src.domains.bookings import models as _bookings  # noqa: F401
from src.domains.bookings.service import BookingService
from src.utils.db import SessionLocal


def main() -> None:
    db = SessionLocal()
    try:
        updated = BookingService(db).backfill_booking_totals()
        print(f"Updated {updated} booking total(s).")
    finally:
        db.close()


if __name__ == "__main__":
    main()
