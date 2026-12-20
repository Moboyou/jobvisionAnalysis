import pandas as pd
from sql_connection import connection


# ============================================
# دریافت اطلاعات تحصیلات
# ============================================

query = """
SELECT
    job_id,
    field_id,
    field_fa,
    field_en,
    degree_id,
    degree_fa,
    degree_en
FROM JobAcademicRequirement
"""

df_education = pd.read_sql(query, connection)


# ============================================
# وضعیت کلی تحصیلات
# ============================================

print("\n================================")
print("وضعیت اطلاعات تحصیلات")
print("================================")

print("تعداد رکوردهای تحصیلی:", len(df_education))
print("تعداد آگهی‌های دارای تحصیلات:",
      df_education["job_id"].nunique())
print("تعداد رشته‌های تحصیلی:",
      df_education["field_id"].nunique())
print("تعداد مقاطع تحصیلی:",
      df_education["degree_id"].nunique())


# ============================================
# مقاطع تحصیلی
# ============================================

df_degree = (
    df_education
    .groupby(
        ["degree_id", "degree_fa", "degree_en"]
    )["job_id"]
    .nunique()
    .reset_index(name="job_count")
    .sort_values("job_count", ascending=False)
)

print("\n================================")
print("تعداد آگهی‌ها بر اساس مقطع تحصیلی")
print("================================")

print(df_degree.to_string(index=False))


# سطح عددی مقاطع تحصیلی
degree_level = {
    1: 1,   # Associate / کاردانی
    2: 2,   # Bachelor / کارشناسی
    3: 3,   # Master / کارشناسی ارشد
    4: 4    # PhD / دکتری
}


# --------------------------------------------
# 1. تعداد شروط تحصیلی هر آگهی
# --------------------------------------------

df_education_features = (
    df_education
    .groupby("job_id")
    .agg(
        education_requirement_count=("degree_id", "count"),
        education_field_count=("field_id", "nunique")
    )
    .reset_index()
)


# --------------------------------------------
# 2. بالاترین مقطع تحصیلی هر آگهی
# --------------------------------------------

df_education["degree_level"] = (
    df_education["degree_id"]
    .map(degree_level)
)

df_max_degree = (
    df_education
    .groupby("job_id")["degree_level"]
    .max()
    .reset_index(name="max_degree_level")
)


# --------------------------------------------
# تعداد مقاطع تحصیلی متفاوت هر آگهی
# --------------------------------------------

df_degree_count = (
    df_education
    .groupby("job_id")["degree_id"]
    .nunique()
    .reset_index(name="education_degree_count")
)


# --------------------------------------------
# اضافه کردن به Featureهای تحصیلات
# --------------------------------------------

df_education_features = df_education_features.merge(
    df_degree_count,
    on="job_id",
    how="left"
)



#******************

# --------------------------------------------
# 3. ترکیب Featureها
# --------------------------------------------

df_education_features = df_education_features.merge(
    df_max_degree,
    on="job_id",
    how="left"
)


# --------------------------------------------
# 4. مشخص کردن اینکه آگهی شرط تحصیلی دارد یا نه
# --------------------------------------------

df_education_features["has_education_requirement"] = 1


# --------------------------------------------
# نمایش Featureهای ساخته شده
# --------------------------------------------

print("\n================================")
print("Education Features")
print("================================")

print(
    df_education_features.head(20).to_string(index=False)
)

print("\nتعداد آگهی‌های دارای Feature:")
print(len(df_education_features))


#وصل کردن به Jobs(چون فعلا فقط اونایی که واقعا شرط تحصیل دارن و ذخیره کرده)
# ============================================
# ساخت Feature برای تمام آگهی‌ها
# ============================================

query_jobs = """
SELECT
    j.job_id,
    j.category_id,
    jc.category_fa,
    jc.category_en,
    j.seniority_level_id
FROM Job AS j
LEFT JOIN JobCategory AS jc
    ON j.category_id = jc.category_id
"""

df_jobs = pd.read_sql(query_jobs, connection)

query_seniority = """
SELECT
    seniority_level_id,
    name_fa AS seniority_fa,
    name_en AS seniority_en
FROM SeniorityLevel
"""

df_seniority = pd.read_sql(query_seniority, connection)

df_jobs = df_jobs.merge(
    df_seniority,
    on="seniority_level_id",
    how="left"
)

# اتصال Featureهای تحصیلات به تمام آگهی‌ها
df_education_features = df_jobs.merge(
    df_education_features,
    on="job_id",
    how="left"
)


# آگهی‌هایی که اطلاعات تحصیلات ندارند
df_education_features["has_education_requirement"] = (
    df_education_features["has_education_requirement"]
    .fillna(0)
    .astype(int)
)


df_education_features["education_requirement_count"] = (
    df_education_features["education_requirement_count"]
    .fillna(0)
    .astype(int)
)


df_education_features["education_field_count"] = (
    df_education_features["education_field_count"]
    .fillna(0)
    .astype(int)
)


df_education_features["max_degree_level"] = (
    df_education_features["max_degree_level"]
    .fillna(0)
    .astype(int)
)

