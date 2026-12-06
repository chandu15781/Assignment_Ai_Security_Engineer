import csv
import sqlite3

print("=" * 60)
print("Task 3: CSV Data Import to a Database")
print("=" * 60)
conn = sqlite3.connect("users.db")
cursor = conn.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL
    )
""")

added = 0
skipped = 0

with open("users.csv", "r", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        name = row["name"].strip()
        email = row["email"].strip().lower()

        if name == "" or "@" not in email:
            print(f"Skipping invalid row: {name}, {email}")
            skipped += 1
            continue

        try:
            cursor.execute("INSERT INTO users (name, email) VALUES (?, ?)", (name, email))
            added += 1
        except sqlite3.IntegrityError:
            print(f"Skipping duplicate email: {email}")
            skipped += 1

conn.commit()
print(f"\nDone! {added} users added, {skipped} skipped.")

print("\nUsers in the database:\n")
cursor.execute("SELECT id, name, email FROM users")
for user_id, name, email in cursor.fetchall():
    print(f"{user_id:<4} {name:<20} {email}")

conn.close()
