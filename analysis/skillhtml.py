import pandas as pd
from sql_connection import connection


# ============================================================
# تنظیمات گزارش
# ============================================================

REPORT_FILE = "skills_analysis_report.html"

sections = []


def add_section(title, content):
    """
    اضافه کردن یک بخش به گزارش نهایی
    """
    sections.append({
        "title": title,
        "content": content
    })


def dataframe_to_html(df, columns=None, index=False):
    """
    تبدیل DataFrame به جدول HTML مرتب
    """

    if columns is not None:
        df = df[columns].copy()

    return df.to_html(
        index=index,
        classes="data-table",
        border=0,
        justify="center"
    )


def add_table_section(title, df, columns=None):
    """
    اضافه کردن یک جدول به گزارش
    """

    html_table = dataframe_to_html(
        df,
        columns=columns
    )

    add_section(title, html_table)


def add_text_section(title, text):
    """
    اضافه کردن متن ساده به گزارش
    """

    add_section(
        title,
        f'<div class="text-result">{text}</div>'
    )


# ============================================================
# 1. بررسی وضعیت داده‌های مهارت
# ============================================================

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


# ============================================================
# 2. تعداد کل آگهی‌ها
# ============================================================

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


# ============================================================
# 3. درصد آگهی‌هایی که مهارت دارند
# ============================================================

skill_coverage = (
    jobs_with_skill
    / total_jobs
    * 100
)


# ============================================================
# نمایش وضعیت داده‌های مهارت
# ============================================================

status_html = f"""
<div class="summary-cards">

    <div class="card">
        <div class="card-title">کل رکوردهای مهارت</div>
        <div class="card-value">
            {df_skill_status.loc[0, "total_skill_records"]:,}
        </div>
    </div>

    <div class="card">
        <div class="card-title">آگهی‌های دارای مهارت</div>
        <div class="card-value">
            {jobs_with_skill:,}
        </div>
    </div>

    <div class="card">
        <div class="card-title">مهارت‌های یکتا</div>
        <div class="card-value">
            {df_skill_status.loc[0, "unique_skills"]:,}
        </div>
    </div>

    <div class="card">
        <div class="card-title">کل آگهی‌ها</div>
        <div class="card-value">
            {total_jobs:,}
        </div>
    </div>

    <div class="card">
        <div class="card-title">پوشش مهارت</div>
        <div class="card-value">
            {skill_coverage:.2f}%
        </div>
    </div>

</div>
"""

add_section(
    "1. وضعیت داده‌های مهارت",
    status_html
)


# ============================================================
# 4. میانگین تعداد مهارت در هر آگهی
# ============================================================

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


skill_count_html = f"""
<div class="summary-cards">

    <div class="card">
        <div class="card-title">میانگین مهارت در هر آگهی</div>
        <div class="card-value">
            {average_skills:.2f}
        </div>
    </div>

    <div class="card">
        <div class="card-title">میانه مهارت در هر آگهی</div>
        <div class="card-value">
            {median_skills:.0f}
        </div>
    </div>

    <div class="card">
        <div class="card-title">بیشترین مهارت در یک آگهی</div>
        <div class="card-value">
            {max_skills}
        </div>
    </div>

</div>
"""

add_section(
    "2. تعداد مهارت در هر آگهی",
    skill_count_html
)


# ============================================================
# 5. پرتکرارترین مهارت‌ها در کل بازار
# ============================================================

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

top_20_skills = df_top_skills.head(20).copy()

top_20_skills["percentage"] = (
    top_20_skills["job_count"]
    / total_jobs
    * 100
)

top_20_skills["percentage"] = (
    top_20_skills["percentage"].round(2)
)

top_20_display = top_20_skills[
    [
        "skill_fa",
        "skill_en",
        "job_count",
        "percentage"
    ]
].copy()

top_20_display.columns = [
    "مهارت",
    "Skill",
    "تعداد آگهی",
    "درصد آگهی‌ها"
]

add_table_section(
    "3. 20 مهارت پرتکرار در کل بازار",
    top_20_display
)


# ============================================================
# 6. مهارت‌های پرتکرار در هر دسته شغلی
# ============================================================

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


df_skill_category = df_skill_category.merge(
    df_category_total,
    on="category_id"
)


df_skill_category["percentage"] = (
    df_skill_category["skill_job_count"]
    / df_skill_category["category_total"]
    * 100
)


# ------------------------------------------------------------
# Top 10 مهارت هر دسته
# ------------------------------------------------------------

