# **RSS Reader**

This repository contains a minimal, modular RSS reader implemented in Python.
Its purpose is purely demonstrative: it shows how to structure a small project with clear separation of concerns, unit-tested XML parsing logic, and a simple command-line interface.
There are no frills, no caching, and no advanced rendering—only the essential mechanics of downloading, parsing, and displaying RSS feeds.

The project depends on standard Python libraries together with a few lightweight third-party packages.
All parsing logic is testable and resides entirely in `rss/parser.py`, while fetching and display functions remain in `main.py`.

## **Installation**

It is recommended to install the project inside a Python virtual environment.
Assume you already know how to create and activate such an environment.

### 1. Install Poetry

```bash
pip install poetry
```

### 2. Install the project

For a minimal installation:

```bash
poetry install
```

To include development dependencies (e.g., pytest):

```bash
poetry install --with dev
```

Poetry automatically creates an isolated environment in which the package and its dependencies are installed.

## **Running the RSS Reader**

Ensure you are inside the project directory and have activated the environment:

```bash
python main.py
```

By default, the program fetches and displays the feed from:

```
https://rbrasher.com/index.xml
```

You may also specify any RSS feed URL:

```bash
python main.py https://example.com/feed.xml
```

---

## **Running Tests**

Tests are written using `pytest` and cover the XML parser and its handling of entities, CDATA sections, and real-world RSS structures.

To run the full test suite:

```bash
poetry run pytest
```