df_education_features["education_degree_count"] = (
    df_education_features["education_degree_count"]
    .fillna(0)
    .astype(int)
)

# ============================================
# بررسی Featureهای نهایی
# ============================================

print("\n================================")
print("Education Features - All Jobs")
print("================================")

print(
    df_education_features.head(20).to_string(index=False)
)

print("\nتعداد کل آگهی‌ها:", len(df_education_features))

print(
    "\nتعداد آگهی‌های دارای شرط تحصیلی:",
    df_education_features["has_education_requirement"].sum()
)

print(
    "تعداد آگهی‌های بدون شرط تحصیلی:",
    (df_education_features["has_education_requirement"] == 0).sum()
)

print("\n================================")
print("Education Degree Count")
print("================================")

print(
    df_education_features[
        [
            "job_id",
            "education_degree_count",
            "max_degree_level"
        ]
    ].head(20).to_string(index=False)
)


# ============================================
# Education × Category
# ============================================

# تعداد کل آگهی‌های هر دسته
df_category_total = (
    df_education_features
    .groupby(
        ["category_id", "category_fa", "category_en"]
    )
    .agg(
        job_count=("job_id", "count"),
        jobs_with_education=("has_education_requirement", "sum")
    )
    .reset_index()
)


# فقط آگهی‌هایی که شرط تحصیلی دارند
df_category_degree = (
    df_education_features[
        df_education_features["has_education_requirement"] == 1
    ]
    .groupby(
        ["category_id", "category_fa", "category_en"]
    )
    .agg(
        avg_max_degree_level_required=("max_degree_level", "mean")
    )
    .reset_index()
)


# اتصال دو DataFrame
df_category_education = df_category_total.merge(
    df_category_degree,
    on=["category_id", "category_fa", "category_en"],
    how="left"
)


# نسبت آگهی‌های دارای شرط تحصیلی
df_category_education["education_requirement_ratio"] = (
    df_category_education["jobs_with_education"]
    / df_category_education["job_count"]
)


# مرتب‌سازی
df_category_education = (
    df_category_education
    .sort_values("job_count", ascending=False)
)


print("\n================================")
print("Education × Category")
print("================================")

print(
    df_category_education.to_string(index=False)
)


# ============================================
# Degree × Category
# ============================================

# اطلاعات تحصیلی + دسته شغلی
df_education_category = df_education.merge(
    df_jobs[
        [
            "job_id",
            "category_id",
            "category_fa",
            "category_en"
        ]
    ],
    on="job_id",
    how="left"
)


# تعداد آگهی‌های هر Category
df_category_jobs = (
    df_jobs
    .groupby(
        ["category_id", "category_fa", "category_en"]
    )["job_id"]
    .nunique()
    .reset_index(name="job_count")
)


# تعداد آگهی‌های هر Category برای هر Degree
df_category_degree = (
    df_education_category
    .groupby(
        [
            "category_id",
            "category_fa",
            "category_en",
            "degree_id",
            "degree_fa",
            "degree_en"
        ]
    )["job_id"]
    .nunique()
    .reset_index(name="degree_job_count")
)


# اضافه کردن تعداد کل آگهی‌های Category
df_category_degree = df_category_degree.merge(
    df_category_jobs,
    on=["category_id", "category_fa", "category_en"],
    how="left"
)


# نسبت آگهی‌های آن Category که این Degree را دارند
df_category_degree["degree_ratio"] = (
    df_category_degree["degree_job_count"]
    / df_category_degree["job_count"]
)


# مرتب‌سازی
df_category_degree = (
    df_category_degree
    .sort_values(
        ["category_id", "degree_job_count"],
        ascending=[True, False]
    )
)


print("\n================================")
print("Degree × Category")
print("================================")

print(
    df_category_degree.to_string(index=False)
)



# =================================
# Education × Seniority
# =================================

df_education_seniority = df_education.merge(
    df_jobs[
        [
            "job_id",
            "seniority_level_id",
            "seniority_fa",
            "seniority_en"
        ]
    ],
    on="job_id",
    how="left"
)

df_seniority_jobs = (
    df_jobs
    .groupby(
        [
            "seniority_level_id",
            "seniority_fa",
            "seniority_en"
        ]
    )["job_id"]
    .nunique()
    .reset_index(name="job_count")
)

df_seniority_degree = (
    df_education_seniority
    .groupby(
        [
            "seniority_level_id",
            "seniority_fa",
            "seniority_en",
            "degree_id",
            "degree_fa",
            "degree_en"
        ]
    )["job_id"]
    .nunique()
    .reset_index(name="degree_job_count")
)

df_seniority_degree = df_seniority_degree.merge(
    df_seniority_jobs,
    on=[
        "seniority_level_id",
        "seniority_fa",
        "seniority_en"
    ],
    how="left"
)

df_seniority_degree["degree_ratio"] = (
    df_seniority_degree["degree_job_count"]
    / df_seniority_degree["job_count"]
)

df_seniority_degree = (
    df_seniority_degree
    .sort_values(
        ["seniority_level_id", "degree_job_count"],
        ascending=[True, False]
    )
)

print("\n================================")
print("Degree × Seniority")
print("================================")

print(df_seniority_degree.to_string(index=False))