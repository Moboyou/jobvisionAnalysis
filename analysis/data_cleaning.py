import pandas as pd
from sql_connection import connection


# ==========================================
# دریافت اطلاعات جدول Job
# ==========================================

query = """
SELECT
    job_id,
    first_seen,
    title,
    link,
    is_persian,
    company_id,
    city,
    category_id,
    work_type_id,
    seniority_level_id,
    salary_min,
    salary_max,
    required_experience_year,
    required_age_min,
    required_age_max,
    is_internship,
    is_remote,
    activation_time,
    expire_time,
    is_expired
FROM Job
"""

jobs = pd.read_sql(query, connection)


# ==========================================
# 1. اطلاعات کلی
# ==========================================

print("=" * 60)
print("GENERAL INFORMATION")
print("=" * 60)

print(f"Number of rows: {len(jobs)}")
print(f"Number of columns: {len(jobs.columns)}")

print("\nColumns:")
print(jobs.columns.tolist())


# ==========================================
# 2. نوع داده‌ها
# ==========================================

print("\n" + "=" * 60)
print("DATA TYPES")
print("=" * 60)

print(jobs.dtypes)


# ==========================================
# 3. Missing Values
# ==========================================

print("\n" + "=" * 60)
print("MISSING VALUES")
print("=" * 60)

missing = pd.DataFrame({
    "missing_count": jobs.isna().sum(),
    "missing_percentage": (
        jobs.isna().mean() * 100
    ).round(2)
})

missing = missing.sort_values(
    by="missing_count",
    ascending=False
)

print(missing)


# ==========================================
# 4. Duplicate Rows
# ==========================================

print("\n" + "=" * 60)
print("DUPLICATE ROWS")
print("=" * 60)

duplicate_rows = jobs.duplicated().sum()

print(f"Duplicate rows: {duplicate_rows}")


# ==========================================
# 5. Duplicate Job IDs
# ==========================================

print("\n" + "=" * 60)
print("DUPLICATE JOB IDs")
print("=" * 60)

duplicate_job_ids = jobs[
    jobs["job_id"].duplicated(keep=False)
]

print(
    f"Number of duplicated job IDs: "
    f"{duplicate_job_ids['job_id'].nunique()}"
)

if len(duplicate_job_ids) > 0:
    print("\nDuplicated records:")
    print(
        duplicate_job_ids.sort_values("job_id")
    )


# ==========================================
# 6. Missing Important Fields
# ==========================================

print("\n" + "=" * 60)
print("IMPORTANT TEXT FIELDS")
print("=" * 60)

text_columns = [
    "title",
    "link",
    "city"
]

for column in text_columns:

    empty_values = (
        jobs[column]
        .fillna("")
        .astype(str)
        .str.strip()
        .eq("")
        .sum()
    )

    print(
        f"{column}: "
        f"{empty_values} empty values"
    )


# ==========================================
# 7. Salary Check
# ==========================================

print("\n" + "=" * 60)
print("SALARY CHECK")
print("=" * 60)

negative_salary_min = jobs[
    jobs["salary_min"].notna() &
    (jobs["salary_min"] < 0)
]

negative_salary_max = jobs[
    jobs["salary_max"].notna() &
    (jobs["salary_max"] < 0)
]

print(
    f"Negative salary_min: "
    f"{len(negative_salary_min)}"
)

print(
    f"Negative salary_max: "
    f"{len(negative_salary_max)}"
)


# ==========================================
# 8. Salary Range
# ==========================================

print("\n" + "=" * 60)
print("SALARY RANGE CONSISTENCY")
print("=" * 60)

invalid_salary_range = jobs[
    jobs["salary_min"].notna() &
    jobs["salary_max"].notna() &
    (jobs["salary_min"] > jobs["salary_max"])
]

print(
    f"salary_min > salary_max: "
    f"{len(invalid_salary_range)}"
)

if len(invalid_salary_range) > 0:
    print("\nProblematic records:")
    print(
        invalid_salary_range[
            [
                "job_id",
                "salary_min",
                "salary_max"
            ]
        ]
    )


