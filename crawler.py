import pyodbc
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
import json
from datetime import datetime
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import requests





connection = pyodbc.connect(
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=JobVisionDB;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

def save_company(conn, company):
    if not company:
        return

    cursor = conn.cursor()

    company_id = company.get("id")

    name = company.get("name") or {}
    name_fa = name.get("titleFa")
    name_en = name.get("titleEn")

    establishment_year = company.get("establishmentYear")

    size = company.get("size") or {}
    size_en = size.get("titleEn")

    company_score = company.get("companyScore")

    if isinstance(company_score, dict):
        score = company_score.get("totalScore")
    else:
        score = company_score
    
    
    is_governmental = company.get("isGovernmentalCompany")

    cursor.execute("""
        IF NOT EXISTS (
            SELECT 1
            FROM Company
            WHERE company_id = ?
        )
        INSERT INTO Company (
            company_id,
            name_fa,
            name_en,
            establishment_year,
            size,
            score,
            is_govermental
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """,
        company_id,
        company_id,
        name_fa,
        name_en,
        establishment_year,
        size_en,
        score,
        is_governmental
    )

    




def save_job_category(conn, categories):
    if not categories:
        return

    category = categories[0]

    category_id = category.get("id")
    category_fa = category.get("titleFa")
    category_en = category.get("titleEn")

    cursor = conn.cursor()

    cursor.execute("""
        IF NOT EXISTS (
            SELECT 1
            FROM JobCategory
            WHERE category_id = ?
        )
        INSERT INTO JobCategory (
            category_id,
            category_fa,
            category_en
        )
        VALUES (?, ?, ?)
    """,
        category_id,
        category_id,
        category_fa,
        category_en
    )

    

def save_work_type(conn, work_type):
    if not work_type:
        return

    work_type_id = work_type.get("id")
    name_fa = work_type.get("titleFa")
    name_en = work_type.get("titleEn")

    cursor = conn.cursor()

    cursor.execute("""
        IF NOT EXISTS (
            SELECT 1
            FROM WorkType
            WHERE work_type_id = ?
        )
        INSERT INTO WorkType (
            work_type_id,
            name_fa,
            name_en
        )
        VALUES (?, ?, ?)
    """,
        work_type_id,
        work_type_id,
        name_fa,
        name_en
    )

    

def save_seniority_level(conn, seniority_level):
    if not seniority_level:
        return

    seniority_level_id = seniority_level.get("id")
    name_fa = seniority_level.get("titleFa")
    name_en = seniority_level.get("titleEn")

    cursor = conn.cursor()

    cursor.execute("""
        IF NOT EXISTS (
            SELECT 1
            FROM SeniorityLevel
            WHERE seniority_level_id = ?
        )
        INSERT INTO SeniorityLevel (
            seniority_level_id,
            name_fa,
            name_en
        )
        VALUES (?, ?, ?)
    """,
        seniority_level_id,
        seniority_level_id,
        name_fa,
        name_en
    )

    


def save_job(conn, job_data, url):
    if not job_data:
        return

    job_id = job_data.get("id")
    title = job_data.get("title")
    is_persian = job_data.get("isPersian")

    company = job_data.get("company") or {}
    company_id = company.get("id")

    location = job_data.get("location") or {}
    city_info = location.get("city") or {}
    city = city_info.get("titleFa")

    categories = job_data.get("jobCategories") or []
    category_id = categories[0].get("id") if categories else None

    work_type = job_data.get("workType") or {}
    work_type_id = work_type.get("id")

    seniority = job_data.get("seniorityLevel") or {}
    seniority_level_id = seniority.get("id")

    salary = job_data.get("salary")

    if isinstance(salary, dict):
        salary_min = salary.get("min")
        salary_max = salary.get("max")
    else:
        salary_min = None
        salary_max = None

    required_experience_year = job_data.get(
        "requiredRelatedExperienceYears"
    )

    required_age_min = job_data.get("requiredAgeMin")
    required_age_max = job_data.get("requiredAgeMax")

    is_internship = job_data.get("isInternship")
    is_remote = job_data.get("isRemote")

    first_activation = job_data.get("firstActivationTime") or {}
    first_activation_time = first_activation.get("date")

    activation = job_data.get("activationTime") or {}
    activation_time = activation.get("date")

    expire = job_data.get("expireTime") or {}
    expire_time = expire.get("date")

    is_expired = job_data.get("isExpired")

    first_seen = datetime.now()

    cursor = conn.cursor()

    cursor.execute("""
        IF NOT EXISTS (
            SELECT 1
            FROM Job
            WHERE job_id = ?
        )
        INSERT INTO Job (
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
            first_activation_time,
            activation_time,
            expire_time,
            is_expired
        )
        VALUES (
            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
        )
    """,
        job_id,
        job_id,
        first_seen,
        title,
        url,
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
        first_activation_time,
        activation_time,
        expire_time,
        is_expired
    )

    

def job_exists(conn, job_id):
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 1
        FROM Job
        WHERE job_id = ?
    """, job_id)

    return cursor.fetchone() is not None

def save_job_skills(conn, job_id, software_requirements, language_requirements):
    cursor = conn.cursor()

    # Software requirements
    for item in software_requirements or []:

        software = item.get("software") or {}
        skill = item.get("skill") or {}

        skill_id = software.get("id")
        skill_fa = software.get("titleFa")
        skill_en = software.get("titleEn")

        level_id = skill.get("id")
        level_fa = skill.get("titleFa")
        level_en = skill.get("titleEn")

        cursor.execute("""
            IF NOT EXISTS (
                SELECT 1
                FROM JobSkills
                WHERE job_id = ?
                  AND requirement_type = ?
                  AND skill_id = ?
                  AND level_id = ?
            )
            INSERT INTO JobSkills (
                job_id,
                requirement_type,
                skill_id,
                skill_fa,
                skill_en,
                level_id,
                level_fa,
                level_en
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
            job_id,
            "Software",
            skill_id,
            level_id,

            job_id,
            "Software",
            skill_id,
            skill_fa,
            skill_en,
            level_id,
            level_fa,
            level_en
        )

    # Language requirements
    for item in language_requirements or []:

        language = item.get("language") or {}
        skill = item.get("skill") or {}

        skill_id = language.get("id")
        skill_fa = language.get("titleFa")
        skill_en = language.get("titleEn")

        level_id = skill.get("id")
        level_fa = skill.get("titleFa")
        level_en = skill.get("titleEn")

        cursor.execute("""
            IF NOT EXISTS (
                SELECT 1
                FROM JobSkills
                WHERE job_id = ?
                  AND requirement_type = ?
                  AND skill_id = ?
                  AND level_id = ?
            )
            INSERT INTO JobSkills (
                job_id,
                requirement_type,
                skill_id,
                skill_fa,
                skill_en,
                level_id,
                level_fa,
                level_en
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
            job_id,
            "Language",
            skill_id,
            level_id,

            job_id,
            "Language",
            skill_id,
            skill_fa,
            skill_en,
            level_id,
            level_fa,
            level_en
        )

    

def save_job_academic_requirement(conn, job_id, academic_requirements):
    if not academic_requirements:
        return

    cursor = conn.cursor()

    for item in academic_requirements:

        academic_field = item.get("academicField") or {}
        degree_level = item.get("degreeLevel") or {}

        field_id = academic_field.get("id")
        field_fa = academic_field.get("titleFa")
        field_en = academic_field.get("titleEn")

        degree_id = degree_level.get("id")
        degree_fa = degree_level.get("titleFa")
        degree_en = degree_level.get("titleEn")

        cursor.execute("""
            IF NOT EXISTS (
                SELECT 1
                FROM JobAcademicRequirement
                WHERE job_id = ?
                  AND field_id = ?
                  AND degree_id = ?
            )
            INSERT INTO JobAcademicRequirement (
                job_id,
                field_id,
                field_fa,
                field_en,
                degree_id,
                degree_fa,
                degree_en
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
            job_id,
            field_id,
            degree_id,

            job_id,
            field_id,
            field_fa,
            field_en,
            degree_id,
            degree_fa,
            degree_en
        )

    




service = Service(r"C:\Users\Arian\Desktop\project\chromedriver.exe")

options = Options()


prefs = {
    "profile.managed_default_content_settings.images": 2
}

options.add_experimental_option("prefs", prefs)
options.add_argument("--headless=new")
options.add_argument("--disable-extensions")
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")

driver = webdriver.Chrome(
    service=service,
    options=options
)
session = requests.Session()

session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/156.0.0.0 Safari/537.36"
})
#"https://jobvision.ir/jobs/category/developer"
category_urls = [
    "https://jobvision.ir/jobs/category/software-qa",
    "https://jobvision.ir/jobs/category/network",
    "https://jobvision.ir/jobs/category/data-science"
]


