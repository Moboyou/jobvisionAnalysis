import pandas as pd
from sql_connection import connection
import matplotlib.pyplot as plt
import base64
from io import BytesIO


# ============================================================
# تنظیمات گزارش
# ============================================================

REPORT_FILE = "market_analysis_report.html"

sections = []


# ============================================================
# توابع ساخت گزارش
# ============================================================

def add_section(title, content):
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
    اضافه کردن جدول به گزارش
    """

    html_table = dataframe_to_html(
        df,
        columns=columns
    )

    add_section(
        title,
        html_table
    )


def add_text_section(title, text):
    """
    اضافه کردن متن به گزارش
    """

    add_section(
        title,
        f'<div class="text-result">{text}</div>'
    )


def dataframe_to_html_limited(df, columns=None, index=False, max_rows=None):
    """
    تبدیل DataFrame به HTML با امکان محدود کردن تعداد سطرها
    """

    if columns is not None:
        df = df[columns].copy()

    if max_rows is not None:
        df = df.head(max_rows)

    return df.to_html(
        index=index,
        classes="data-table",
        border=0,
        justify="center"
    )


# ============================================================
# 1. توزیع آگهی‌ها بر اساس دسته شغلی
# ============================================================

query_count = """
SELECT
    category_id,
    COUNT(*) AS job_count
FROM Job
GROUP BY category_id
ORDER BY job_count DESC;
"""

df_count = pd.read_sql(
    query_count,
    connection
)


# اطلاعات دسته‌های شغلی

query_category = """
SELECT
    category_id,
    category_fa,
    category_en
FROM JobCategory;
"""

df_category = pd.read_sql(
    query_category,
    connection
)


# وصل کردن تعداد آگهی‌ها به نام دسته شغلی

df = df_count.merge(
    df_category,
    on="category_id"
)


# مرتب‌سازی

df = df.sort_values(
    "job_count",
    ascending=False
).reset_index(drop=True)


# درصد از کل آگهی‌ها

total_jobs = df["job_count"].sum()

df["percentage"] = (
    df["job_count"]
    / total_jobs
    * 100
)

df["percentage"] = df["percentage"].round(2)


# ------------------------------------------------------------
# جدول توزیع دسته‌ها
# ------------------------------------------------------------

category_display = df[
    [
        "category_fa",
        "category_en",
        "job_count",
        "percentage"
    ]
].copy()

category_display.columns = [
    "دسته شغلی",
    "Job Category",
    "تعداد آگهی",
    "درصد از کل آگهی‌ها"
]


add_table_section(
    "1. توزیع آگهی‌ها بر اساس دسته شغلی",
    category_display
)


# ------------------------------------------------------------
# نمودار دسته‌های شغلی
# ------------------------------------------------------------

plt.figure(
    figsize=(12, 6)
)

plt.bar(
    df["category_en"],
    df["job_count"]
)

plt.xlabel(
    "Job Category"
)

plt.ylabel(
    "Number of Job Postings"
)

plt.title(
    "Distribution of Job Postings by Category"
)

plt.xticks(
    rotation=45,
    ha="right"
)

plt.tight_layout()


# تبدیل نمودار به تصویر داخل HTML

image_buffer = BytesIO()

plt.savefig(
    image_buffer,
    format="png",
    dpi=180,
    bbox_inches="tight"
)

plt.close()

image_buffer.seek(0)

image_base64 = base64.b64encode(
    image_buffer.read()
).decode("utf-8")


chart_html = f"""
<div class="chart-container">

    <img
        src="data:image/png;base64,{image_base64}"
        class="chart"
        alt="Distribution of Job Postings by Category"
    >

