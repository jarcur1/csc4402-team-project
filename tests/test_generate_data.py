"""Check reproducibility, safe output handling, and query acceptance scenarios."""

from contextlib import closing
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys
from unittest.mock import patch
import unittest

from app import db
from scripts import generate_data


class GeneratedDataTests(unittest.TestCase):
    def setUp(self):
        self.directory = self.enterContext(TemporaryDirectory())
        self.path = Path(self.directory) / "seedbank.db"
        generate_data.generate(self.path)
        self.conn = self.enterContext(closing(db.connect(self.path)))

    def snapshot(self, path):
        with closing(db.connect(path)) as conn:
            return {table: [tuple(row) for row in conn.execute(f"SELECT * FROM {table} ORDER BY rowid")]
                    for table in generate_data.TABLES}

    def test_reproducible_records_and_seeded_variation(self):
        repeated = Path(self.directory) / "repeated.db"
        different = Path(self.directory) / "different.db"
        generate_data.generate(repeated)
        generate_data.generate(different, seed=42)
        self.assertEqual(self.snapshot(self.path), self.snapshot(repeated))
        self.assertNotEqual(self.snapshot(self.path), self.snapshot(different))
        generate_data.validate(self.conn)

    def test_query_runner_matches_documented_results(self):
        root = Path(__file__).resolve().parents[1]
        queries = root / "queries"
        expected = (queries / "expected_results.md").read_text(encoding="utf-8").split("```text\n", 1)[1].split("```", 1)[0]
        for args in ([], ["--database", str(self.path)]):
            with self.subTest(database=args or "included database"):
                result = subprocess.run(
                    [sys.executable, str(queries / "run_queries.py"), *args],
                    cwd=self.directory, check=True, capture_output=True, text=True,
                )
                self.assertEqual(result.stdout, expected)

    def test_existing_file_is_preserved_and_failed_generation_is_removed(self):
        before = self.path.read_bytes()
        with self.assertRaises(FileExistsError):
            generate_data.generate(self.path)
        self.assertEqual(self.path.read_bytes(), before)
        failed = Path(self.directory) / "failed.db"
        with patch.object(generate_data, "populate", side_effect=ValueError("interrupted")):
            with self.assertRaisesRegex(ValueError, "interrupted"):
                generate_data.generate(failed)
        self.assertFalse(failed.exists())
        generate_data.generate(failed)

    def test_low_stock_includes_absent_depleted_and_unavailable_lots(self):
        stocks = {row[0]: tuple(row[1:]) for row in self.conn.execute(
            "SELECT variety_id, stock_target_seeds, available_seeds FROM variety_stock")}
        self.assertLess(stocks[1][1], stocks[1][0])
        for variety in (3, 5, 6):
            self.assertEqual(stocks[variety], (100, 0))
        self.assertEqual(stocks[4], (100, 100))
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM seed_lot WHERE variety_id = 3").fetchone()[0], 0)
        self.assertEqual(self.conn.execute("SELECT SUM(on_hand_seeds) FROM lot_stock WHERE variety_id = 6").fetchone()[0], 1500)

    def test_latest_tests_straddle_threshold_and_include_untested_lots(self):
        for lot, expected_rate in ((1, 0.5), (2, 0.9), (8, 0.8), (9, 0.75)):
            row = self.conn.execute(
                "SELECT seeds_germinated * 1.0 / seeds_tested FROM germination_test "
                "WHERE lot_id = ? ORDER BY tested_on DESC, test_id DESC LIMIT 1", (lot,)).fetchone()
            self.assertEqual(row[0], expected_rate)
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM germination_test WHERE lot_id = 3").fetchone()[0], 0)
        for lot in (1, 2):
            self.assertEqual(self.conn.execute(
                "SELECT COUNT(*) FROM germination_test WHERE lot_id = ? AND tested_on = '2026-04-03'",
                (lot,)).fetchone()[0], 2)

    def test_season_boundaries_multi_lot_demand_and_recipient_traceability(self):
        rows = self.conn.execute("""
            SELECT l.variety_id, SUM(i.seeds_issued) AS total
            FROM distribution d JOIN distribution_item i USING (distribution_id)
            JOIN seed_lot l USING (lot_id)
            WHERE d.distributed_on >= '2026-06-02' AND d.distributed_on < '2026-08-31'
            GROUP BY l.variety_id ORDER BY total DESC, l.variety_id
        """).fetchall()
        self.assertEqual([row[0] for row in rows], [1, 2, 5, 8])
        self.assertEqual(self.conn.execute(
            "SELECT COUNT(DISTINCT lot_id) FROM distribution_item WHERE lot_id IN (1, 2)").fetchone()[0], 2)
        recipients = self.conn.execute("""
            SELECT COUNT(*), COUNT(DISTINCT d.member_id)
            FROM distribution d JOIN distribution_item i USING (distribution_id) WHERE i.lot_id = 1
        """).fetchone()
        self.assertEqual(tuple(recipients), (15, 7))

    def test_growout_boundaries_lineage_and_cancelled_consumption(self):
        overdue = self.conn.execute("""
            SELECT assignment_id FROM growout_assignment
            WHERE due_on < '2026-11-29' AND status IN ('assigned', 'in_progress')
            ORDER BY assignment_id
        """).fetchall()
        self.assertEqual([row[0] for row in overdue], [1, 2])
        self.assertEqual(self.conn.execute("SELECT on_hand_seeds FROM lot_stock WHERE lot_id = 8").fetchone()[0], 925)
        self.assertEqual(self.conn.execute(
            "SELECT COUNT(*) FROM seed_lot WHERE origin_assignment_id = 5").fetchone()[0], 2)

    def test_reference_date_moves_events_and_preserves_counts(self):
        shifted = Path(self.directory) / "shifted.db"
        generate_data.generate(shifted, reference_date=date(2027, 11, 29))
        with closing(db.connect(shifted)) as conn:
            self.assertEqual(conn.execute("SELECT MIN(due_on) FROM growout_assignment").fetchone()[0], "2027-11-09")
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM seed_lot").fetchone()[0], 12)
            generate_data.validate(conn)


if __name__ == "__main__":
    unittest.main()