for category in df_skill_category["category_en"].unique():

    category_data = (
        df_skill_category[
            df_skill_category["category_en"] == category
        ]
        .sort_values(
            "skill_job_count",
            ascending=False
        )
        .head(10)
        .copy()
    )

    category_display = category_data[
        [
            "skill_fa",
            "skill_en",
            "skill_job_count",
            "percentage"
        ]
    ].copy()

    category_display["percentage"] = (
        category_display["percentage"].round(2)
    )

    category_display.columns = [
        "مهارت",
        "Skill",
        "تعداد آگهی",
        "درصد آگهی‌های دسته"
    ]

    add_table_section(
        f"4. 10 مهارت پرتکرار — {category}",
        category_display
    )


# ============================================================
# 7. مهارت‌های مشترک و تخصصی بین دسته‌ها
# ============================================================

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


# ============================================================
# 7.1 مهارت‌های مشترک
# ============================================================

common_skills = (
    skill_category_summary[
        skill_category_summary["category_count"] >= 3
    ]
    .sort_values(
        ["category_count", "total_job_count"],
        ascending=False
    )
    .head(20)
    .copy()
)

common_display = common_skills[
    [
        "skill_fa",
        "skill_en",
        "category_count",
        "total_job_count"
    ]
].copy()

common_display.columns = [
    "مهارت",
    "Skill",
    "تعداد دسته‌ها",
    "تعداد کل آگهی‌ها"
]

add_table_section(
    "5. 20 مهارت مشترک بین دسته‌های مختلف",
    common_display
)


# ============================================================
# 7.2 مهارت‌های تخصصی یک دسته
# ============================================================

specialized_skills = (
    skill_category_summary[
        skill_category_summary["category_count"] == 1
    ]
    .sort_values(
        "total_job_count",
        ascending=False
    )
    .head(30)
    .copy()
)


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


specialized_display = specialized_skills[
    [
        "skill_fa",
        "skill_en",
        "category_en",
        "total_job_count"
    ]
].copy()

specialized_display.columns = [
    "مهارت",
    "Skill",
    "دسته شغلی",
    "تعداد آگهی‌ها"
]

add_table_section(
    "6. 30 مهارت تخصصی یک دسته شغلی",
    specialized_display
)


# ============================================================
# 8. مهارت‌ها بر اساس سطح شغلی
# ============================================================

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


df_skill_seniority = df_skill_seniority.merge(
    df_seniority_total,
    on="seniority_level_id"
)


df_skill_seniority["percentage"] = (
    df_skill_seniority["skill_job_count"]
    / df_skill_seniority["seniority_total"]
    * 100
)


# ------------------------------------------------------------
# Top 10 مهارت هر سطح شغلی
# ------------------------------------------------------------

for seniority in df_skill_seniority["seniority_en"].unique():

    seniority_data = (
        df_skill_seniority[
            df_skill_seniority["seniority_en"] == seniority
        ]
        .sort_values(
            "skill_job_count",
            ascending=False
        )
        .head(10)
        .copy()
    )

    seniority_display = seniority_data[
        [
            "skill_fa",
            "skill_en",
            "skill_job_count",
            "percentage"
        ]
    ].copy()

    seniority_display["percentage"] = (
        seniority_display["percentage"].round(2)
    )

    seniority_display.columns = [
        "مهارت",
        "Skill",
        "تعداد آگهی",
        "درصد آگهی‌های این سطح"
    ]

    add_table_section(
        f"7. 10 مهارت پرتکرار — سطح {seniority}",
        seniority_display
    )


# ============================================================
# 9. تغییر مهارت‌ها با افزایش سطح شغلی
# ============================================================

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


df_skill_seniority_selected = df_skill_seniority[
    df_skill_seniority["skill_en"].isin(selected_skills)
].copy()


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


skill_seniority_pivot = (
    skill_seniority_pivot.round(2)
)


add_table_section(
    "8. مقایسه مهارت‌ها در سطوح مختلف شغلی",
    skill_seniority_pivot.reset_index()
)


# ============================================================
# 10. رابطه مهارت و حقوق
# ============================================================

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


skill_salary_summary = skill_salary_summary[
    skill_salary_summary["job_count"] >= 10
].copy()


top_salary_skills = (
    skill_salary_summary
    .sort_values(
        "median_salary_min",
        ascending=False
    )
    .head(20)
    .copy()
)


top_salary_display = top_salary_skills[
    [
        "skill_fa",
        "skill_en",
        "job_count",
        "avg_salary_min",
        "median_salary_min",
        "avg_salary_max",
        "median_salary_max"
    ]
].round(2)

top_salary_display.columns = [
    "مهارت",
    "Skill",
    "تعداد آگهی",
    "میانگین حداقل حقوق",
    "میانه حداقل حقوق",
    "میانگین حداکثر حقوق",
    "میانه حداکثر حقوق"
]

add_table_section(
    "9. 20 مهارت با بالاترین میانه حداقل حقوق",
    top_salary_display
)


