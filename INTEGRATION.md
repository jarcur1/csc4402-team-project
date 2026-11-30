# Seed-bank integration checklist

Run this on one clean checkout before submission. Record the tested commit, Python and SQLite versions, fixed generator seed, reference date, query parameters, and the exact commands used. Compare query results before exercising CLI writes; use a disposable copy of the generated database for the CLI checks.

## 1. Verify a fresh database

- [ ] Run the tests and regenerate the dataset using the [root README](README.md#run-the-project). The generator must refuse to overwrite an existing database and report that SQLite integrity, foreign keys, and nonnegative stock passed.

## 2. Verify the five queries

Once [Owen’s queries and run instructions](https://github.com/jarcur1/csc4402-team-project/issues/6) land, run them on the included and regenerated databases before any CLI writes. Compare every result, including row order, to Owen’s documented results.

| Done | Query | Acceptance case |
| --- | --- | --- |
| ☐ | Low stock by variety | Include a variety with no lots and a positive target; held and retired lots do not count. A variety exactly at target is not low. |
| ☐ | Low germination by latest test | Two tests for the same lot share the latest date and straddle the threshold; the higher `test_id` wins. Untested lots are not reported as low. |
| ☐ | Most distributed by season | Sum quantities across multiple lots of one variety; omit out-of-season distributions and verify ranked order. |
| ☐ | Members who received a selected lot | Show each matching recipient, date, and quantity; exclude lines from other lots even if they are in the same distribution. |
| ☐ | Overdue grow-outs | Include open assignments due before the reference date. Exclude completed, cancelled, and open assignments due on or after that date. |

## 3. Exercise all four CLI workflows

Launch the CLI with the [root README](README.md#run-the-project) against the disposable database. Check the resulting rows and balances, not just the CLI messages.

| Done | Menu | Acceptance case |
| --- | --- | --- |
| ☐ | Lot intake and inventory | Receive a 10-seed lot and see 10 on hand. Mark it held: it still has 10 on hand but contributes zero available stock. Return it to available. |
| ☐ | Germination tests | Record a 3-seed sample drawn from stock and check the lot drops from 10 to 7. A test not drawn from stock leaves it at 7. A result with more germinated than tested is rejected without changes. |
| ☐ | Member distributions | With available lot balances of 7 and 2, post quantities of 4 and 3. The second line fails: balances stay 7 and 2, with no new header or item rows. Retry with 4 and 2: one header and two lines commit, and balances become 3 and 0. |
| ☐ | Grow-out coordination | Create an assignment: source stock stays at 3. Issue 2 seeds from a matching lot: stock falls to 1. Receive its replacement harvest as a new linked lot: the source stays at 1. |

- [ ] Try deleting a referenced grower or other protected record. Confirm the CLI reports why it was rejected and leaves the record intact.
- [ ] Save representative CLI output for the report, including the rejected distribution, and record any discrepancies with the tested commit and command.

## 4. Verify the submission package

- [ ] **Team:** Confirm all five contributions are integrated and the report credits actual work. Assemble one PDF (maximum eight pages, single-column, single-spaced, 11-point Arial) with the E-R figure, relational schema, query outcomes, and CLI illustrations.
- [ ] From the final merged checkout, run `git archive --format=zip --output=../seed-bank-submission.zip HEAD` to package only committed files. Unzip it into a clean folder and follow the included README before uploading the ZIP and separate report PDF to Gradescope.
