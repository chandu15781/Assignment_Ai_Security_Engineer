import sqlite3

conn = sqlite3.connect("library.db")
conn.execute("PRAGMA foreign_keys = ON")
cur = conn.cursor()

print("=" * 60)
print("Task 5: Most Complex Database Code - Library System")
print("=" * 60)

cur.executescript("""
DROP VIEW IF EXISTS member_summary;
DROP TABLE IF EXISTS loans;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS authors;
DROP TABLE IF EXISTS members;

CREATE TABLE authors (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE books (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    author_id INTEGER NOT NULL REFERENCES authors(id),
    year INTEGER CHECK (year > 1400),
    copies_available INTEGER NOT NULL DEFAULT 1 CHECK (copies_available >= 0)
);

CREATE TABLE members (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);

CREATE TABLE loans (
    id INTEGER PRIMARY KEY,
    book_id INTEGER NOT NULL REFERENCES books(id),
    member_id INTEGER NOT NULL REFERENCES members(id),
    loan_date TEXT NOT NULL,
    due_date TEXT NOT NULL,
    return_date TEXT
);

CREATE INDEX idx_loans_member ON loans(member_id);
CREATE INDEX idx_loans_book ON loans(book_id);

CREATE TRIGGER borrow_book AFTER INSERT ON loans
BEGIN
    UPDATE books SET copies_available = copies_available - 1 WHERE id = NEW.book_id;
END;

CREATE TRIGGER return_book AFTER UPDATE OF return_date ON loans
WHEN OLD.return_date IS NULL AND NEW.return_date IS NOT NULL
BEGIN
    UPDATE books SET copies_available = copies_available + 1 WHERE id = NEW.book_id;
END;

CREATE VIEW member_summary AS
SELECT m.name,
       COUNT(l.id) AS total_loans,
       SUM(CASE WHEN l.return_date IS NULL THEN 1 ELSE 0 END) AS still_borrowed,
       SUM(CASE WHEN l.return_date IS NULL AND l.due_date < '2026-12-06' THEN 1 ELSE 0 END) AS overdue
FROM members m
LEFT JOIN loans l ON l.member_id = m.id
GROUP BY m.id;
""")

cur.executemany("INSERT INTO authors (name) VALUES (?)",
                [("Mark Lutz",), ("Al Sweigart",), ("Eric Matthes",)])

cur.executemany("INSERT INTO books (title, author_id, year, copies_available) VALUES (?, ?, ?, ?)", [
    ("Learning Python", 1, 1999, 2),
    ("Automate the Boring Stuff", 2, 2015, 3),
    ("Python Crash Course", 3, 2015, 1),
    ("Invent Your Own Games", 2, 2008, 1),
])

cur.executemany("INSERT INTO members (name, email) VALUES (?, ?)", [
    ("Ravi Kumar", "ravi@example.com"),
    ("Priya Sharma", "priya@example.com"),
    ("John Doe", "john@example.com"),
])

cur.executemany("INSERT INTO loans (book_id, member_id, loan_date, due_date) VALUES (?, ?, ?, ?)", [
    (1, 1, "2026-11-01", "2026-11-15"),
    (2, 1, "2026-11-20", "2026-12-04"),
    (3, 2, "2026-11-25", "2026-12-09"),
    (2, 3, "2026-11-10", "2026-11-24"),
])
cur.execute("UPDATE loans SET return_date = '2026-11-22' WHERE id = 4")
conn.commit()


def borrow(book_id, member_id):
    try:
        with conn:
            conn.execute(
                "INSERT INTO loans (book_id, member_id, loan_date, due_date) "
                "VALUES (?, ?, date('now'), date('now', '+14 days'))",
                (book_id, member_id),
            )
        print(f"Member {member_id} borrowed book {book_id}")
    except sqlite3.IntegrityError:
        print(f"Book {book_id} has no copies left - borrow cancelled (rolled back)")


print("\n1. Books with author and availability (JOIN):")
for row in cur.execute("""
    SELECT b.title, a.name, b.year, b.copies_available
    FROM books b JOIN authors a ON a.id = b.author_id
    ORDER BY b.year
"""):
    print(f"   {row[0]:<28}{row[1]:<14}{row[2]:<6}copies left: {row[3]}")

print("\n2. Member summary (VIEW with GROUP BY):")
for row in cur.execute("SELECT * FROM member_summary"):
    print(f"   {row[0]:<14}loans: {row[1]}  borrowed now: {row[2]}  overdue: {row[3]}")

print("\n3. Most borrowed author (subquery + ranking):")
for row in cur.execute("""
    SELECT name, times_borrowed,
           RANK() OVER (ORDER BY times_borrowed DESC) AS rank
    FROM (
        SELECT a.name, COUNT(l.id) AS times_borrowed
        FROM authors a
        JOIN books b ON b.author_id = a.id
        LEFT JOIN loans l ON l.book_id = b.id
        GROUP BY a.id
    )
"""):
    print(f"   #{row[2]} {row[0]:<14}borrowed {row[1]} time(s)")

print("\n4. Transactions + triggers:")
borrow(4, 3)
borrow(4, 1)

print("\n5. Copies left after borrowing:")
for title, copies in cur.execute("SELECT title, copies_available FROM books"):
    print(f"   {title:<28}{copies}")

conn.close()
