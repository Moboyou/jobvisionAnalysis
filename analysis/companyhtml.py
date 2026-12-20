import pandas as pd
from sql_connection import connection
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

    # تبدیل نسبت‌ها به درصد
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
        dataframe_to_html(
            df,
            max_rows
        )
    )


# ============================================================
# 1. دریافت اطلاعات شرکت و آگهی‌ها
# ============================================================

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

df_jobs = pd.read_sql(
    query,
    connection
)


# ============================================================
# 2. بررسی اولیه داده
# ============================================================

basic_summary = pd.DataFrame({

    "شاخص": [
        "تعداد ردیف‌ها",
        "تعداد ستون‌ها"
    ],

    "مقدار": [
        df_jobs.shape[0],
        df_jobs.shape[1]
    ]

})


add_table_section(
    "بررسی اولیه داده‌های شرکت و آگهی‌ها",
    basic_summary
)


# ستون‌ها

columns_df = pd.DataFrame({

    "column_name": df_jobs.columns.tolist()

})


add_table_section(
    "ستون‌های داده",
    columns_df
)


# 10 ردیف اول

add_table_section(
    "10 ردیف اول داده‌ها",
    df_jobs.head(10)
)


# ============================================================
# 3. بررسی اندازه شرکت‌ها
# ============================================================

company_size_counts = (
    df_jobs["company_size"]
    .value_counts(dropna=False)
    .reset_index()
)

company_size_counts.columns = [
    "company_size",
    "job_count"
]


add_table_section(
    "توزیع آگهی‌ها بر اساس اندازه شرکت",
    company_size_counts
)


# ============================================================
# 4. Company Size × Job Category
# ============================================================

size_category = (
    df_jobs
    .groupby(
        [
            "company_size",
            "category_fa"
        ]
    )
    .size()
    .reset_index(
        name="job_count"
    )
)


# تعداد کل آگهی‌های هر اندازه شرکت

size_totals = (
    df_jobs
    .groupby("company_size")
    .size()
    .reset_index(
        name="total_jobs"
    )
)


# محاسبه درصد

size_category = size_category.merge(
    size_totals,
    on="company_size"
)


size_category["category_ratio"] = (
    size_category["job_count"]
    / size_category["total_jobs"]
)


# مرتب‌سازی

size_category = size_category.sort_values(
    [
        "company_size",
        "job_count"
    ],
    ascending=[
        True,
        False
    ]
)


add_table_section(
    "Company Size × Job Category",
    size_category
)


# ============================================================
# 5. دریافت مهارت‌های موردنیاز
# ============================================================

query_skills = """
SELECT
    js.job_id,
    js.skill_id,
    js.skill_fa,
    js.skill_en,
    js.requirement_type
FROM JobSkills js
"""

df_skills = pd.read_sql(
    query_skills,
    connection
)


# ============================================================
# 6. بررسی داده‌های Skills
# ============================================================

skills_summary = pd.DataFrame({

    "شاخص": [
        "تعداد ردیف‌ها",
        "تعداد ستون‌ها"
    ],

    "مقدار": [
        df_skills.shape[0],
        df_skills.shape[1]
    ]

})


add_table_section(
    "بررسی اولیه داده‌های مهارت‌ها",
    skills_summary
)


skills_columns = pd.DataFrame({

    "column_name":
        df_skills.columns.tolist()

})


add_table_section(
    "ستون‌های داده مهارت‌ها",
    skills_columns
)


add_table_section(
    "10 ردیف اول مهارت‌ها",
    df_skills.head(10)
)


# ============================================================
# 7. اتصال مهارت‌ها به اندازه شرکت
# ============================================================

df_skills = df_skills.merge(
    df_jobs[
        [
            "job_id",
            "company_size"
        ]
    ],
    on="job_id",
    how="inner"
)


# بررسی اندازه شرکت‌ها

skills_company_sizes = (
    df_skills["company_size"]
    .value_counts(
        dropna=False
    )
    .reset_index()
)

skills_company_sizes.columns = [
    "company_size",
    "skill_record_count"
]


add_table_section(
    "Skills × Company Size",
    skills_company_sizes
)


