import sqlite3

conn = sqlite3.connect("employee_leave.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM employees")

print("EMPLOYEE DETAILS:")
for row in cursor.fetchall():
    print(row)

cursor.execute("SELECT * FROM leave_requests")

print("\nLEAVE REQUESTS:")
for row in cursor.fetchall():
    print(row)

conn.close()