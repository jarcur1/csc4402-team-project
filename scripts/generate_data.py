"""Generate reproducible synthetic seed-bank records using the shared write API."""

import argparse
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path
import random
import sqlite3
import sys

# Support the documented direct-script command from any working directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import db

DEFAULT_SEED = 4402
DEFAULT_REFERENCE_DATE = date(2026, 11, 29)
TABLES = (
    "crop", "variety", "grower", "storage_location", "member", "seed_lot",
    "germination_test", "distribution", "distribution_item",
    "growout_assignment", "stock_adjustment",
)


def populate(conn, seed, reference_date):
    """Create fixed query scenarios with seeded variation in names and quantities."""
    rng = random.Random(seed)

    def day(offset):
        return (reference_date + timedelta(days=offset)).isoformat()

    crops = [db.add_crop(conn, name) for name in ("Bean", "Tomato", "Pepper", "Lettuce")]
    specs = (
        (0, "Blue Lake", 5000), (0, "Provider", 100),
        (1, "Cherokee Purple", 100), (1, "Roma", 100),
        (2, "California Wonder", 100), (2, "Jalapeno", 100),
        (3, "Black Seeded Simpson", 100), (3, "Buttercrunch", 100),
    )
    varieties = [db.add_variety(conn, crop_id=crops[crop], name=name, stock_target_seeds=target)
                 for crop, name, target in specs]
    grower_labels = rng.sample(range(1000, 9999), 8)
    growers = [db.add_grower(conn, f"Synthetic Grower {label}") for label in grower_labels]
    members = [db.add_member(conn, f"Synthetic Member {label}")
               for label in rng.sample(range(1000, 9999), 30)]
    locations = [db.add_location(conn, name) for name in ("Cool Room A", "Cool Room B", "Intake Shelf")]

    def intake(variety, quantity, *, grower=0, status="available", origin=None,
               harvested=-300, received=-290):
        return db.receive_lot(
            conn, variety_id=varieties[variety], grower_id=growers[grower],
            location_id=locations[variety % len(locations)], harvested_on=day(harvested),
            received_on=day(received), seeds_received=quantity,
            lot_status=status, origin_assignment_id=origin,
        )

    # IDs 1 and 2 share a variety. ID 3 is deliberately untested.
    first = intake(0, rng.randint(1200, 1400))
    second = intake(0, rng.randint(900, 1100), grower=1)
    provider = intake(1, 1200, grower=2)
    intake(3, 100)  # Exactly at target, with no consuming events.
    depleted = intake(4, 60)
    intake(5, 800, status="held")
    intake(5, 700, status="retired")
    source = intake(6, 1000, grower=3)
    butter = intake(7, 1000, grower=4)
    intake(7, 400, grower=5)
    # Cherokee Purple intentionally has no physical lots.

    for lot, counts in ((first, (18, 19, 10)), (second, (10, 9, 18))):
        for offset, germinated in zip((-250, -240, -240), counts):
            db.record_test(conn, lot_id=lot, tested_on=day(offset), seeds_tested=20,
                           seeds_germinated=germinated, sample_from_stock=True)
    db.record_test(conn, lot_id=source, tested_on=day(-240), seeds_tested=20,
                   seeds_germinated=16, sample_from_stock=False)
    db.record_test(conn, lot_id=butter, tested_on=day(-240), seeds_tested=20,
                   seeds_germinated=15, sample_from_stock=True)

    # Selected season is [reference - 180 days, reference - 90 days).
    db.post_distribution(conn, member_id=members[0], distributed_on=day(-190),
                         items=[(first, 40)])
    db.post_distribution(conn, member_id=members[0], distributed_on=day(-180),
                         items=[(first, 30), (provider, 10)])
    for index in range(12):
        db.post_distribution(
            conn, member_id=members[index % 6], distributed_on=day(-175 + index * 5),
            items=[(first, rng.randint(10, 20)), (second, rng.randint(5, 10)),
                   (provider, rng.randint(3, 6))],
        )
    db.post_distribution(conn, member_id=members[6], distributed_on=day(-100),
                         items=[(depleted, 60), (butter, 25)])
    db.post_distribution(conn, member_id=members[7], distributed_on=day(-90),
                         items=[(provider, 50)])
    db.post_distribution(conn, member_id=members[8], distributed_on=day(-80),
                         items=[(first, 35)])
    db.adjust_stock(conn, lot_id=second, adjusted_on=day(-70), delta_seeds=-5,
                    reason="Synthetic damaged-seed count correction")
    db.adjust_stock(conn, lot_id=second, adjusted_on=day(-69), delta_seeds=3,
                    reason="Synthetic recount correction")

    # Two overdue open assignments, one due today, one future, two terminal cases.
    for due, status in ((-10, "assigned"), (-5, "in_progress"), (0, "assigned"),
                        (30, "assigned"), (-20, "completed"), (-15, "cancelled")):
        assignment = db.create_growout(
            conn, variety_id=varieties[6], grower_id=growers[3],
            assigned_on=day(-220), due_on=day(due),
        )
        if status != "assigned":
            db.issue_growout(conn, assignment, source_lot_id=source,
                             issued_on=day(-210), seeds_issued=25)
        if status == "completed":
            intake(6, 250, grower=3, origin=assignment, harvested=-60, received=-55)
            intake(6, 150, grower=3, origin=assignment, harvested=-50, received=-45)
        if status in ("completed", "cancelled"):
            db.set_growout_status(conn, assignment, status)


def validate(conn):
    """Reject a generated database with broken references or inventory balances."""
    if [row[0] for row in conn.execute("PRAGMA integrity_check")] != ["ok"]:
        raise ValueError("SQLite integrity check failed")
    if conn.execute("PRAGMA foreign_key_check").fetchall():
        raise ValueError("Foreign-key check failed")
    if conn.execute("SELECT 1 FROM lot_stock WHERE on_hand_seeds < 0").fetchone():
        raise ValueError("Negative lot stock found")


def generate(path, seed=DEFAULT_SEED, reference_date=DEFAULT_REFERENCE_DATE):
    """Reserve a new path and remove our incomplete file if generation fails."""
    path = Path(path)
    with path.open("xb"):
        pass
    try:
        with closing(db.connect(path)) as conn:
            db.initialize(conn)
            with conn:
                conn.execute("BEGIN IMMEDIATE")
                populate(conn, seed, reference_date)
                validate(conn)
            return {table: conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                    for table in TABLES}
    except BaseException:
        path.unlink()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=Path("database/seedbank.db"))
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--reference-date", type=date.fromisoformat, default=DEFAULT_REFERENCE_DATE)
    args = parser.parse_args()
    try:
        counts = generate(args.database, args.seed, args.reference_date)
    except (OSError, sqlite3.Error, ValueError, OverflowError) as error:
        parser.exit(1, f"Could not generate database. {error}\n")
    print(f"Generated {args.database} with seed {args.seed} and reference date {args.reference_date}")
    print("Integrity and foreign-key checks passed; no negative balances.")
    for table, count in counts.items():
        print(f"{table}: {count}")


if __name__ == "__main__":
    main()
