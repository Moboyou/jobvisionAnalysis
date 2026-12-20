import pandas as pd
from sql_connection import connection
import matplotlib.pyplot as plt


# ==========================================
# 1. توزیع آگهی‌ها بر اساس دسته شغلی
# ==========================================

query_count = """
SELECT
    category_id,
    COUNT(*) AS job_count
FROM Job
GROUP BY category_id
ORDER BY job_count DESC;
"""

df_count = pd.read_sql(query_count, connection)


# اطلاعات دسته‌های شغلی
query_category = """
SELECT
    category_id,
    category_fa,
    category_en
FROM JobCategory;
"""

df_category = pd.read_sql(query_category, connection)


# وصل کردن تعداد آگهی‌ها به نام دسته شغلی
df = df_count.merge(
    df_category,
    on="category_id"
)

print("\nتوزیع آگهی‌ها بر اساس دسته شغلی:")
print(df)


# نمودار
plt.figure(figsize=(12, 6))

plt.bar(
    df["category_en"],
    df["job_count"]
)

plt.xlabel("Job Category")
plt.ylabel("Number of Job Postings")
plt.title("Distribution of Job Postings by Category")

plt.xticks(
    rotation=45,
    ha="right"
)

plt.tight_layout()

plt.savefig(
    "category_distribution.png",
    dpi=300
)

plt.show()


# ==========================================
# 2. توزیع آگهی بر اساس شهر و دسته شغلی
# ==========================================

query_city_category = """
SELECT
    city,
    category_id,
    COUNT(*) AS job_count
FROM Job
GROUP BY city, category_id
ORDER BY category_id, job_count DESC;
"""

df_city_category = pd.read_sql(
    query_city_category,
    connection
)


# اضافه کردن نام دسته شغلی
df_city_category = df_city_category.merge(
    df_category,
    on="category_id"
)

print("\nتعداد آگهی‌ها بر اساس شهر و دسته شغلی:")
print(df_city_category)


# 3 شهر دارای بیشترین آگهی برای هر دسته
for category in df_city_category["category_en"].unique():

    print("\n--------------------------------")
    print(category)
    print("--------------------------------")

    category_data = df_city_category[
        df_city_category["category_en"] == category
    ]

    category_data = category_data.sort_values(
        "job_count",
        ascending=False
    )

    print(
        category_data[
            ["city", "job_count"]
        ].head(3).to_string(index=False)
    )


# ==========================================
# 3. ویژگی‌های آگهی‌های شغلی
# ==========================================

query_job_features = """
SELECT
    category_id,
    seniority_level_id,
    is_remote,
    is_internship,
    salary_min,
    salary_max
FROM Job;
"""

df_features = pd.read_sql(
    query_job_features,
    connection
)

print("\nاطلاعات ویژگی‌های آگهی:")
print(df_features.head())

print("تعداد کل آگهی‌ها:", len(df_features))


# اضافه کردن اطلاعات دسته شغلی
df_features = df_features.merge(
    df_category,
    on="category_id"
)


# ==========================================
# 4. اطلاعات Seniority
# ==========================================

query_seniority = """
SELECT
    seniority_level_id,
    name_en
FROM SeniorityLevel;
"""

df_seniority = pd.read_sql(
    query_seniority,
    connection
)


df_features = df_features.merge(
    df_seniority,
    on="seniority_level_id"
)


# ==========================================
# 5. Seniority × Category
# ==========================================

seniority_count = df_features.groupby(
    ["category_en", "name_en"]
).size().reset_index(
    name="job_count"
)


# تعداد کل آگهی‌های هر دسته
category_total = df_features.groupby(
    "category_en"
).size().reset_index(
    name="category_total"
)


# اضافه کردن تعداد کل به جدول
seniority_count = seniority_count.merge(
    category_total,
    on="category_en"
)


# محاسبه درصد
seniority_count["percentage"] = (
    seniority_count["job_count"]
    / seniority_count["category_total"]
    * 100
)


print("\n================================")
print("Seniority بر اساس دسته شغلی")
print("================================")

print(
    seniority_count.sort_values(
        ["category_en", "job_count"],
        ascending=[True, False]
    ).to_string(index=False)
)


# ==========================================
# 6. Remote × Category
# ==========================================

remote_count = df_features.groupby(
    ["category_en", "is_remote"]
).size().reset_index(
    name="job_count"
)


remote_count = remote_count.merge(
    category_total,
    on="category_en"
)


remote_count["percentage"] = (
    remote_count["job_count"]
    / remote_count["category_total"]
    * 100
)


print("\n================================")
print("وضعیت Remote بر اساس دسته")
print("================================")

print(
    remote_count.sort_values(
        ["category_en", "is_remote"],
        ascending=[True, False]
    ).to_string(index=False)
)


# ==========================================
# 7. Internship × Category
# ==========================================

internship_count = df_features.groupby(
    ["category_en", "is_internship"]
).size().reset_index(
    name="job_count"
)


internship_count = internship_count.merge(
    category_total,
    on="category_en"
)


internship_count["percentage"] = (
    internship_count["job_count"]
    / internship_count["category_total"]
    * 100
)


print("\n================================")
print("وضعیت Internship بر اساس دسته")
print("================================")

print(
    internship_count.sort_values(
        ["category_en", "is_internship"],
        ascending=[True, False]
    ).to_string(index=False)
)


# ==========================================
# 8. Salary × Category
# ==========================================

# فقط آگهی‌هایی که حداقل یکی از اطلاعات حقوق را دارند
salary_data = df_features[
    df_features["salary_min"].notna()
    | df_features["salary_max"].notna()
].copy()


# تعداد آگهی‌های دارای اطلاعات حقوق در هر دسته
salary_summary = salary_data.groupby(
    "category_en"
).agg(

    salary_job_count=(
        "category_en",
        "size"
    ),

    average_min_salary=(
        "salary_min",
        "mean"
    ),

    median_min_salary=(
        "salary_min",
        "median"
    ),

    average_max_salary=(
        "salary_max",
        "mean"
    ),

    median_max_salary=(
        "salary_max",
        "median"
    )

).reset_index()


# تعداد کل آگهی‌های هر دسته را هم اضافه می‌کنیم
salary_summary = salary_summary.merge(
    category_total,
    on="category_en"
)


# درصد آگهی‌هایی که اطلاعات حقوق دارند
salary_summary["salary_data_percentage"] = (
    salary_summary["salary_job_count"]
    / salary_summary["category_total"]
    * 100
)


print("\n================================")
print("وضعیت حقوق بر اساس دسته شغلی")
print("================================")

print(
    salary_summary.sort_values(
        "salary_job_count",
        ascending=False
    ).to_string(index=False)
)