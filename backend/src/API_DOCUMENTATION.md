# Fraud Transactions REST API Documentation

## Project Structure

```bash
backend/
├── db
│   ├── transactions_data.csv
│   ├── transactions_clean.csv
│   ├── users_data.csv
│   ├── cards_data.csv
│   └── mcc_codes.json
├── src
│   ├── app
│   │   ├── __init__.py
│   │   ├── data.py
│   │   ├── routes_transactions.py
│   │   ├── routes_stats.py
│   │   └── utils.py
│   ├── preprocessing.py
│   └── main.py
frontend/
├── src
│   ├── index.html
│   ├── transactions.html
│   └── stats.html
├── js
│   ├── api.js
│   ├── transactions.js
│   └── stats.js
└── css
    └── style.css
```

---

## Overview

This API provides access to a cleaned dataset of financial transactions.  
It implements the required operations from REQ1–REQ3, including:

- Full CRUD operations on transactions  
- Client-specific filtering and deletion  
- Statistical endpoints  
- JSON and CSV output (`?format=csv` or `Accept: text/csv`)  
- Strict machine-readable error responses  
- No HTML output  

JSON is used as the default response format.

---

## Contents

- [General Response Rules](#general-response-rules)
- [Representation Formats](#representation-formats)
- [Error Model](#error-model)
- [Transaction Endpoints](#transaction-endpoints)
- [Statistics Endpoints](#statistics-endpoints)

---

## General Response Rules

- JSON is returned by default.
- CSV is returned when:
  - `?format=csv`  
  - or header: `Accept: text/csv`
- Errors follow the same format rules.
- No HTML is ever returned.

---

## Representation Formats

### JSON (default)

Returned when:

- No format specified  
- `Accept: application/json`

### CSV

Requested via:

```
?format=csv
```

or:

```
Accept: text/csv
```

**Example request:**

```
GET /transactions/7475327?format=csv
```

---

## Error Model

### JSON example

```json
{"error": "Transaction not found"}
```

### CSV example

```
error
Transaction not found
```

---

# Transaction Endpoints

## 1. GET /transactions/{id}

### Description
Retrieve a single transaction by ID.

### Access
```
GET /transactions/{id}
```

### Returns
- JSON or CSV  
- Full transaction object  

### Errors
- `404 Not Found` – ID does not exist

---

## 2. POST /transactions

### Description
Create a new transaction.

### Access
```
POST /transactions
```

### Body (JSON)
Must contain all required fields.

### Returns
- `201 Created`  
- Created transaction  

### Errors
- `400 Bad Request` – Invalid or missing fields

---

## 3. PUT /transactions/{id}

### Description
Update an existing transaction.

### Access
```
PUT /transactions/{id}
```

### Returns
- `200 OK` – Updated object  

### Errors
- `400 Bad Request`  
- `404 Not Found`

---

## 4. DELETE /transactions/{id}

### Description
Delete a transaction by ID.

### Access
```
DELETE /transactions/{id}
```

### Returns
- `200 OK`

### Errors
- `404 Not Found`

---

## 5. GET /clients/{client_id}/transactions

### Description
Retrieve all transactions for a client.  
Optional filters: `year`, `month`.

### Access
```
GET /clients/{client_id}/transactions?year=YYYY&month=MM
```

### Returns
- List of transactions (possibly empty)

### Errors
- None

---

## 6. DELETE /clients/{client_id}/transactions

### Description
Delete all client transactions for a specific year and month.

### Access
```
DELETE /clients/{client_id}/transactions?year=YYYY&month=MM
```

### Returns
- `{ "deleted": <number> }`

### Errors
- `400 Bad Request` – Missing year/month

---

# Statistics Endpoints

## 1. GET /stats/average-amount

### Description
Compute the average amount of **non-online** transactions for a city, year, and month.

### Access
```
GET /stats/average-amount?city=NAME&year=YYYY&month=MM
```

### Returns
- Average amount  
- Count of transactions  

### Errors
- `400 Bad Request`

---

## 2. GET /stats/total-amount-by-day

### Description
Return total processed amounts per day, with paging.

Batch sizes allowed: `10, 20, 50, 100`.

### Access
```
GET /stats/total-amount-by-day?state=XX&year=YYYY&month=MM&batch=M&page=P
```

### Returns
- Paginated day/amount pairs  

### Errors
- `400 Bad Request`

---

## 3. GET /stats/extreme-transactions

### Description
Retrieve top or bottom N transactions for a given year.  
Optionally include previous M years.

### Access
```
GET /stats/extreme-transactions?mode=top|bottom&N=10&year=YYYY&prev_years=M
```

### Returns
- List of transactions (amount, timestamp, city, online flag)

### Errors
- `400 Bad Request`

---

## End of Document
