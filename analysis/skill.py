
import pandas as pd
from sql_connection import connection


# ==========================================
# 1. بررسی وضعیت داده‌های مهارت
# ==========================================

query_skill_status = """
SELECT
    COUNT(*) AS total_skill_records,
    COUNT(DISTINCT job_id) AS jobs_with_skill,
    COUNT(DISTINCT skill_id) AS unique_skills
FROM JobSkills;
"""

df_skill_status = pd.read_sql(
    query_skill_status,
    connection
)

print("\n================================")
print("وضعیت داده‌های مهارت")
print("================================")

print(df_skill_status.to_string(index=False))


# ==========================================
# 2. تعداد کل آگهی‌ها
# ==========================================

query_total_jobs = """
SELECT
    COUNT(*) AS total_jobs
FROM Job;
"""

df_total_jobs = pd.read_sql(
    query_total_jobs,
    connection
)

total_jobs = df_total_jobs.loc[0, "total_jobs"]

jobs_with_skill = df_skill_status.loc[0, "jobs_with_skill"]


# ==========================================
# 3. درصد آگهی‌هایی که مهارت دارند
# ==========================================

skill_coverage = (
    jobs_with_skill
    / total_jobs
    * 100
)

print("\nتعداد کل آگهی‌ها:", total_jobs)

print(
    "تعداد آگهی‌های دارای مهارت:",
    jobs_with_skill
)

print(
    "درصد آگهی‌های دارای مهارت:",
    round(skill_coverage, 2),
    "%"
)


# ==========================================
# 4. میانگین تعداد مهارت در هر آگهی
# ==========================================

query_skill_per_job = """
SELECT
    job_id,
    COUNT(*) AS skill_count
FROM JobSkills
GROUP BY job_id;
"""

df_skill_per_job = pd.read_sql(
    query_skill_per_job,
    connection
)

average_skills = df_skill_per_job["skill_count"].mean()

max_skills = df_skill_per_job["skill_count"].max()

median_skills = df_skill_per_job["skill_count"].median()


print("\n================================")
print("تعداد مهارت در هر آگهی")
print("================================")

print(
    "میانگین تعداد مهارت:",
    round(average_skills, 2)
)

print(
    "میانه تعداد مهارت:",
    median_skills
)

print(
    "بیشترین تعداد مهارت در یک آگهی:",
    max_skills
)



# ==========================================
# 5. پرتکرارترین مهارت‌ها در کل بازار
# ==========================================

query_top_skills = """
SELECT
    skill_id,
    skill_fa,
    skill_en,
    COUNT(DISTINCT job_id) AS job_count
FROM JobSkills
GROUP BY
    skill_id,
    skill_fa,
    skill_en
ORDER BY job_count DESC;
"""

df_top_skills = pd.read_sql(
    query_top_skills,
    connection
)


# فقط 20 مهارت اول
top_20_skills = df_top_skills.head(20).copy()


# درصد آگهی‌هایی که هر مهارت را درخواست کرده‌اند
top_20_skills["percentage"] = (
    top_20_skills["job_count"]
    / total_jobs
    * 100
)


print("\n================================")
print("20 مهارت پرتکرار در کل بازار")
print("================================")

print(
    top_20_skills[
        [
            "skill_fa",
            "skill_en",
            "job_count",
            "percentage"
        ]
    ].to_string(index=False)
)




# ==========================================
# 6. مهارت‌های پرتکرار در هر دسته شغلی
# ==========================================

query_skill_category = """
SELECT
    j.category_id,
    jc.category_fa,
    jc.category_en,
    js.skill_id,
    js.skill_fa,
    js.skill_en,
    COUNT(DISTINCT js.job_id) AS skill_job_count
FROM JobSkills js
JOIN Job j
    ON js.job_id = j.job_id
JOIN JobCategory jc
    ON j.category_id = jc.category_id
GROUP BY
    j.category_id,
    jc.category_fa,
    jc.category_en,
    js.skill_id,
    js.skill_fa,
    js.skill_en;
"""

df_skill_category = pd.read_sql(
    query_skill_category,
    connection
)


# تعداد کل آگهی‌های هر دسته
query_category_total = """
SELECT
    category_id,
    COUNT(*) AS category_total
FROM Job
GROUP BY category_id;
"""

df_category_total = pd.read_sql(
    query_category_total,
    connection
)


# اضافه کردن تعداد کل آگهی‌های هر دسته
df_skill_category = df_skill_category.merge(
    df_category_total,
    on="category_id"
)


# درصد آگهی‌های هر دسته که این مهارت را دارند
df_skill_category["percentage"] = (
    df_skill_category["skill_job_count"]
    / df_skill_category["category_total"]
    * 100
)


# ==========================================
# نمایش Top 10 مهارت هر دسته
# ==========================================

print("\n================================")
print("10 مهارت پرتکرار در هر دسته شغلی")
print("================================")


