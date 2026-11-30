# Synthetic data generation

Luke's assignment part 3 supplies a reproducible synthetic dataset for the five queries and four application workflows. All people are explicitly labeled synthetic. Generation uses only Python's standard library and the shared operations in `app/db.py`.

## Generate and run

Follow the generation step in the [root README](../README.md#run-the-project) to reproduce the included `database/seedbank.db` at a new path.

The generator refuses every existing output path, including an empty file. Its parent directory must exist. If generation fails after reserving a new path, its transaction rolls back and its incomplete output is removed. An existing database is preserved. Use a disposable copy for CLI writes so the submission database and query results stay reproducible.

The reference date never comes from the system clock. Changing it shifts the event dates; only assignment due dates fall after it. A local `random.Random(seed)` controls synthetic identity labels and selected quantities. Fixed scenarios and insertion order preserve useful IDs across seeds.

## Dataset summary

| Table | Rows |
| --- | --- |
| crop | 4 |
| variety | 8 |
| grower | 8 |
| storage_location | 3 |
| member | 30 |
| seed_lot | 12 |
| germination_test | 8 |
| distribution | 17 |
| distribution_item | 43 |
| growout_assignment | 6 |
| stock_adjustment | 2 |

The generator inserts catalogs before their dependent records. It receives physical lots, records tests, posts multi-lot distributions, applies two signed corrections, and creates assignments through the shared API. Posted grow-out issues consume source stock even when cancelled. A completed assignment produces two distinct replacement lots. Stock comes from the existing views and triggers, with no separate editable balance.

## Query coverage

Suggested inputs for the default dataset are below. The germination threshold is a project demonstration value.

| Parameter | Value and interpretation |
| --- | --- |
| Reference date | `2026-11-29`; overdue uses strictly earlier due dates |
| Season start | `2026-06-02`, inclusive (reference minus 180 days) |
| Season end | `2026-08-31`, exclusive (reference minus 90 days) |
| Low-germination threshold | `0.80`; low means strictly below this fraction |
| Traceability lot | `lot_id = 1` |
| Latest-test ordering | `tested_on DESC, test_id DESC` |

These dataset features exercise the query boundaries:

| Scenario | Records to inspect |
| --- | --- |
| Low stock | Blue Lake, variety 1, has 1769 available against a 5000 target. |
| No lots | Cherokee Purple, variety 3, has no lots and a positive target. |
| Exactly at target | Roma, variety 4 / lot 4, has exactly 100 seeds against a 100 target. |
| Depleted lot | California Wonder, variety 5 / lot 5, has all 60 seeds distributed and zero remaining. |
| Unavailable inventory | Jalapeno, variety 6, has held lot 6 with 800 seeds and retired lot 7 with 700. Available stock is zero. |
| Same-day test ties | Lots 1 and 2 each have two tests on `2026-04-03`. The higher test ID gives 50% for lot 1 and 90% for lot 2. Earlier results fall on the opposite side of 80%. |
| Threshold and missing tests | Lot 8 has an 80% external-sample test, lot 9 has 75%, and lot 3 has no test. |
| Seasonal demand | Blue Lake distributions draw from lots 1 and 2. The selected season ranks variety IDs 1, 2, 5, 8 by quantity descending. Transactions exist before, at both boundaries, and after the season. |
| Recipient traceability | Lot 1 occurs in 15 distribution lines across seven distinct members, including repeat recipients and distributions containing other lots. |
| Overdue open assignments | IDs 1 and 2 are overdue and open. ID 3 is due on the reference date and ID 4 later. |
| Terminal assignments | ID 5 is completed and ID 6 cancelled, both with past due dates and posted issues. Neither is overdue. |
| Replacement harvest | Lots 11 and 12 link to assignment 5. Source lot 8 retains 925 seeds after three 25-seed issues. |

Changing the seed can change the Blue Lake and Provider balances and seasonal totals.

## Verification and report contribution

Before committing, the generator checks database integrity, foreign keys, and nonnegative stock. The tests also verify reproducibility, safe output handling, date shifts, and query scenarios.

For the report, the dataset uses deliberately constructed scenarios alongside seeded variation so meaningful cases recur in every run. The generator uses a fixed reference date, maintains valid foreign keys and event chronology, and lets the shared database operations enforce stock deductions and transaction integrity. All names and records are synthetic. The populated database, generator, and documented inputs allow a teammate to reproduce the same records and query outcomes.
