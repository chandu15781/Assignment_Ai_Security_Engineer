import sqlite3
import requests


def get_books_from_api():
    url = "https://openlibrary.org/search.json?q=python+programming&limit=10"
    response = requests.get(url, timeout=15)
    data = response.json()

    books = []
    for item in data["docs"]:
        title = item.get("title", "Unknown")
        author = ", ".join(item.get("author_name", ["Unknown"]))
        year = item.get("first_publish_year", "N/A")
        books.append((title, author, year))

    return books


def save_books(books):
    conn = sqlite3.connect("books.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            author TEXT,
            year TEXT
        )
    """)

    cursor.execute("DELETE FROM books")

    cursor.executemany("INSERT INTO books (title, author, year) VALUES (?, ?, ?)", books)

    conn.commit()
    conn.close()


def show_books():
    conn = sqlite3.connect("books.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, author, year FROM books")
    rows = cursor.fetchall()
    conn.close()

    print("\nBooks stored in the database:\n")
    print(f"{'ID':<5}{'Title':<40}{'Author':<30}{'Year'}")
    print("-" * 80)
    for book_id, title, author, year in rows:
        print(f"{book_id:<5}{title[:38]:<40}{author[:28]:<30}{year}")


print("=" * 60)
print("Task 1: API Data Retrieval and Storage")
print("=" * 60)
print("Fetching books from the API...")
books = get_books_from_api()
print(f"Got {len(books)} books.")

save_books(books)
print("Books saved to books.db")

show_books()