for category in df_skill_category["category_en"].unique():

    print("\n--------------------------------")
    print(category)
    print("--------------------------------")

    category_data = df_skill_category[
        df_skill_category["category_en"] == category
    ].sort_values(
        "skill_job_count",
        ascending=False
    ).head(10)

    print(
        category_data[
            [
                "skill_fa",
                "skill_en",
                "skill_job_count",
                "percentage"
            ]
        ].to_string(index=False)
    )




# ==========================================
# 7. مهارت‌های مشترک و تخصصی بین دسته‌ها
# ==========================================

# تعداد دسته‌هایی که هر مهارت در آن‌ها وجود دارد
skill_category_summary = (
    df_skill_category
    .groupby(
        ["skill_id", "skill_fa", "skill_en"],
        as_index=False
    )
    .agg(
        category_count=("category_id", "nunique"),
        total_job_count=("skill_job_count", "sum")
    )
)


# ==========================================
# 7.1 مهارت‌های مشترک بین دسته‌ها
# ==========================================

common_skills = (
    skill_category_summary[
        skill_category_summary["category_count"] >= 3
    ]
    .sort_values(
        ["category_count", "total_job_count"],
        ascending=False
    )
    .head(20)
)

print("\n================================")
print("20 مهارت مشترک بین دسته‌های مختلف")
print("================================")

print(
    common_skills[
        [
            "skill_fa",
            "skill_en",
            "category_count",
            "total_job_count"
        ]
    ].to_string(index=False)
)


# ==========================================
# 7.2 مهارت‌های تخصصی یک دسته
# ==========================================

specialized_skills = (
    skill_category_summary[
        skill_category_summary["category_count"] == 1
    ]
    .sort_values(
        "total_job_count",
        ascending=False
    )
    .head(30)
)


# پیدا کردن نام دسته مربوط به هر مهارت
specialized_skills = specialized_skills.merge(
    df_skill_category[
        [
            "skill_id",
            "category_en"
        ]
    ].drop_duplicates("skill_id"),
    on="skill_id",
    how="left"
)

print("\n================================")
print("30 مهارت تخصصی یک دسته شغلی")
print("================================")

print(
    specialized_skills[
        [
            "skill_fa",
            "skill_en",
            "category_en",
            "total_job_count"
        ]
    ].to_string(index=False)
)







# ==========================================
# 8. مهارت‌ها بر اساس سطح شغلی
# ==========================================

query_skill_seniority = """
SELECT
    j.seniority_level_id,
    sl.name_fa AS seniority_fa,
    sl.name_en AS seniority_en,
    js.skill_id,
    js.skill_fa,
    js.skill_en,
    COUNT(DISTINCT js.job_id) AS skill_job_count
FROM JobSkills js
JOIN Job j
    ON js.job_id = j.job_id
JOIN SeniorityLevel sl
    ON j.seniority_level_id = sl.seniority_level_id
GROUP BY
    j.seniority_level_id,
    sl.name_fa,
    sl.name_en,
    js.skill_id,
    js.skill_fa,
    js.skill_en;
"""

df_skill_seniority = pd.read_sql(
    query_skill_seniority,
    connection
)


# ==========================================
# تعداد کل آگهی‌های هر سطح شغلی
# ==========================================

query_seniority_total = """
SELECT
    seniority_level_id,
    COUNT(*) AS seniority_total
FROM Job
GROUP BY seniority_level_id;
"""

df_seniority_total = pd.read_sql(
    query_seniority_total,
    connection
)


# اضافه کردن تعداد کل آگهی‌های هر سطح
df_skill_seniority = df_skill_seniority.merge(
    df_seniority_total,
    on="seniority_level_id"
)


# درصد آگهی‌های هر سطح که مهارت را درخواست کرده‌اند
df_skill_seniority["percentage"] = (
    df_skill_seniority["skill_job_count"]
    / df_skill_seniority["seniority_total"]
    * 100
)


# ==========================================
# نمایش 10 مهارت برتر هر سطح شغلی
# ==========================================

print("\n================================")
print("10 مهارت پرتکرار در هر سطح شغلی")
print("================================")


for seniority in df_skill_seniority["seniority_en"].unique():

    print("\n--------------------------------")
    print(seniority)
    print("--------------------------------")

    seniority_data = (
        df_skill_seniority[
            df_skill_seniority["seniority_en"] == seniority
        ]
        .sort_values(
            "skill_job_count",
            ascending=False
        )
        .head(10)
    )

    print(
        seniority_data[
            [
                "skill_fa",
                "skill_en",
                "skill_job_count",
                "percentage"
            ]
        ].to_string(index=False)
    )



# ==========================================
# 9. تغییر مهارت‌ها با افزایش سطح شغلی
# ==========================================

# مهارت‌هایی که می‌خواهیم بین سطوح مختلف مقایسه کنیم
selected_skills = [
    "English",
    "Git",
    "Python",
    "Linux",
    "Docker",
    "Microsoft SQL Server",
    "REST API",
    "Kubernetes",
    "JavaScript",
    "PostgreSQL"
]


