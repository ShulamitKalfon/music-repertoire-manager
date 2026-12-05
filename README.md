# Music Repertoire & Teachers Management Application

A desktop application built with Python and Tkinter for managing musical repertoire catalogs, importing piece metadata from files, searching teachers and repertoire, and sharing downloadable lesson materials.

## Overview

The application supports role-based workflows across administrators, teachers, and students, backed by a local SQLite database (`music_app.db`) initialized automatically on startup. It requires only the Python standard library (Python 3.9+) with no external package installations.

## Key Features

### Repertoire Catalog & Batch File Import
- **Flexible TXT / CSV Ingestion:** Imports musical pieces from `.txt` or `.csv` files (including header-based CSV files or delimited lines such as `Für Elise - Beethoven - piano - level 3 - 3 min - A minor - classical` / Hebrew equivalents). Only the piece title is required; composer, tempo, instrument, difficulty level (`1–5`), duration, key, and era are optional and order-independent.
- **Form Defaults & Partial Filtering:** Allows administrators to optionally supply fallback values in the import form for unspecified fields. Fields left undefined remain unset, and search queries skip filtering on attributes not present on a piece.
- **Preview & Deduplication:** Displays a preview before committing imported records. Existing pieces are not duplicated; missing metadata fields (such as instrument, level, or key) are enriched from incoming records.
- **Extensible Instrument Mapping:** Additional instrument aliases and synonyms can be registered in `importer.py` (`_INSTRUMENT_INDEX`).

### Administration, Users & Content
- **Admin Authentication:** Accessible from the login screen with username `Sol.k`. Passwords are stored as cryptographic hashes rather than plain text and can be rotated via the admin password change view.
- **Downloadable Materials:** Uploaded lesson files and resources are exposed to users in their personal area under downloadable lessons and materials.
- **Unregistered Teachers:** Non-registered teachers appear in search results when registered students look for instructors.
- **Registered User Profiles:** Administrators can inspect registered student and teacher profiles without exposing passwords.

## Project Structure

```text
music_app/
├── main.py          # Application entry point
├── config.py        # Domain lists (instruments, eras, keys, regions), search tolerances, and admin settings
├── database.py      # SQLite schema, users, profiles, pieces, unregistered teachers, and downloadable content
├── importer.py      # TXT/CSV parser, normalization, and deduplication/enrichment logic
├── sources.py       # Live IMSLP search integration and external reference links
├── catalog.py       # Initial seed catalog of musical pieces
├── search.py        # Search and filtering logic
└── ui/              # Tkinter screens and forms (including admin_screens.py and admin_pieces.py)
sudo apt install python3-tk
python main.py
