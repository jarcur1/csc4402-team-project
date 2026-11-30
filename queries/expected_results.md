# Expected query results

These are the ordered results from `database/seedbank.db` (seed `4402`). To get the same results after regeneration, use the [root README commands](../README.md#run-the-project). The defaults are in [the SQL file](test_queries.sql): germination below `80%`, season from `2026-06-02` (inclusive) to `2026-08-31` (exclusive), traceability lot `1`, and overdue date `2026-11-29` (exclusive).

```text
1. Varieties below their stock target
variety_id,variety,available_seeds,stock_target_seeds
1,Blue Lake,1769,5000
3,Cherokee Purple,0,100
5,California Wonder,0,100
6,Jalapeno,0,100

2. Lots with low latest germination
lot_id,test_id,tested_on,seeds_germinated,seeds_tested,germination_pct
1,3,2026-04-03,10,20,50.00
9,8,2026-04-03,15,20,75.00

3. Most-distributed varieties during the season
variety_id,variety,seeds_distributed
1,Blue Lake,314
2,Provider,65
5,California Wonder,60
8,Buttercrunch,25

4. Members who received seeds from lot 1
distribution_id,distributed_on,member_id,member,lot_id,seeds_issued
1,2026-05-23,1,Synthetic Member 7990,1,40
2,2026-06-02,1,Synthetic Member 7990,1,30
3,2026-06-07,1,Synthetic Member 7990,1,20
4,2026-06-12,2,Synthetic Member 7836,1,10
5,2026-06-17,3,Synthetic Member 9167,1,18
6,2026-06-22,4,Synthetic Member 1432,1,18
7,2026-06-27,5,Synthetic Member 7761,1,17
8,2026-07-02,6,Synthetic Member 6668,1,16
9,2026-07-07,1,Synthetic Member 7990,1,16
10,2026-07-12,2,Synthetic Member 7836,1,19
11,2026-07-17,3,Synthetic Member 9167,1,20
12,2026-07-22,4,Synthetic Member 1432,1,10
13,2026-07-27,5,Synthetic Member 7761,1,16
14,2026-08-01,6,Synthetic Member 6668,1,19
17,2026-09-10,9,Synthetic Member 7545,1,35

5. Overdue grow-out assignments
assignment_id,variety,grower_id,due_on,status
1,Black Seeded Simpson,4,2026-11-19,assigned
2,Black Seeded Simpson,4,2026-11-24,in_progress
```
