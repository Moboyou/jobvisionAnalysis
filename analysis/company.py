import pandas as pd
from sql_connection import connection


# ==========================================
# دریافت اطلاعات شرکت و آگهی‌ها
# ==========================================

query = """
SELECT
    j.job_id,
    j.company_id,
    c.name_fa AS company_name,
    c.size AS company_size,
    j.category_id,
    jc.category_fa,
    jc.category_en,
    j.seniority_level_id,
    sl.name_fa AS seniority_fa,
    sl.name_en AS seniority_en
FROM Job j
INNER JOIN Company c
    ON j.company_id = c.company_id
LEFT JOIN JobCategory jc
    ON j.category_id = jc.category_id
LEFT JOIN SeniorityLevel sl
    ON j.seniority_level_id = sl.seniority_level_id
"""

df_jobs = pd.read_sql(query, connection)


# ==========================================
# بررسی اولیه داده
# ==========================================

print("Shape:", df_jobs.shape)

print("\nColumns:")
print(df_jobs.columns.tolist())

print("\nFirst 10 rows:")
print(df_jobs.head(10))
# ==========================================
# بررسی اندازه شرکت‌ها
# ==========================================

print("\nCompany sizes:")
print(df_jobs["company_size"].value_counts(dropna=False))

#آیا شرکت‌های با اندازه‌های مختلف، در دسته‌های شغلی متفاوتی آگهی منتشر می‌کنند؟
# ==========================================
# Company Size × Job Category
# ==========================================

size_category = (
    df_jobs
    .groupby(["company_size", "category_fa"])
    .size()
    .reset_index(name="job_count")
)

# تعداد کل آگهی‌های هر اندازه شرکت
size_totals = (
    df_jobs
    .groupby("company_size")
    .size()
    .reset_index(name="total_jobs")
)

# محاسبه درصد هر دسته شغلی در هر اندازه شرکت
size_category = size_category.merge(
    size_totals,
    on="company_size"
)

size_category["category_ratio"] = (
    size_category["job_count"] / size_category["total_jobs"]
)

# مرتب‌سازی
size_category = size_category.sort_values(
    ["company_size", "job_count"],
    ascending=[True, False]
)

print("\n========================================")
print("Company Size × Job Category")
print("========================================")

print(size_category.to_string(index=False))


#آیا شرکت‌های کوچک، متوسط و بزرگ مهارت‌های متفاوتی از نیروی کار می‌خواهند؟
# ==========================================
# دریافت مهارت‌های موردنیاز
# ==========================================

query_skills = """
SELECT
    js.job_id,
    js.skill_id,
    js.skill_fa,
    js.skill_en,
    js.requirement_type
FROM JobSkills js
"""

df_skills = pd.read_sql(query_skills, connection)


print("\n========================================")
print("Skills Data")
print("========================================")

print("Shape:", df_skills.shape)

print("\nColumns:")
print(df_skills.columns.tolist())

print("\nFirst 10 rows:")
print(df_skills.head(10))

# ==========================================
# اتصال مهارت‌ها به اندازه شرکت
# ==========================================

df_skills = df_skills.merge(
    df_jobs[["job_id", "company_size"]],
    on="job_id",
    how="inner"
)

print("\n========================================")
print("Skills × Company Size")
print("========================================")

print("Shape:", df_skills.shape)

print("\nCompany sizes:")
print(df_skills["company_size"].value_counts(dropna=False))

print("\nRequirement types:")
print(df_skills["requirement_type"].value_counts(dropna=False))



#پرتکرارترین مهارت‌ها در هر اندازه شرکت
# ==========================================
# Company Size × Software Skills
# ==========================================

# فقط مهارت‌های نرم‌افزاری
df_software = df_skills[
    df_skills["requirement_type"] == "Software"
].copy()

# هر مهارت را فقط یک بار برای هر آگهی حساب می‌کنیم
df_software_unique = df_software.drop_duplicates(
    subset=["job_id", "skill_id"]
)

# تعداد آگهی‌های دارای هر مهارت در هر اندازه شرکت
size_skill = (
    df_software_unique
    .groupby(["company_size", "skill_id", "skill_fa", "skill_en"])
    .size()
    .reset_index(name="job_count")
)

# تعداد کل آگهی‌های هر اندازه شرکت
size_totals = (
    df_jobs
    .groupby("company_size")
    .size()
    .reset_index(name="total_jobs")
)

# اتصال تعداد کل آگهی‌ها
size_skill = size_skill.merge(
    size_totals,
    on="company_size",
    how="left"
)

# درصد آگهی‌هایی که آن مهارت را درخواست کرده‌اند
size_skill["skill_ratio"] = (
    size_skill["job_count"] / size_skill["total_jobs"]
)

# مرتب‌سازی بر اساس اندازه شرکت و تعداد آگهی
size_skill = size_skill.sort_values(
    ["company_size", "job_count"],
    ascending=[True, False]
)

print("\n========================================")
print("Top 10 Software Skills by Company Size")
print("========================================")

# 10 مهارت پرتکرار برای هر اندازه شرکت
top_skills = (
    size_skill
    .groupby("company_size", group_keys=False)
    .head(10)
)

print(
    top_skills[
        [
            "company_size",
            "skill_fa",
            "job_count",
            "skill_ratio"
        ]
    ].to_string(index=False)
)



# ==========================================
# Company Size × Seniority
# ==========================================

size_seniority = (
    df_jobs
    .groupby(
        ["company_size", "seniority_fa", "seniority_en"]
    )
    .size()
    .reset_index(name="job_count")
)

size_totals = (
    df_jobs
    .groupby("company_size")
    .size()
    .reset_index(name="total_jobs")
)

size_seniority = size_seniority.merge(
    size_totals,
    on="company_size",
    how="left"
)

size_seniority["seniority_ratio"] = (
    size_seniority["job_count"] /
    size_seniority["total_jobs"]
)

size_seniority = size_seniority.sort_values(
    ["company_size", "job_count"],
    ascending=[True, False]
)

print("\n========================================")
print("Company Size × Seniority")
print("========================================")

print(
    size_seniority[
        [
            "company_size",
            "seniority_fa",
            "job_count",
            "seniority_ratio"
        ]
    ].to_string(index=False)
)