# ============================================================
# 11. رابطه مهارت، حقوق و دسته شغلی
# ============================================================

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


skill_salary_category_summary = (
    skill_salary_category_summary[
        skill_salary_category_summary["job_count"] >= 10
    ]
    .copy()
)


top_skill_salary_category = (
    skill_salary_category_summary
    .sort_values(
        "median_salary_min",
        ascending=False
    )
    .head(30)
    .copy()
)


top_skill_salary_category_display = (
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
)

top_skill_salary_category_display.columns = [
    "Skill",
    "دسته شغلی",
    "تعداد آگهی",
    "میانگین حداقل حقوق",
    "میانه حداقل حقوق",
    "میانگین حداکثر حقوق",
    "میانه حداکثر حقوق"
]


add_table_section(
    "10. رابطه مهارت + دسته شغلی + حقوق",
    top_skill_salary_category_display
)


# ============================================================
# ساخت فایل HTML نهایی
# ============================================================

html = """
<!DOCTYPE html>

<html lang="fa" dir="rtl">

<head>

<meta charset="UTF-8">

<meta name="viewport"
      content="width=device-width, initial-scale=1.0">

<title>JobVision - Skills Analysis Report</title>


<style>

* {
    box-sizing: border-box;
}


body {

    font-family:
        "Segoe UI",
        Tahoma,
        Arial,
        sans-serif;

    background: #f4f6f9;

    color: #222;

    margin: 0;

    padding: 0;

    direction: rtl;
}


.container {

    width: 94%;

    max-width: 1500px;

    margin: 35px auto;

}


.header {

    background: white;

    padding: 35px;

    border-radius: 14px;

    margin-bottom: 25px;

    box-shadow:
        0 3px 12px rgba(0,0,0,0.08);

    text-align: center;
}


.header h1 {

    margin: 0 0 12px 0;

    font-size: 30px;
}


.header p {

    margin: 0;

    color: #666;

    font-size: 15px;
}


.section {

    background: white;

    padding: 25px;

    margin-bottom: 25px;

    border-radius: 14px;

    box-shadow:
        0 3px 12px rgba(0,0,0,0.07);

    overflow-x: auto;
}


.section h2 {

    margin-top: 0;

    margin-bottom: 22px;

    padding-bottom: 12px;

    border-bottom: 2px solid #eeeeee;

    font-size: 22px;
}


.data-table {

    width: 100%;

    border-collapse: collapse;

    margin-top: 10px;

    font-size: 14px;

    direction: rtl;
}


.data-table th {

    background: #343a40;

    color: white;

    padding: 12px 10px;

    text-align: center;

    font-weight: bold;

    white-space: nowrap;
}


.data-table td {

    padding: 10px;

    border-bottom: 1px solid #e5e5e5;

    text-align: center;

    white-space: nowrap;
}


.data-table tr:nth-child(even) {

    background: #f8f9fa;
}


.data-table tr:hover {

    background: #eef2f5;
}


.summary-cards {

    display: grid;

    grid-template-columns:
        repeat(auto-fit, minmax(190px, 1fr));

    gap: 18px;
}


.card {

    background: #f8f9fa;

    border: 1px solid #e3e6e8;

    border-radius: 12px;

    padding: 22px;

    text-align: center;
}


.card-title {

    font-size: 14px;

    color: #666;

    margin-bottom: 10px;
}


.card-value {

    font-size: 26px;

    font-weight: bold;
}


.text-result {

    font-size: 16px;

    line-height: 2;
}


.footer {

    text-align: center;

    color: #777;

    font-size: 13px;

    padding: 20px;
}


@media print {

    body {

        background: white;
    }

    .container {

        width: 100%;

        margin: 0;
    }

    .section {

        box-shadow: none;

        page-break-inside: avoid;
    }

}


</style>

</head>


<body>

<div class="container">


<div class="header">

    <h1>
        گزارش تحلیل مهارت‌های بازار کار
    </h1>

    <p>
        JobVision — Skills Analysis
    </p>

</div>

"""


# اضافه کردن تمام بخش‌ها

for section in sections:

    html += f"""

    <div class="section">

        <h2>
            {section["title"]}
        </h2>

        {section["content"]}

    </div>

    """


html += """

<div class="footer">

    گزارش تحلیلی پروژه JobVision

</div>


</div>

</body>

</html>
"""


# ============================================================
# ذخیره فایل
# ============================================================

with open(
    REPORT_FILE,
    "w",
    encoding="utf-8"
) as file:

    file.write(html)


print()
print("=" * 60)
print("گزارش با موفقیت ساخته شد")
print("=" * 60)
print()
print(f"فایل گزارش: {REPORT_FILE}")
print()