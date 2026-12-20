import pyodbc

connection = pyodbc.connect(
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=JobVisionDB;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

