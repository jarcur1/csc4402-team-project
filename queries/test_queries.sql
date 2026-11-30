-- 1. Varieties below their stock target
SELECT v.variety_id, v.name AS variety, s.available_seeds, s.stock_target_seeds
FROM variety_stock AS s
JOIN variety AS v USING (variety_id)
WHERE s.available_seeds < s.stock_target_seeds
ORDER BY v.variety_id;

-- 2. Lots with low latest germination
WITH ranked_tests AS (
    SELECT *, ROW_NUMBER() OVER (
        PARTITION BY lot_id ORDER BY tested_on DESC, test_id DESC
    ) AS test_rank
    FROM germination_test
)
SELECT lot_id, test_id, tested_on, seeds_germinated, seeds_tested,
       printf('%.2f', 100.0 * seeds_germinated / seeds_tested) AS germination_pct
FROM ranked_tests
WHERE test_rank = 1 AND 1.0 * seeds_germinated / seeds_tested < 0.80
ORDER BY lot_id;

-- 3. Most-distributed varieties during the season
SELECT v.variety_id, v.name AS variety, SUM(i.seeds_issued) AS seeds_distributed
FROM distribution AS d
JOIN distribution_item AS i USING (distribution_id)
JOIN seed_lot AS l USING (lot_id)
JOIN variety AS v USING (variety_id)
WHERE d.distributed_on >= '2026-06-02' AND d.distributed_on < '2026-08-31'
GROUP BY v.variety_id, v.name
ORDER BY seeds_distributed DESC, v.variety_id;

-- 4. Members who received seeds from lot 1
SELECT d.distribution_id, d.distributed_on, m.member_id, m.name AS member,
       i.lot_id, i.seeds_issued
FROM distribution_item AS i
JOIN distribution AS d USING (distribution_id)
JOIN member AS m USING (member_id)
WHERE i.lot_id = 1
ORDER BY d.distributed_on, d.distribution_id;

-- 5. Overdue grow-out assignments
SELECT a.assignment_id, v.name AS variety, a.grower_id, a.due_on, a.status
FROM growout_assignment AS a
JOIN variety AS v USING (variety_id)
WHERE a.due_on < '2026-11-29' AND a.status IN ('assigned', 'in_progress')
ORDER BY a.due_on, a.assignment_id;
