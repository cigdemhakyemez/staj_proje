import pyodbc

conn = pyodbc.connect(
    'DRIVER={ODBC Driver 17 for SQL Server};SERVER=(localdb)\\MSSQLLocalDB;Trusted_Connection=yes;',
    autocommit=True  # ← işte bu satır kritik!
)
cursor = conn.cursor()
cursor.execute("CREATE DATABASE egitim_db")
conn.close()

print("Veritabanı başarıyla oluşturuldu.")
