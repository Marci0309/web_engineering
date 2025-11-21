# REQ5 — Front-End Implementation Documentation

## Overview

This document explains how the front-end implementation satisfies **REQ5** of the project.  
The goal of REQ5 is to provide a simple but functional User Interface (UI) that allows users to access **all REST API functionality** developed in REQ1–REQ4.  
Graphic design is *not* evaluated; correct functionality and API integration are required.

The front-end is implemented using **HTML**, **CSS**, and **vanilla JavaScript**, following the structure recommended in lectures.

---

## Technologies Used

- **HTML5** — Page structure  
- **CSS** — Basic styling  
- **JavaScript (Fetch API)** — Communication with the backend  
- **Flask (backend)** — Provides the REST API consumed by the front-end  

---

## Front-End Structure

```
frontend/
├── src/
│   ├── index.html          # Home page, navigation
│   ├── transactions.html   # CRUD operations & client filtering
│   └── stats.html          # Statistical queries UI
├── js/
│   ├── api.js              # Shared API request helper
│   ├── transactions.js     # Logic for transaction endpoints
│   └── stats.js            # Logic for stats endpoints
└── css/
    └── style.css           # Minimal styling
```

---

## Functional Coverage

The UI exposes *all* required API capabilities.

### **1. CRUD Operations (REQ 1.1–1.2)**  
Handled in `transactions.html` via JavaScript from `transactions.js`:

- **GET /transactions/{id}** — Retrieve by ID  
- **POST /transactions** — Create new transaction  
- **PUT /transactions/{id}** — Update existing  
- **DELETE /transactions/{id}** — Delete by ID  
- **GET /clients/{client_id}/transactions** — Filter by client  
- **DELETE /clients/{client_id}/transactions** — Delete monthly client records  

Users can enter IDs, client IDs, year/month values, or provide form fields for creation and updating.

---

### **2. Statistical Queries (REQ 1.3–1.5)**  
Accessible via `stats.html`, using logic in `stats.js`:

- **Average amount**  
- **Total amount by day** (with paging)  
- **Top/bottom N transactions**  

Each statistic has its own form inputs and displays results in tables or lists.

---

### **3. Communication With the API**

All API calls use a shared helper in `api.js`:

```javascript
async function apiRequest(url, options = {}) {
    const response = await fetch(url, options);
    return response.json();
}
```

Every page loads data from the backend through this function.

---

### **4. CSV Support (Optional)**

Although not required, the UI may request CSV results using:

```
?format=csv
```

The design allows displaying CSV text directly or downloading it.

---

## UI Flow Summary

### **index.html**
- Navigation entry point  
- Links to transactions and statistics pages  

### **transactions.html**
- Input fields for IDs, client IDs, dates  
- Buttons for each CRUD operation  
- Displays results as formatted JSON or CSV  

### **stats.html**
- Forms for city/state/year/month inputs  
- Buttons for each statistic  
- Displays results in tables  

---

## Conformance to REQ5

The implementation satisfies all requirements because:

- Every API endpoint from REQ1–REQ3 is accessible through the UI  
- UI uses standard web technologies taught in lectures  
- No advanced styling is required or used  
- All operations are executed via JavaScript using the REST API  
- Optional CSV support is available where meaningful  
- The application behaves as a complete, interactive web app  

---

## Placement Instructions

Place this file in:

```
project_root/frontend/
```

Name it:

```
REQ5_Frontend.md
```

Reason:  
It documents the UI layer, so it belongs inside the frontend folder alongside the HTML/JS files.

---

## End of Document
