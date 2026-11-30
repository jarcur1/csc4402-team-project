# Application interfaces

| Workflow | Tasks |
| --- | --- |
| Lot intake and inventory | Receive lots, check on-hand balances, change lot location or state, and record stock corrections. Maintain crops, varieties, growers, and storage locations. |
| Germination tests | View a lot's tests, record results with or without a stock sample, correct the germinated count, and delete tests that did not draw from stock. |
| Member distribution | Maintain member records and post or view distributions containing one or more lots. Posted distributions preserve their history. |
| Grow-out coordination | Plan and reschedule assignments, issue stock, receive a replacement harvest as a new lot, complete or cancel an assignment, and delete eligible unissued assignments. |

Blank input cancels the current action. Deletion requires confirmation. The CLI checks input format and displays database messages for constraints such as insufficient stock or protected records. Writes go through the shared operations in `app/db.py`.

## Launch

Follow the [root README](../README.md#run-the-project) to generate a disposable database and launch the CLI. For an empty scratch database, see the [SQLite contract](../database/README.md#initialize-and-check); add a crop, variety, grower, and storage location before intake, and add a member before posting a distribution.

## Interface illustrations

```text
Community Seed Bank
1. Lot intake and inventory
2. Germination tests
3. Member distribution
4. Grow-out coordination
0. Exit
Choice:
```

In the scratch SQLite check, a two-lot distribution succeeded. A second attempt asked for 22 seeds from lot 2, which had 21 on hand. The CLI displayed the following response, and the database retained the same balances and distribution records.

```text
Post a distribution
Member ID (blank to cancel): 1
Distribution date (YYYY-MM-DD) (blank to cancel): 2026-11-12
Lot ID (blank to cancel): 1
Seeds issued (blank to cancel): 1
Add another lot? (y/n) (blank to cancel): y
Lot ID (blank to cancel): 2
Seeds issued (blank to cancel): 22
Add another lot? (y/n) (blank to cancel): n
Could not save. insufficient lot stock for distribution
```
