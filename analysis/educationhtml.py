import pandas as pd
from sql_connection import connection
import base64
from pathlib import Path


# ============================================================
# تنظیمات گزارش HTML
# ============================================================

sections = []


def dataframe_to_html(df, max_rows=None):
    """
    تبدیل DataFrame به جدول HTML
    """

    if df is None or df.empty:
        return "<p>داده‌ای برای نمایش وجود ندارد.</p>"

    display_df = df.copy()

    if max_rows is not None:
        display_df = display_df.head(max_rows)

    # نمایش بهتر درصدها
    for col in display_df.columns:
        if "ratio" in col.lower():
            display_df[col] = (
                display_df[col] * 100
            ).round(2).astype(str) + "%"

    return display_df.to_html(
        index=False,
        classes="data-table",
        border=0,
        justify="center"
    )


def add_section(title, content):
    sections.append(
        f"""
        <section class="section">
            <h2>{title}</h2>
            {content}
        </section>
        """
    )


def add_table_section(title, df, max_rows=None):
    add_section(
        title,
        dataframe_to_html(df, max_rows)
    )


# ============================================================
# 1. دریافت اطلاعات تحصیلات
# ============================================================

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


# ============================================================
# 2. وضعیت کلی تحصیلات
# ============================================================

education_summary = pd.DataFrame({
    "شاخص": [
        "تعداد رکوردهای تحصیلی",
        "تعداد آگهی‌های دارای تحصیلات",
        "تعداد رشته‌های تحصیلی",
        "تعداد مقاطع تحصیلی"
    ],
    "مقدار": [
        len(df_education),
        df_education["job_id"].nunique(),
        df_education["field_id"].nunique(),
        df_education["degree_id"].nunique()
    ]
})

add_table_section(
    "وضعیت اطلاعات تحصیلات",
    education_summary
)


# ============================================================
# 3. تعداد آگهی‌ها بر اساس مقطع تحصیلی
# ============================================================

df_degree = (
    df_education
    .groupby(
        ["degree_id", "degree_fa", "degree_en"]
    )["job_id"]
    .nunique()
    .reset_index(name="job_count")
    .sort_values("job_count", ascending=False)
)

add_table_section(
    "تعداد آگهی‌ها بر اساس مقطع تحصیلی",
    df_degree
)


# ============================================================
# سطح عددی مقاطع تحصیلی
# ============================================================

degree_level = {
    1: 1,   # Associate / کاردانی
    2: 2,   # Bachelor / کارشناسی
    3: 3,   # Master / کارشناسی ارشد
    4: 4    # PhD / دکتری
}


# ============================================================
# 4. تعداد شروط تحصیلی هر آگهی
# ============================================================

df_education_features = (
    df_education
    .groupby("job_id")
    .agg(
        education_requirement_count=("degree_id", "count"),
        education_field_count=("field_id", "nunique")
    )
    .reset_index()
)


# ============================================================
# 5. بالاترین مقطع تحصیلی هر آگهی
# ============================================================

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


# ============================================================
# 6. تعداد مقاطع تحصیلی متفاوت هر آگهی
# ============================================================

df_degree_count = (
    df_education
    .groupby("job_id")["degree_id"]
    .nunique()
    .reset_index(name="education_degree_count")
)


# ============================================================
# 7. اضافه کردن به Featureهای تحصیلات
# ============================================================

df_education_features = df_education_features.merge(
    df_degree_count,
    on="job_id",
    how="left"
)


df_education_features = df_education_features.merge(
    df_max_degree,
    on="job_id",
    how="left"
)


# ============================================================
# 8. مشخص کردن اینکه آگهی شرط تحصیلی دارد یا نه
# ============================================================

df_education_features["has_education_requirement"] = 1


# ============================================================
# 9. نمایش Featureهای ساخته شده
# ============================================================

add_table_section(
    "Education Features - آگهی‌های دارای شرط تحصیلی",
    df_education_features.head(20)
)

feature_summary = pd.DataFrame({
    "شاخص": [
        "تعداد آگهی‌های دارای Feature"
    ],
    "مقدار": [
        len(df_education_features)
    ]
})

add_table_section(
    "خلاصه Education Features",
    feature_summary
)


# ============================================================
# 10. دریافت اطلاعات تمام آگهی‌ها
# ============================================================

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


# ============================================================
# 11. اطلاعات Seniority
# ============================================================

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


# ============================================================
# 12. اتصال Featureهای تحصیلات به تمام آگهی‌ها
# ============================================================

df_education_features = df_jobs.merge(
    df_education_features,
    on="job_id",
    how="left"
)


# ============================================================
# 13. پر کردن مقادیر آگهی‌های بدون شرط تحصیلی
# ============================================================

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


# ============================================================
# 14. بررسی Featureهای نهایی
# ============================================================

add_table_section(
    "Education Features - تمام آگهی‌ها",
    df_education_features.head(20)
)


all_jobs_summary = pd.DataFrame({
    "شاخص": [
        "تعداد کل آگهی‌ها",
        "تعداد آگهی‌های دارای شرط تحصیلی",
        "تعداد آگهی‌های بدون شرط تحصیلی"
    ],
    "مقدار": [
        len(df_education_features),
        df_education_features["has_education_requirement"].sum(),
        (
            df_education_features["has_education_requirement"] == 0
        ).sum()
    ]
})