for category_url in category_urls:

    page = 1

    while True:

        # ساخت URL صفحه
        if page == 1:
            page_url = category_url
        else:
            page_url = category_url + f"?page={page}"

        print("\n==============================")
        print("Category:", category_url)
        print("Page:", page)
        print("==============================")

        # رفتن به صفحه
        driver.get(page_url)

        # پیدا کردن آگهی‌ها
        jobs = driver.find_elements(
            By.CSS_SELECTOR,
            "div.job-card-title"
        )

        print("تعداد آگهی‌ها:", len(jobs))

        # اگر آگهی‌ای نبود، یعنی صفحات این کتگوری تمام شده
        if len(jobs) == 0:
            print("این کتگوری تمام شد.")
            break

        # پیدا کردن لینک آگهی‌ها
        job_urls = []

        for job in jobs:

            link = job.find_element(
                By.XPATH,
                "../../../.."
            )

            url = link.get_attribute("href")

            job_urls.append(url)

        print("تعداد لینک‌ها:", len(job_urls))

        # رفتن به تک تک آگهی‌های این صفحه
        for url in job_urls:

            print("\n-------------------------")
            print("URL:", url)

            # گرفتن job_id از URL
            job_id = int(url.split("/jobs/")[1].split("/")[0])


            # بررسی اینکه قبلاً ذخیره شده یا نه
            if job_exists(connection, job_id):
                print("این آگهی قبلاً ذخیره شده. رد شد.")
                continue

            print("Crawling:", job_id)

            # دریافت صفحه جزئیات با requests
            response = session.get(
                url,
                timeout=20
            )

            print("Status:", response.status_code)

            if response.status_code != 200:
                print("خطا در دریافت آگهی")
                continue

            if "ng-state" not in response.text:
                print("ng-state پیدا نشد")
                continue

            # استخراج ng-state
            start = response.text.find('<script id="ng-state"')

            start = response.text.find(">", start) + 1
            end = response.text.find("</script>", start)

            ng_state_text = response.text[start:end]

            # تبدیل JSON به Python dictionary
            data = json.loads(ng_state_text)

            # پیدا کردن اطلاعات آگهی
            detail_key = next(
                k for k in data
                if "/JobPost/Detail?jobPostId=" in k
            )

            job_data = data[detail_key]

            print("Job ID:", job_data.get("id"))
            print("Title:", job_data.get("title"))

            # -----------------------------
            # ذخیره اطلاعات
            # -----------------------------

            save_company(
                connection,
                job_data.get("company")
            )

            save_job_category(
                connection,
                job_data.get("jobCategories")
            )

            save_work_type(
                connection,
                job_data.get("workType")
            )

            save_seniority_level(
                connection,
                job_data.get("seniorityLevel")
            )

            save_job(
                connection,
                job_data,
                url
            )

            save_job_skills(
                connection,
                job_data.get("id"),
                job_data.get("softwareRequirements"),
                job_data.get("languageRequirements")
            )

            save_job_academic_requirement(
                connection,
                job_data.get("id"),
                job_data.get("academicRequirements")
            )

            connection.commit()

        # بعد از تمام شدن آگهی‌های این صفحه
        page += 1


# بستن مرورگر
input("\nPress Enter to close...")

driver.quit()