# فقط مهارت‌های انتخاب‌شده
df_skill_seniority_selected = df_skill_seniority[
    df_skill_seniority["skill_en"].isin(selected_skills)
].copy()


# ساخت جدول:
# سطر = مهارت
# ستون = سطح شغلی
# مقدار = درصد آگهی‌های آن سطح که مهارت را خواسته‌اند

skill_seniority_pivot = (
    df_skill_seniority_selected
    .pivot_table(
        index="skill_en",
        columns="seniority_en",
        values="percentage",
        aggfunc="first",
        fill_value=0
    )
)


print("\n================================")
print("مقایسه مهارت‌ها در سطوح مختلف شغلی")
print("================================")

print(
    skill_seniority_pivot.round(2).to_string()
)



# ==========================================
# 10. رابطه مهارت و حقوق
# ==========================================

query_skill_salary = """
SELECT
    js.skill_id,
    js.skill_fa,
    js.skill_en,
    j.job_id,
    j.salary_min,
    j.salary_max
FROM JobSkills js
JOIN Job j
    ON js.job_id = j.job_id
WHERE
    j.salary_min IS NOT NULL
    OR j.salary_max IS NOT NULL;
"""

df_skill_salary = pd.read_sql(
    query_skill_salary,
    connection
)


# ==========================================
# محاسبه حقوق میانه و میانگین برای هر مهارت
# ==========================================

skill_salary_summary = (
    df_skill_salary
    .groupby(
        ["skill_id", "skill_fa", "skill_en"],
        as_index=False
    )
    .agg(
        job_count=("job_id", "nunique"),
        avg_salary_min=("salary_min", "mean"),
        median_salary_min=("salary_min", "median"),
        avg_salary_max=("salary_max", "mean"),
        median_salary_max=("salary_max", "median")
    )
)


# فقط مهارت‌هایی که تعداد کافی آگهی حقوق‌دار دارند
skill_salary_summary = skill_salary_summary[
    skill_salary_summary["job_count"] >= 10
].copy()


# ==========================================
# مرتب‌سازی بر اساس میانه حداقل حقوق
# ==========================================

top_salary_skills = (
    skill_salary_summary
    .sort_values(
        "median_salary_min",
        ascending=False
    )
    .head(20)
)


print("\n================================")
print("20 مهارت با بالاترین میانه حداقل حقوق")
print("================================")

print(
    top_salary_skills[
        [
            "skill_fa",
            "skill_en",
            "job_count",
            "avg_salary_min",
            "median_salary_min",
            "avg_salary_max",
            "median_salary_max"
        ]
    ]
    .round(2)
    .to_string(index=False)
)



# ==========================================
# 11. رابطه مهارت، حقوق و دسته شغلی
# ==========================================

query_skill_salary_category = """
SELECT
    j.category_id,
    jc.category_fa,
    jc.category_en,
    js.skill_id,
    js.skill_fa,
    js.skill_en,
    j.job_id,
    j.salary_min,
    j.salary_max
FROM JobSkills js
JOIN Job j
    ON js.job_id = j.job_id
JOIN JobCategory jc
    ON j.category_id = jc.category_id
WHERE
    j.salary_min IS NOT NULL
    OR j.salary_max IS NOT NULL;
"""

df_skill_salary_category = pd.read_sql(
    query_skill_salary_category,
    connection
)


# ==========================================
# خلاصه حقوق هر مهارت در هر دسته
# ==========================================

skill_salary_category_summary = (
    df_skill_salary_category
    .groupby(
        [
            "category_id",
            "category_fa",
            "category_en",
            "skill_id",
            "skill_fa",
            "skill_en"
        ],
        as_index=False
    )
    .agg(
        job_count=("job_id", "nunique"),
        avg_salary_min=("salary_min", "mean"),
        median_salary_min=("salary_min", "median"),
        avg_salary_max=("salary_max", "mean"),
        median_salary_max=("salary_max", "median")
    )
)


# ==========================================
# فقط مهارت‌هایی که حداقل 10 آگهی حقوق‌دار
# در یک دسته دارند
# ==========================================

skill_salary_category_summary = (
    skill_salary_category_summary[
        skill_salary_category_summary["job_count"] >= 10
    ]
    .copy()
)


# ==========================================
# نمایش 30 مورد با بالاترین میانه حداقل حقوق
# ==========================================

top_skill_salary_category = (
    skill_salary_category_summary
    .sort_values(
        "median_salary_min",
        ascending=False
    )
    .head(30)
)


print("\n================================")
print("مهارت + دسته شغلی + حقوق")
print("================================")

print(
    top_skill_salary_category[
        [
            "skill_en",
            "category_en",
            "job_count",
            "avg_salary_min",
            "median_salary_min",
            "avg_salary_max",
            "median_salary_max"
        ]
    ]
    .round(2)
    .to_string(index=False)
)