add_table_section(
    "خلاصه وضعیت شرط تحصیلی در تمام آگهی‌ها",
    all_jobs_summary
)


# ============================================================
# 15. Education Degree Count
# ============================================================

add_table_section(
    "Education Degree Count",
    df_education_features[
        [
            "job_id",
            "education_degree_count",
            "max_degree_level"
        ]
    ].head(20)
)


# ============================================================
# 16. Education × Category
# ============================================================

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


df_category_degree = (
    df_education_features[
        df_education_features["has_education_requirement"] == 1
    ]
    .groupby(
        ["category_id", "category_fa", "category_en"]
    )
    .agg(
        avg_max_degree_level_required=(
            "max_degree_level",
            "mean"
        )
    )
    .reset_index()
)


df_category_education = df_category_total.merge(
    df_category_degree,
    on=[
        "category_id",
        "category_fa",
        "category_en"
    ],
    how="left"
)


df_category_education["education_requirement_ratio"] = (
    df_category_education["jobs_with_education"]
    / df_category_education["job_count"]
)


df_category_education = (
    df_category_education
    .sort_values("job_count", ascending=False)
)


add_table_section(
    "Education × Category",
    df_category_education
)


# ============================================================
# 17. Degree × Category
# ============================================================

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


df_category_jobs = (
    df_jobs
    .groupby(
        [
            "category_id",
            "category_fa",
            "category_en"
        ]
    )["job_id"]
    .nunique()
    .reset_index(name="job_count")
)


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


df_category_degree = df_category_degree.merge(
    df_category_jobs,
    on=[
        "category_id",
        "category_fa",
        "category_en"
    ],
    how="left"
)


df_category_degree["degree_ratio"] = (
    df_category_degree["degree_job_count"]
    / df_category_degree["job_count"]
)


df_category_degree = (
    df_category_degree
    .sort_values(
        ["category_id", "degree_job_count"],
        ascending=[True, False]
    )
)


add_table_section(
    "Degree × Category",
    df_category_degree
)


# ============================================================
# 18. Education × Seniority
# ============================================================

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


add_table_section(
    "Degree × Seniority",
    df_seniority_degree
)


# ============================================================
# ساخت فایل HTML
# ============================================================

html = f"""
<!DOCTYPE html>

<html lang="fa" dir="rtl">

<head>

<meta charset="UTF-8">

<meta name="viewport"
      content="width=device-width, initial-scale=1.0">

<title>JobVision - Education Analysis</title>

<style>

* {{
    box-sizing: border-box;
}}

body {{
    margin: 0;
    padding: 30px;
    font-family:
        "Segoe UI",
        Tahoma,
        Arial,
        sans-serif;

    background: #f4f6f8;
    color: #222;

    direction: rtl;
}}

.container {{
    max-width: 1500px;
    margin: auto;
}}

.header {{
    background: white;
    padding: 30px;
    margin-bottom: 25px;

    border-radius: 14px;

    box-shadow:
        0 3px 12px rgba(0,0,0,0.08);

    text-align: center;
}}

.header h1 {{
    margin: 0 0 10px 0;
    font-size: 30px;
}}

.header p {{
    margin: 0;
    color: #666;
    font-size: 15px;
}}

.section {{
    background: white;

    margin-bottom: 25px;
    padding: 25px;

    border-radius: 14px;

    box-shadow:
        0 3px 12px rgba(0,0,0,0.06);

    overflow-x: auto;
}}

.section h2 {{
    margin-top: 0;
    margin-bottom: 20px;

    font-size: 22px;

    border-right: 5px solid #555;

    padding-right: 12px;
}}

.data-table {{
    width: 100%;

    border-collapse: collapse;

    margin-top: 10px;

    direction: rtl;

    font-size: 14px;
}}

.data-table th {{
    background: #f0f2f4;

    font-weight: bold;

    padding: 12px;

    border: 1px solid #ddd;

    white-space: nowrap;
}}

.data-table td {{
    padding: 10px 12px;

    border: 1px solid #ddd;

    text-align: center;

    white-space: nowrap;
}}

.data-table tr:nth-child(even) {{
    background: #fafafa;
}}

.data-table tr:hover {{
    background: #f1f1f1;
}}

.footer {{
    text-align: center;

    color: #777;

    font-size: 13px;

    padding: 20px;
}}

@media print {{

    body {{
        background: white;
        padding: 0;
    }}

    .section {{
        box-shadow: none;

        border: 1px solid #ddd;

        page-break-inside: avoid;
    }}

    .header {{
        box-shadow: none;

        border: 1px solid #ddd;
    }}
}}

</style>

</head>

<body>

<div class="container">

    <div class="header">

        <h1>
            JobVision - Education Analysis
        </h1>

        <p>
            تحلیل اطلاعات تحصیلی آگهی‌های شغلی
        </p>

    </div>

    {"".join(sections)}

    <div class="footer">

        JobVision Data Analysis

    </div>

</div>

</body>

</html>
"""


# ============================================================
# ذخیره گزارش
# ============================================================

output_file = Path(
    "education_analysis_report.html"
)

output_file.write_text(
    html,
    encoding="utf-8"
)


print()
print("========================================")
print("گزارش HTML با موفقیت ساخته شد")
print("========================================")
print(
    f"فایل گزارش: {output_file.resolve()}"
)
print()