# ==========================================
# 9. Experience Check
# ==========================================

print("\n" + "=" * 60)
print("EXPERIENCE CHECK")
print("=" * 60)

negative_experience = jobs[
    jobs["required_experience_year"].notna() &
    (jobs["required_experience_year"] < 0)
]

print(
    f"Negative required_experience: "
    f"{len(negative_experience)}"
)


# ==========================================
# 10. Age Check
# ==========================================

print("\n" + "=" * 60)
print("AGE CHECK")
print("=" * 60)

invalid_min_age = jobs[
    jobs["required_age_min"].notna() &
    (
        (jobs["required_age_min"] < 0) |
        (jobs["required_age_min"] > 100)
    )
]

invalid_max_age = jobs[
    jobs["required_age_max"].notna() &
    (
        (jobs["required_age_max"] < 0) |
        (jobs["required_age_max"] > 100)
    )
]

print(
    f"Invalid minimum age: "
    f"{len(invalid_min_age)}"
)

print(
    f"Invalid maximum age: "
    f"{len(invalid_max_age)}"
)


# ==========================================
# 11. Age Range
# ==========================================

print("\n" + "=" * 60)
print("AGE RANGE CONSISTENCY")
print("=" * 60)

invalid_age_range = jobs[
    jobs["required_age_min"].notna() &
    jobs["required_age_max"].notna() &
    (
        jobs["required_age_min"] >
        jobs["required_age_max"]
    )
]

print(
    f"minimum age > maximum age: "
    f"{len(invalid_age_range)}"
)

if len(invalid_age_range) > 0:
    print("\nProblematic records:")
    print(
        invalid_age_range[
            [
                "job_id",
                "required_age_min",
                "required_age_max"
            ]
        ]
    )


# ==========================================
# 12. Date Check
# ==========================================

print("\n" + "=" * 60)
print("DATE CHECK")
print("=" * 60)

date_columns = [
    "first_seen",
    "activation_time",
    "expire_time"
]

for column in date_columns:

    print(
        f"{column}: "
        f"{jobs[column].isna().sum()} missing values"
    )


# ==========================================
# 13. Activation / Expiry Consistency
# ==========================================

print("\n" + "=" * 60)
print("DATE RANGE CONSISTENCY")
print("=" * 60)

invalid_dates = jobs[
    jobs["activation_time"].notna() &
    jobs["expire_time"].notna() &
    (
        jobs["activation_time"] >
        jobs["expire_time"]
    )
]

print(
    f"activation_time > expire_time: "
    f"{len(invalid_dates)}"
)

if len(invalid_dates) > 0:
    print("\nProblematic records:")
    print(
        invalid_dates[
            [
                "job_id",
                "activation_time",
                "expire_time"
            ]
        ]
    )


# ==========================================
# 14. Boolean Columns
# ==========================================

print("\n" + "=" * 60)
print("BOOLEAN COLUMNS")
print("=" * 60)

boolean_columns = [
    "is_persian",
    "is_internship",
    "is_remote",
    "is_expired"
]

for column in boolean_columns:

    print(f"\n--- {column} ---")

    print(
        jobs[column]
        .value_counts(dropna=False)
    )


# ==========================================
# 15. ID Columns
# ==========================================

print("\n" + "=" * 60)
print("ID COLUMNS")
print("=" * 60)

id_columns = [
    "company_id",
    "category_id",
    "work_type_id",
    "seniority_level_id"
]

for column in id_columns:

    print(f"\n--- {column} ---")

    print(
        f"Missing: "
        f"{jobs[column].isna().sum()}"
    )

    print(
        f"Unique values: "
        f"{jobs[column].nunique()}"
    )


# ==========================================
# پایان
# ==========================================

print("\n" + "=" * 60)
print("DATA QUALITY CHECK FINISHED")
print("=" * 60)

print("""
IMPORTANT:
No records were deleted.
No values were modified.
No missing values were filled.

This script only identifies possible data-quality problems.
""")