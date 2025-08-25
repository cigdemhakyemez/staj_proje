import pyodbc

conn = pyodbc.connect(
    'DRIVER={ODBC Driver 17 for SQL Server};SERVER=(localdb)\\MSSQLLocalDB;Trusted_Connection=yes;',
    autocommit=True
)
cursor = conn.cursor()

cursor.execute("""
USE egitim_db;
CREATE USER [cigdem\\cigde] FOR LOGIN [cigdem\\cigde];
ALTER ROLE db_owner ADD MEMBER [cigdem\\cigde];
""")

conn.close()
print("Kullanıcıya egitim_db üzerinde tam yetki verildi.")