# بررسی نوع مهارت

requirement_types = (
    df_skills["requirement_type"]
    .value_counts(
        dropna=False
    )
    .reset_index()
)

requirement_types.columns = [
    "requirement_type",
    "record_count"
]


add_table_section(
    "نوع مهارت‌ها",
    requirement_types
)


# ============================================================
# 8. Company Size × Software Skills
# ============================================================

# فقط مهارت‌های نرم‌افزاری

df_software = df_skills[
    df_skills["requirement_type"]
    == "Software"
].copy()


# هر مهارت فقط یک بار برای هر آگهی

df_software_unique = (
    df_software
    .drop_duplicates(
        subset=[
            "job_id",
            "skill_id"
        ]
    )
)


# تعداد آگهی‌های دارای هر مهارت

size_skill = (
    df_software_unique
    .groupby(
        [
            "company_size",
            "skill_id",
            "skill_fa",
            "skill_en"
        ]
    )
    .size()
    .reset_index(
        name="job_count"
    )
)


# تعداد کل آگهی‌های هر اندازه شرکت

size_totals = (
    df_jobs
    .groupby("company_size")
    .size()
    .reset_index(
        name="total_jobs"
    )
)


# اتصال تعداد کل آگهی‌ها

size_skill = size_skill.merge(
    size_totals,
    on="company_size",
    how="left"
)


# درصد آگهی‌هایی که مهارت را درخواست کرده‌اند

size_skill["skill_ratio"] = (
    size_skill["job_count"]
    / size_skill["total_jobs"]
)


# مرتب‌سازی

size_skill = size_skill.sort_values(
    [
        "company_size",
        "job_count"
    ],
    ascending=[
        True,
        False
    ]
)


# ============================================================
# 9. Top 10 Software Skills by Company Size
# ============================================================

top_skills = (
    size_skill
    .groupby(
        "company_size",
        group_keys=False
    )
    .head(10)
)


top_skills_display = top_skills[
    [
        "company_size",
        "skill_fa",
        "job_count",
        "skill_ratio"
    ]
]


add_table_section(
    "Top 10 Software Skills by Company Size",
    top_skills_display
)


# ============================================================
# 10. Company Size × Seniority
# ============================================================

size_seniority = (
    df_jobs
    .groupby(
        [
            "company_size",
            "seniority_fa",
            "seniority_en"
        ]
    )
    .size()
    .reset_index(
        name="job_count"
    )
)


# تعداد کل آگهی‌های هر اندازه شرکت

size_totals = (
    df_jobs
    .groupby("company_size")
    .size()
    .reset_index(
        name="total_jobs"
    )
)


size_seniority = size_seniority.merge(
    size_totals,
    on="company_size",
    how="left"
)


# درصد

size_seniority["seniority_ratio"] = (
    size_seniority["job_count"]
    / size_seniority["total_jobs"]
)


# مرتب‌سازی

size_seniority = size_seniority.sort_values(
    [
        "company_size",
        "job_count"
    ],
    ascending=[
        True,
        False
    ]
)


size_seniority_display = size_seniority[
    [
        "company_size",
        "seniority_fa",
        "job_count",
        "seniority_ratio"
    ]
]


add_table_section(
    "Company Size × Seniority",
    size_seniority_display
)


# ============================================================
# ساخت HTML
# ============================================================

html = f"""
<!DOCTYPE html>

<html lang="fa" dir="rtl">

<head>

<meta charset="UTF-8">

<meta name="viewport"
      content="width=device-width, initial-scale=1.0">

<title>
JobVision - Company Analysis
</title>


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
            JobVision - Company Analysis
        </h1>

        <p>
            تحلیل اندازه شرکت، دسته شغلی، مهارت‌ها و سطح ارشدیت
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
# ذخیره فایل HTML
# ============================================================

output_file = Path(
    "company_analysis_report.html"
)


output_file.write_text(
    html,
    encoding="utf-8"
)


# ============================================================
# پیام نهایی
# ============================================================

print()
print("========================================")
print("گزارش HTML با موفقیت ساخته شد")
print("========================================")
print(
    f"فایل گزارش: {output_file.resolve()}"
)
print()