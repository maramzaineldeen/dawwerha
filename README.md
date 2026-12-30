# Dawwerha (دوّرها)

Marketplace for used university books and tools.
SE/WE Running Project, Islamic University of Gaza. Student: Basma Zimmo (220231263).

Implemented use cases: Register / Log in, Post Item, Search Items.
Built from scratch with the Python standard library and SQLite (no framework).

## Run
Python 3.9 or newer, nothing to install:

    python server.py

Then open http://localhost:8000

## Test

    python -m unittest discover -s tests -t . -v

## Structure
- `app/views.py` - Presentation
- `app/controllers.py` - Control
- `app/entities.py` - Entity
- `app/db.py` - Data Access
