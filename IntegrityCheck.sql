--Integrity Check
SELECT COUNT(*) AS invalid_seniority_ids
FROM Job j
LEFT JOIN SeniorityLevel sl
    ON j.seniority_level_id = sl.seniority_level_id
WHERE sl.seniority_level_id IS NULL;

SELECT COUNT(*) AS invalid_work_type_ids
FROM Job j
LEFT JOIN [WorkType] wt
    ON j.work_type_id = wt.work_type_id
WHERE wt.work_type_id IS NULL;

SELECT COUNT(*) AS invalid_category_ids
FROM Job j
LEFT JOIN JobCategory jc
    ON j.category_id = jc.category_id
WHERE jc.category_id IS NULL;

SELECT COUNT(*) AS invalid_company_ids
FROM Job j
LEFT JOIN Company c
    ON j.company_id = c.company_id
WHERE c.company_id IS NULL;