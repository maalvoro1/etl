import sqlite3

conn = sqlite3.connect('retail.db')
c = conn.cursor()

# List tables
c.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = c.fetchall()
print("Tables:", tables)

# Check fact_ventas
c.execute("SELECT COUNT(*) FROM fact_ventas")
count = c.fetchone()[0]
print(f"Rows in fact_ventas: {count}")

# Sample data
c.execute("SELECT * FROM fact_ventas LIMIT 5")
rows = c.fetchall()
print("Sample rows:")
for row in rows:
    print(row)

conn.close()