# REQ4 — Back-End Implementation Documentation

## Overview

This document explains how the back-end of the application satisfies **REQ4** of the project:  
implementing a fully functional REST API with persistent storage and clear architectural structure.

The back-end is implemented using **Python 3.12**, **Flask**, and **Pandas**, and uses **CSV files as a persistent database**, which is allowed according to the assignment specification.

---

## Technologies Used

- **Flask** — Routing, request handling, server logic  
- **Pandas** — Data loading, filtering, and transformations  
- **CSV files** — Persistent data storage  
- **Vanilla JavaScript** — Frontend for interacting with the REST API  
- **HTML/CSS** — Simple UI  

---

## Architecture Overview

The backend is structured into modular components for clarity and maintainability.

```
backend/
├── db/                    # Persistent storage
│   ├── transactions_data.csv
│   ├── transactions_clean.csv
│   ├── users_data.csv
│   ├── cards_data.csv
│   └── mcc_codes.json
├── src/
│   ├── app/
│   │   ├── __init__.py            # App factory & blueprint registration
│   │   ├── data.py                # Data loading & persistence logic
│   │   ├── utils.py               # JSON/CSV response formatter
│   │   ├── routes_transactions.py # REQ 1.1–1.2 endpoints
│   │   └── routes_stats.py        # REQ 1.3–1.5 endpoints
│   ├── preprocessing.py           # Cleans raw CSV into persistent DB
│   └── main.py                    # API entry point
frontend/
├── src/
│   ├── index.html
│   ├── transactions.html
│   └── stats.html
├── js/
│   ├── api.js
│   ├── transactions.js
│   └── stats.js
└── css/
    └── style.css
```

---

## Backend Workflow

1. Raw data in `backend/db/` is cleaned using `preprocessing.py`.
2. The cleaned file `transactions_clean.csv` acts as the **persistent database**.
3. `data.py` loads this database into a Pandas DataFrame.
4. API routes manipulate data using Pandas operations.
5. All mutations (POST/PUT/DELETE) immediately persist back to the CSV.
6. Responses are formatted with `utils.respond()` to return JSON or CSV.

---

## Route Implementation Summary

### `routes_transactions.py`
Implements CRUD operations:

- GET /transactions/{id}
- POST /transactions
- PUT /transactions/{id}
- DELETE /transactions/{id}

Includes client-specific queries:

- GET /clients/{client_id}/transactions  
- DELETE /clients/{client_id}/transactions

### `routes_stats.py`
Implements statistical endpoints:

- Average amount (non-online)  
- Total amount by day (with paging)  
- Extreme transaction queries  

---

## Data Persistence

The API uses CSV files stored in `backend/db/` as a persistent database.

This satisfies the assignment requirement:

> *“The use of a database for persistence is mandatory. The design will not be evaluated.”*

Persistence features:

- All changes are saved to disk  
- Data is retained across restarts  
- Reads/writes handled through Pandas  

---

## Conformance to REQ4

The implementation satisfies REQ4 because:

- The REST API is fully implemented and functional  
- Persistent storage is used  
- API code is modular and clearly documented  
- All endpoints comply with REQ1–REQ3  
- No deviations from API design were required  

---

## Placement Instructions

Place this Markdown file in:

```
project_root/backend/
```

Name it:

```
REQ4_Implementation.md
```

Reason:

- Keeps all backend-related documentation in one place  
- Aligns naturally with the backend folder structure  
- Matches typical project organization (README + docs near codebase)

Alternatively, you may place it at the project root if required by your teacher, but  
`backend/REQ4_Implementation.md` is the cleanest and clearest layout.

---

## End of Document
