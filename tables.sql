--CREATE DATABASE JobVisionDB;
--GO
--create Table Company(
--   company_id INT PRIMARY KEY,
--   name_fa NVARCHAR(255),
--   name_en NVARCHAR(255),
--   establishment_year SMALLINT,
--   size NVARCHAR(100),
--   type NVARCHAR(100),
--   score DECIMAL(3,2),
--   is_govermental BIT
--   );

--create table JobCategory(
--  category_id INT primary key,
--  category_fa nvarchar(255),
--  category_en nvarchar(255)
--  );

--CREATE TABLE WorkType (
--    work_type_id INT PRIMARY KEY,
--    name_fa NVARCHAR(100),
--    name_en NVARCHAR(100)
--);

--CREATE TABLE SeniorityLevel (
--    seniority_level_id INT PRIMARY KEY,
--    name_fa NVARCHAR(100),
--    name_en NVARCHAR(100)
--);


--CREATE TABLE Job (
--    job_id INT PRIMARY KEY,
--    first_seen DATETIME2,
--    title NVARCHAR(500),
--    link NVARCHAR(1000),
--    is_persian BIT,

--    company_id INT,
--    city NVARCHAR(100),

--    category_id INT,
--    work_type_id INT,
--    seniority_level_id INT,

--    salary_min DECIMAL(10,2),
--    salary_max DECIMAL(10,2),

--    required_experience_year DECIMAL(4,1),
--    required_age_min INT,
--    required_age_max INT,

--    is_internship BIT,
--    is_remote BIT,

--    first_activation_time DATETIME2,
--    activation_time DATETIME2,
--    expire_time DATETIME2,
--    is_expired BIT,

--    FOREIGN KEY (company_id) REFERENCES Company(company_id),
--    FOREIGN KEY (category_id) REFERENCES JobCategory(category_id),
--    FOREIGN KEY (work_type_id) REFERENCES WorkType(work_type_id),
--    FOREIGN KEY (seniority_level_id) REFERENCES SeniorityLevel(seniority_level_id)
--);

--CREATE TABLE JobSkills (
--    id INT IDENTITY(1,1) PRIMARY KEY,

--    job_id INT,

--    requirement_type NVARCHAR(50),

--    skill_id INT,
--    skill_fa NVARCHAR(255),
--    skill_en NVARCHAR(255),

--    level_id INT,
--    level_fa NVARCHAR(255),
--    level_en NVARCHAR(255),

--    FOREIGN KEY (job_id) REFERENCES Job(job_id)
--);
--CREATE TABLE JobAcademicRequirement (
--    id INT IDENTITY(1,1) PRIMARY KEY,

--    job_id INT,

--    field_id INT,
--    field_fa NVARCHAR(255),
--    field_en NVARCHAR(255),

--    degree_id INT,
--    degree_fa NVARCHAR(255),
--    degree_en NVARCHAR(255),

--    FOREIGN KEY (job_id) REFERENCES Job(job_id)
--);

