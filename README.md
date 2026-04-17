# Library Management System

A Python project demonstrating Object-Oriented Programming with file persistence.

---

## Files

| File | Description |
|------|-------------|
| `library_system.ipynb` | Main Jupyter Notebook with full code and output |
| `library_system.py` | Plain Python script (same code) |
| `library_data.txt` | Sample data file generated at runtime |
| `report.docx` | Project report with system and class descriptions |

---

## System Overview

Manages books and members for a library. Supports adding, modifying, deleting, and viewing records, as well as borrow and return transactions. All data is saved to `library_data.txt` and reloaded automatically on startup.

---

## Class Structure

```
LibraryItem          (Parent)
├── Book             (Child) — author, genre, copies, availability
└── Member           (Child) — email, borrowed list, borrow limit
Library              (Manager) — CRUD, file I/O, transactions
```

| Class | Type | Key Private Attributes |
|-------|------|------------------------|
| `LibraryItem` | Parent | `__year` |
| `Book` | Child | `__copies`, `__copies_available` |
| `Member` | Child | `__email`, `__borrowed` |
| `Library` | Manager | `__books`, `__members`, `__data_file` |

---

## OOP Concepts

- **Inheritance** — `Book` and `Member` extend `LibraryItem`
- **Encapsulation** — private attributes exposed through validated properties
- **Data Validation** — year range, non-empty title, email format, non-negative copies, borrow limits
- **File I/O** — pipe-delimited records read at startup, written after every change

---

## Data File Format

Each line starts with a type prefix:

```
BOOK|B001|The Great Gatsby|1925|F. Scott Fitzgerald|Fiction|3|2
MEMBER|M001|Alice Johnson|2024|alice@example.com|B001,B004
```

---

## How to Run

**Notebook:**
```bash
jupyter notebook library_system.ipynb
```

**Script:**
```bash
python library_system.py
```

To launch the interactive menu, uncomment the last line in the script or the final cell in the notebook:
```python
menu()
```

---

## Menu Options

```
1.  Add book          6.  Delete member
2.  Delete book       7.  Modify member
3.  Modify book       8.  List members
4.  List books        9.  Borrow book
5.  Add member        10. Return book
0.  Exit
```

---

## Requirements

- Python 3.8+
- No external libraries required
