#!/usr/bin/env python
# coding: utf-8

# #  Library Management System
# 
# ## System Description
# This notebook models a **Library Management System** using Object-Oriented Programming in Python.
# 
# ### Class Structure
# 
# | Class | Type | Inherits From | Description |
# |-------|------|---------------|-------------|
# | `LibraryItem` | Parent | — | Base class: id, title, year |
# | `Book` | Child | `LibraryItem` | Adds author, genre, copies, availability |
# | `Member` | Child | `LibraryItem` | Adds email, borrowed books list |
# 
# ### OOP Concepts Demonstrated
# - **Inheritance** – `Book` and `Member` extend `LibraryItem`
# - **Encapsulation** – private attributes (`__copies`, `__email`) with getters/setters
# - **Data Validation** – all setters reject invalid input
# - **File I/O** – data saved/loaded from `library_data.txt`
# 

# In[1]:


import os
import datetime

DATA_FILE = "library_data.txt"


# ## 1. Parent Class – `LibraryItem`

# In[2]:


class LibraryItem:
    """Base class for any item tracked by the library."""

    def __init__(self, item_id: str, title: str, year: int):
        self._item_id = item_id          # protected
        self._title   = title            # protected
        self.__year   = year             # private (name-mangled)
        self._validate_year(year)

    # ── Helpers ──────────────────────────────────────────────────────────────
    def _validate_year(self, value):
        current = datetime.date.today().year
        if not (1000 <= value <= current):
            raise ValueError(f"Year must be between 1000 and {current}.")

    # ── Properties ───────────────────────────────────────────────────────────
    @property
    def item_id(self):
        return self._item_id

    @property
    def title(self):
        return self._title

    @title.setter
    def title(self, value: str):
        if not str(value).strip():
            raise ValueError("Title cannot be empty.")
        self._title = value.strip()

    @property
    def year(self):
        return self.__year

    @year.setter
    def year(self, value: int):
        self._validate_year(value)
        self.__year = value

    # ── Interface ─────────────────────────────────────────────────────────────
    def display(self):
        raise NotImplementedError

    def to_record(self) -> str:
        raise NotImplementedError

    @staticmethod
    def from_record(line: str):
        raise NotImplementedError


# ## 2. Child Class – `Book`

# In[3]:


class Book(LibraryItem):
    """A physical book held in the library."""

    PREFIX = "BOOK"

    def __init__(self, item_id: str, title: str, year: int,
                 author: str, genre: str, copies: int = 1,
                 copies_available: int = None):
        super().__init__(item_id, title, year)
        self.author = author
        self.genre  = genre
        self.__copies           = 0   # private
        self.__copies_available = 0   # private
        self.copies = copies
        self.__copies_available = copies if copies_available is None else copies_available

    # ── Copies property ──────────────────────────────────────────────────────
    @property
    def copies(self):
        return self.__copies

    @copies.setter
    def copies(self, value: int):
        if not isinstance(value, int) or value < 0:
            raise ValueError("Copies must be a non-negative integer.")
        self.__copies = value
        self.__copies_available = value  # reset availability on bulk update

    @property
    def copies_available(self):
        return self.__copies_available

    # ── Borrow / Return ───────────────────────────────────────────────────────
    def borrow(self):
        if self.__copies_available < 1:
            raise RuntimeError(f"No copies of '{self._title}' available.")
        self.__copies_available -= 1

    def return_copy(self):
        if self.__copies_available >= self.__copies:
            raise RuntimeError("All copies are already in the library.")
        self.__copies_available += 1

    # ── Display ───────────────────────────────────────────────────────────────
    def display(self):
        status = " Available" if self.__copies_available > 0 else " All borrowed"
        print(f"  [{self._item_id}] '" + self._title + "' ({self.year})")
        print(f"      Author: {self.author} | Genre: {self.genre}")
        print(f"      Copies: {self.__copies_available}/{self.__copies}  {status}")

    # ── Serialization ─────────────────────────────────────────────────────────
    def to_record(self) -> str:
        return "|".join([
            self.PREFIX,
            self._item_id,
            self._title,
            str(self.year),
            self.author,
            self.genre,
            str(self.__copies),
            str(self.__copies_available),
        ])

    @staticmethod
    def from_record(line: str):
        parts = line.strip().split("|")
        if len(parts) != 8 or parts[0] != Book.PREFIX:
            raise ValueError("Invalid Book record.")
        _, item_id, title, year, author, genre, copies, avail = parts
        return Book(item_id, title, int(year), author, genre,
                    int(copies), int(avail))


# ## 3. Child Class – `Member`

# In[4]:


class Member(LibraryItem):
    """A registered library member."""

    PREFIX = "MEMBER"

    def __init__(self, item_id: str, name: str, join_year: int, email: str):
        super().__init__(item_id, name, join_year)
        self.__email        = ""        # private
        self.__borrowed     = []        # private: list of book IDs
        self.email          = email

    # ── Email property ────────────────────────────────────────────────────────
    @property
    def email(self):
        return self.__email

    @email.setter
    def email(self, value: str):
        if "@" not in value or "." not in value.split("@")[-1]:
            raise ValueError("Invalid email address.")
        self.__email = value.strip().lower()

    @property
    def name(self):
        return self._title        # title field reused as name

    @property
    def borrowed(self):
        return list(self.__borrowed)  # return copy to protect internal list

    # ── Borrow / Return ───────────────────────────────────────────────────────
    def borrow_book(self, book_id: str):
        if book_id in self.__borrowed:
            raise RuntimeError("Member already has this book borrowed.")
        if len(self.__borrowed) >= 5:
            raise RuntimeError("Borrow limit (5 books) reached.")
        self.__borrowed.append(book_id)

    def return_book(self, book_id: str):
        if book_id not in self.__borrowed:
            raise RuntimeError("This book is not in the member's borrowed list.")
        self.__borrowed.remove(book_id)

    # ── Display ───────────────────────────────────────────────────────────────
    def display(self):
        borrowed_str = ", ".join(self.__borrowed) if self.__borrowed else "None"
        print(f"  [{self._item_id}] {self._title}  (joined {self.year})")
        print(f"      Email: {self.__email}")
        print(f"      Borrowed: {borrowed_str}")

    # ── Serialization ─────────────────────────────────────────────────────────
    def to_record(self) -> str:
        return "|".join([
            self.PREFIX,
            self._item_id,
            self._title,
            str(self.year),
            self.__email,
            ",".join(self.__borrowed),
        ])

    @staticmethod
    def from_record(line: str):
        parts = line.strip().split("|")
        if len(parts) != 6 or parts[0] != Member.PREFIX:
            raise ValueError("Invalid Member record.")
        _, item_id, name, year, email, borrowed_raw = parts
        m = Member(item_id, name, int(year), email)
        if borrowed_raw:
            for bid in borrowed_raw.split(","):
                m._Member__borrowed.append(bid)   # restore list directly
        return m


# ## 4. `Library` – Manager Class

# In[5]:


class Library:
    """Manages books and members; handles file persistence."""

    def __init__(self, data_file: str = DATA_FILE):
        self.__data_file = data_file
        self.__books   = {}   # id -> Book
        self.__members = {}   # id -> Member
        self._load()

    # ── File I/O ──────────────────────────────────────────────────────────────
    def _load(self):
        if not os.path.exists(self.__data_file):
            return
        with open(self.__data_file, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    if line.startswith(Book.PREFIX):
                        b = Book.from_record(line)
                        self.__books[b.item_id] = b
                    elif line.startswith(Member.PREFIX):
                        m = Member.from_record(line)
                        self.__members[m.item_id] = m
                except ValueError as e:
                    print(f"   Skipping bad record: {e}")

    def _save(self):
        with open(self.__data_file, "w") as f:
            for b in self.__books.values():
                f.write(b.to_record() + "\n")
            for m in self.__members.values():
                f.write(m.to_record() + "\n")

    # ── ID generators ─────────────────────────────────────────────────────────
    def _next_book_id(self):
        nums = [int(k[1:]) for k in self.__books if k.startswith("B")]
        return f"B{max(nums) + 1 if nums else 1:03d}"

    def _next_member_id(self):
        nums = [int(k[1:]) for k in self.__members if k.startswith("M")]
        return f"M{max(nums) + 1 if nums else 1:03d}"

    # ── Book CRUD ─────────────────────────────────────────────────────────────
    def add_book(self, title, year, author, genre, copies=1):
        book = Book(self._next_book_id(), title, year, author, genre, copies)
        self.__books[book.item_id] = book
        self._save()
        print(f"   Book added: {book.item_id}")
        return book.item_id

    def delete_book(self, book_id):
        if book_id not in self.__books:
            raise KeyError(f"Book '{book_id}' not found.")
        del self.__books[book_id]
        # remove from any member's borrowed list
        for m in self.__members.values():
            if book_id in m.borrowed:
                m.return_book(book_id)
        self._save()
        print(f"   Book {book_id} deleted.")

    def modify_book(self, book_id, title=None, year=None, author=None,
                    genre=None, copies=None):
        if book_id not in self.__books:
            raise KeyError(f"Book '{book_id}' not found.")
        b = self.__books[book_id]
        if title:  b.title  = title
        if year:   b.year   = int(year)
        if author: b.author = author
        if genre:  b.genre  = genre
        if copies is not None: b.copies = int(copies)
        self._save()
        print(f"   Book {book_id} updated.")

    def list_books(self):
        if not self.__books:
            print("  (No books in library)")
            return
        print("\n─── Books ──────────────────────────────────")
        for b in self.__books.values():
            b.display()

    def find_book(self, book_id):
        return self.__books.get(book_id)

    # ── Member CRUD ───────────────────────────────────────────────────────────
    def add_member(self, name, join_year, email):
        m = Member(self._next_member_id(), name, join_year, email)
        self.__members[m.item_id] = m
        self._save()
        print(f"   Member added: {m.item_id}")
        return m.item_id

    def delete_member(self, member_id):
        if member_id not in self.__members:
            raise KeyError(f"Member '{member_id}' not found.")
        del self.__members[member_id]
        self._save()
        print(f"   Member {member_id} deleted.")

    def modify_member(self, member_id, name=None, year=None, email=None):
        if member_id not in self.__members:
            raise KeyError(f"Member '{member_id}' not found.")
        m = self.__members[member_id]
        if name:  m.title = name
        if year:  m.year  = int(year)
        if email: m.email = email
        self._save()
        print(f"   Member {member_id} updated.")

    def list_members(self):
        if not self.__members:
            print("  (No registered members)")
            return
        print("\n─── Members ─────────────────────────────────")
        for m in self.__members.values():
            m.display()

    # ── Borrow / Return ───────────────────────────────────────────────────────
    def borrow_book(self, member_id, book_id):
        if member_id not in self.__members:
            raise KeyError(f"Member '{member_id}' not found.")
        if book_id not in self.__books:
            raise KeyError(f"Book '{book_id}' not found.")
        self.__books[book_id].borrow()
        self.__members[member_id].borrow_book(book_id)
        self._save()
        print(f"   {member_id} borrowed {book_id}.")

    def return_book(self, member_id, book_id):
        if member_id not in self.__members:
            raise KeyError(f"Member '{member_id}' not found.")
        if book_id not in self.__books:
            raise KeyError(f"Book '{book_id}' not found.")
        self.__books[book_id].return_copy()
        self.__members[member_id].return_book(book_id)
        self._save()
        print(f"   {member_id} returned {book_id}.")


# ## 5. Seed Sample Data & Demo

# In[6]:


# Start fresh for the demo
if os.path.exists(DATA_FILE):
    os.remove(DATA_FILE)

lib = Library()

# Add books
lib.add_book("The Great Gatsby",         1925, "F. Scott Fitzgerald", "Fiction",    3)
lib.add_book("To Kill a Mockingbird",    1960, "Harper Lee",          "Fiction",    2)
lib.add_book("A Brief History of Time",  1988, "Stephen Hawking",     "Science",   4)
lib.add_book("Clean Code",               2008, "Robert C. Martin",    "Technology",2)
lib.add_book("The Pragmatic Programmer", 1999, "Andrew Hunt",         "Technology",1)

# Add members
lib.add_member("Aysha Ayed",    2024, "aysha.ayed@gmail.com")
lib.add_member("Almaha Kamil",  2024, "almaha.kamil@gmail.com")
lib.add_member("Maram Mohammed",2024, "maram.mohammed@gmail.com")
lib.add_member("Wasan Wagdi",   2024, "wasan.wagdi@gmail.com")
lib.add_member("Abeer Mohammed",2024, "abeer.mohammed@gmail.com")
lib.add_member("Ranim Saed",    2024, "ranim.saed@gmail.com")

print("\n--- All Books ---")
lib.list_books()
print("\n--- All Members ---")
lib.list_members()


# ## 6. Borrow & Return Demo

# In[7]:


print("=== Borrow books ===")
lib.borrow_book("M001", "B001")
lib.borrow_book("M001", "B004")
lib.borrow_book("M002", "B001")

print("\n=== After borrowing ===")
lib.list_books()
lib.list_members()

print("\n=== Return a book ===")
lib.return_book("M001", "B001")
lib.list_books()


# ## 7. Modify & Delete Demo

# In[8]:


print("=== Modify Book B003 ===")
lib.modify_book("B003", copies=6)

print("\n=== Modify Member M002 ===")
lib.modify_member("M002", email="bob.new@example.com")

print("\n=== Delete Book B005 ===")
lib.delete_book("B005")

print("\n=== Final Book List ===")
lib.list_books()


# ## 8. Validation Demo

# In[9]:


print("Testing invalid inputs:")

tests = [
    ("Bad year",       lambda: lib.add_book("Test", 3000, "Author", "Genre")),
    ("Empty title",    lambda: lib.add_book("",     2020, "Author", "Genre")),
    ("Bad email",      lambda: lib.add_member("Dan", 2024, "not-an-email")),
    ("Neg copies",     lambda: lib.modify_book("B001", copies=-1)),
    ("Borrow missing", lambda: lib.borrow_book("M001", "B999")),
]

for label, fn in tests:
    try:
        fn()
    except (ValueError, KeyError, RuntimeError) as e:
        print(f"   {label}: caught → {e}")


# ## 9. Persistence – Reload from File

# In[10]:


print(f"Contents of {DATA_FILE}:")
with open(DATA_FILE) as f:
    for line in f:
        print(" ", line.strip())

print("\n=== Reload library from file ===")
lib2 = Library()
lib2.list_books()
lib2.list_members()


# ## 10. Interactive Menu (run in terminal / Jupyter)

# In[11]:


def get_int(prompt, lo=None, hi=None):
    while True:
        try:
            v = int(input(prompt))
            if lo is not None and v < lo:
                print(f"  Must be >= {lo}")
                continue
            if hi is not None and v > hi:
                print(f"  Must be <= {hi}")
                continue
            return v
        except ValueError:
            print("  Please enter a valid integer.")

def get_str(prompt):
    while True:
        v = input(prompt).strip()
        if v:
            return v
        print("  Input cannot be empty.")

def menu():
    lib = Library()
    while True:
        print("""
╔══════════════════════════════╗
║    Library Management        ║
╠══════════════════════════════╣
║ BOOKS                        ║
║  1. Add book                 ║
║  2. Delete book              ║
║  3. Modify book              ║
║  4. List books               ║
╠══════════════════════════════╣
║ MEMBERS                      ║
║  5. Add member               ║
║  6. Delete member            ║
║  7. Modify member            ║
║  8. List members             ║
╠══════════════════════════════╣
║ TRANSACTIONS                 ║
║  9. Borrow book              ║
║ 10. Return book              ║
╠══════════════════════════════╣
║  0. Exit                     ║
╚══════════════════════════════╝""")
        choice = input("Select option: ").strip()

        try:
            if choice == "1":
                t = get_str("Title: ")
                y = get_int("Year: ", 1000, datetime.date.today().year)
                a = get_str("Author: ")
                g = get_str("Genre: ")
                c = get_int("Copies: ", 1)
                lib.add_book(t, y, a, g, c)

            elif choice == "2":
                lib.list_books()
                lib.delete_book(get_str("Book ID to delete: ").upper())

            elif choice == "3":
                lib.list_books()
                bid = get_str("Book ID to modify: ").upper()
                print("Leave blank to skip a field.")
                t = input("New title: ").strip() or None
                y_raw = input("New year: ").strip()
                y = int(y_raw) if y_raw else None
                a = input("New author: ").strip() or None
                g = input("New genre: ").strip() or None
                c_raw = input("New copies: ").strip()
                c = int(c_raw) if c_raw else None
                lib.modify_book(bid, t, y, a, g, c)

            elif choice == "4":
                lib.list_books()

            elif choice == "5":
                n = get_str("Name: ")
                y = get_int("Join year: ", 2000, datetime.date.today().year)
                e = get_str("Email: ")
                lib.add_member(n, y, e)

            elif choice == "6":
                lib.list_members()
                lib.delete_member(get_str("Member ID to delete: ").upper())

            elif choice == "7":
                lib.list_members()
                mid = get_str("Member ID to modify: ").upper()
                print("Leave blank to skip a field.")
                n = input("New name: ").strip() or None
                y_raw = input("New join year: ").strip()
                y = int(y_raw) if y_raw else None
                e = input("New email: ").strip() or None
                lib.modify_member(mid, n, y, e)

            elif choice == "8":
                lib.list_members()

            elif choice == "9":
                lib.list_members()
                mid = get_str("Member ID: ").upper()
                lib.list_books()
                bid = get_str("Book ID: ").upper()
                lib.borrow_book(mid, bid)

            elif choice == "10":
                lib.list_members()
                mid = get_str("Member ID: ").upper()
                lib.list_books()
                bid = get_str("Book ID: ").upper()
                lib.return_book(mid, bid)

            elif choice == "0":
                print("Goodbye! ")
                break
            else:
                print("  Invalid option.")

        except (ValueError, KeyError, RuntimeError) as e:
            print(f"   Error: {e}")

menu()