</div>
"""


add_section(
    "نمودار توزیع آگهی‌ها بر اساس دسته شغلی",
    chart_html
)


# ============================================================
# 2. توزیع آگهی بر اساس شهر و دسته شغلی
# ============================================================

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


# ------------------------------------------------------------
# جدول کامل شهر × دسته
# ------------------------------------------------------------

city_category_display = df_city_category[
    [
        "city",
        "category_fa",
        "category_en",
        "job_count"
    ]
].copy()

city_category_display.columns = [
    "شهر",
    "دسته شغلی",
    "Job Category",
    "تعداد آگهی"
]


add_table_section(
    "2. تعداد آگهی‌ها بر اساس شهر و دسته شغلی",
    city_category_display
)


# ------------------------------------------------------------
# 3 شهر دارای بیشترین آگهی برای هر دسته
# ------------------------------------------------------------

for category in df_city_category["category_en"].unique():

    category_data = df_city_category[
        df_city_category["category_en"] == category
    ].copy()

    category_data = category_data.sort_values(
        "job_count",
        ascending=False
    ).head(3)

    category_display = category_data[
        [
            "city",
            "job_count"
        ]
    ].copy()

    category_display.columns = [
        "شهر",
        "تعداد آگهی"
    ]

    add_table_section(
        f"3. سه شهر دارای بیشترین آگهی — {category}",
        category_display
    )


# ============================================================
# 3. ویژگی‌های آگهی‌های شغلی
# ============================================================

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


# ------------------------------------------------------------
# خلاصه ویژگی‌های آگهی
# ------------------------------------------------------------

features_summary = pd.DataFrame({
    "شاخص": [
        "تعداد کل آگهی‌ها",
        "آگهی‌های Remote",
        "آگهی‌های Internship",
        "آگهی‌های دارای حداقل حقوق",
        "آگهی‌های دارای حداکثر حقوق"
    ],

    "مقدار": [
        len(df_features),

        df_features["is_remote"]
        .fillna(False)
        .sum(),

        df_features["is_internship"]
        .fillna(False)
        .sum(),

        df_features["salary_min"]
        .notna()
        .sum(),

        df_features["salary_max"]
        .notna()
        .sum()
    ]
})


add_table_section(
    "4. ویژگی‌های کلی آگهی‌های شغلی",
    features_summary
)


# ============================================================
# اضافه کردن اطلاعات دسته شغلی
# ============================================================

df_features = df_features.merge(
    df_category,
    on="category_id"
)


# ============================================================
# 4. اطلاعات Seniority
# ============================================================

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


# ============================================================
# 5. Seniority × Category
# ============================================================

seniority_count = df_features.groupby(
    [
        "category_en",
        "name_en"
    ]
).size().reset_index(
    name="job_count"
)


# تعداد کل آگهی‌های هر دسته

category_total = df_features.groupby(
    "category_en"
).size().reset_index(
    name="category_total"
)


# اضافه کردن تعداد کل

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

seniority_count["percentage"] = (
    seniority_count["percentage"].round(2)
)


seniority_count = seniority_count.sort_values(
    [
        "category_en",
        "job_count"
    ],
    ascending=[
        True,
        False
    ]
)


seniority_display = seniority_count[
    [
        "category_en",
        "name_en",
        "job_count",
        "percentage"
    ]
].copy()

seniority_display.columns = [
    "دسته شغلی",
    "سطح شغلی",
    "تعداد آگهی",
    "درصد در دسته"
]


add_table_section(
    "5. Seniority بر اساس دسته شغلی",
    seniority_display
)


# ============================================================
# 6. Remote × Category
# ============================================================

remote_count = df_features.groupby(
    [
        "category_en",
        "is_remote"
    ]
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

remote_count["percentage"] = (
    remote_count["percentage"].round(2)
)


remote_count = remote_count.sort_values(
    [
        "category_en",
        "is_remote"
    ],
    ascending=[
        True,
        False
    ]
)


# تبدیل True / False به فارسی

remote_display = remote_count.copy()

remote_display["is_remote"] = (
    remote_display["is_remote"]
    .map({
        True: "Remote",
        False: "حضوری"
    })
)


remote_display = remote_display[
    [
        "category_en",
        "is_remote",
        "job_count",
        "percentage"
    ]
]

remote_display.columns = [
    "دسته شغلی",
    "نوع کار",
    "تعداد آگهی",
    "درصد در دسته"
]


add_table_section(
    "6. وضعیت Remote بر اساس دسته",
    remote_display
)


# ============================================================
# 7. Internship × Category
# ============================================================

internship_count = df_features.groupby(
    [
        "category_en",
        "is_internship"
    ]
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

internship_count["percentage"] = (
    internship_count["percentage"].round(2)
)


internship_count = internship_count.sort_values(
    [
        "category_en",
        "is_internship"
    ],
    ascending=[
        True,
        False
    ]
)


# تبدیل True / False

internship_display = internship_count.copy()

internship_display["is_internship"] = (
    internship_display["is_internship"]
    .map({
        True: "Internship",
        False: "غیر Internship"
    })
)


internship_display = internship_display[
    [
        "category_en",
        "is_internship",
        "job_count",
        "percentage"
    ]
]

internship_display.columns = [
    "دسته شغلی",
    "نوع آگهی",
    "تعداد آگهی",
    "درصد در دسته"
]


add_table_section(
    "7. وضعیت Internship بر اساس دسته",
    internship_display
)


# ============================================================
# 8. Salary × Category
# ============================================================

salary_data = df_features[
    df_features["salary_min"].notna()
    | df_features["salary_max"].notna()
].copy()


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


# تعداد کل آگهی‌ها

salary_summary = salary_summary.merge(
    category_total,
    on="category_en"
)


# درصد آگهی‌های دارای اطلاعات حقوق

salary_summary["salary_data_percentage"] = (
    salary_summary["salary_job_count"]
    / salary_summary["category_total"]
    * 100
)


salary_summary[
    [
        "average_min_salary",
        "median_min_salary",
        "average_max_salary",
        "median_max_salary"
    ]
] = salary_summary[
    [
        "average_min_salary",
        "median_min_salary",
        "average_max_salary",
        "median_max_salary"
    ]
].round(2)


salary_summary["salary_data_percentage"] = (
    salary_summary["salary_data_percentage"]
    .round(2)
)


salary_summary = salary_summary.sort_values(
    "salary_job_count",
    ascending=False
)


salary_display = salary_summary[
    [
        "category_en",
        "salary_job_count",
        "category_total",
        "salary_data_percentage",
        "average_min_salary",
        "median_min_salary",
        "average_max_salary",
        "median_max_salary"
    ]
].copy()


salary_display.columns = [
    "دسته شغلی",
    "آگهی‌های دارای اطلاعات حقوق",
    "کل آگهی‌های دسته",
    "درصد دارای اطلاعات حقوق",
    "میانگین حداقل حقوق",
    "میانه حداقل حقوق",
    "میانگین حداکثر حقوق",
    "میانه حداکثر حقوق"
]


add_table_section(
    "8. وضعیت حقوق بر اساس دسته شغلی",
    salary_display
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

<title>
JobVision - Job Category Analysis
</title>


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


.chart-container {

    width: 100%;

    text-align: center;

    padding: 10px;
}


.chart {

    max-width: 100%;

    height: auto;

    border-radius: 8px;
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


    .chart {

        max-width: 90%;
    }

}

</style>

</head>


<body>

<div class="container">


<div class="header">

    <h1>
        گزارش تحلیل دسته‌های شغلی
    </h1>

    <p>
        JobVision — Job Category Analysis
    </p>

</div>

"""


# ============================================================
# اضافه کردن تمام بخش‌ها
# ============================================================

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
# ذخیره گزارش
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