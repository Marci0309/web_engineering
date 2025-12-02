// /js/transactions.js

const outputEl = document.getElementById("output");

function printResponse(obj) {
  outputEl.textContent = JSON.stringify(obj, null, 2);
}

async function callApi(path, { method = "GET", body = null } = {}) {
  const options = { method };

  if (body != null) {
    options.headers = { "Content-Type": "application/json" };
    options.body = JSON.stringify(body);
  }

  const res = await fetch(path, options);

  let data;
  const ct = res.headers.get("content-type") || "";
  if (ct.includes("application/json")) {
    data = await res.json();
  } else {
    data = await res.text();
  }

  printResponse({
    status: res.status,
    statusText: res.statusText,
    body: data,
  });
}

/* =========================
 * REQ 1.1 – Transaction by ID
 * ========================= */

async function getTransaction() {
  const id = document.getElementById("tx-id").value;
  if (!id) {
    printResponse({ error: "Please enter a transaction ID" });
    return;
  }

  try {
    const res = await fetch(`/transactions/${id}`);
    const text = await res.text();
    const ct = res.headers.get("content-type") || "";

    // If it's JSON, parse and show it directly
    if (ct.includes("application/json")) {
      try {
        const data = JSON.parse(text);
        printResponse(data);
        return;
      } catch (e) {
        printResponse({
          error: "Could not parse JSON response",
          preview: text.slice(0, 200),
        });
        return;
      }
    }

    // Otherwise, show a helpful error instead of a SyntaxError
    printResponse({
      error: `Non-JSON response (status ${res.status})`,
      preview: text.slice(0, 200),
    });
  } catch (err) {
    printResponse({ error: String(err) });
  }
}


function deleteTransaction() {
  const id = document.getElementById("tx-id").value;
  if (!id) {
    printResponse({ error: "Please enter a transaction ID" });
    return;
  }
  callApi(`/transactions/${id}`, { method: "DELETE" });
}

function createTransaction() {
  const body = {
    timestamp: document.getElementById("create-timestamp").value,
    client_id: Number(document.getElementById("create-client-id").value),
    card_id: Number(document.getElementById("create-card-id").value),
    amount: Number(document.getElementById("create-amount").value),
    use_chip: document.getElementById("create-use-chip").value,
    merchant_id: Number(document.getElementById("create-merchant-id").value),
    merchant_city: document.getElementById("create-merchant-city").value,
    merchant_state: document.getElementById("create-merchant-state").value,
    zip: document.getElementById("create-zip").value,
    mcc: Number(document.getElementById("create-mcc").value),
    is_online: document.getElementById("create-is-online").value === "true",
  };

  callApi("/transactions", { method: "POST", body });
}

function updateTransaction() {
  const id = document.getElementById("tx-id").value;
  if (!id) {
    printResponse({ error: "Please enter a transaction ID" });
    return;
  }

  const body = {};

  const amount = document.getElementById("update-amount").value;
  const city = document.getElementById("update-merchant-city").value;
  const state = document.getElementById("update-merchant-state").value;
  const isOnline = document.getElementById("update-is-online").value;

  if (amount !== "") body.amount = Number(amount);
  if (city !== "") body.merchant_city = city;
  if (state !== "") body.merchant_state = state;
  if (isOnline !== "") body.is_online = isOnline === "true";

  if (Object.keys(body).length === 0) {
    printResponse({ error: "Fill at least one field to update" });
    return;
  }

  callApi(`/transactions/${id}`, { method: "PUT", body });
}

/* =========================
 * REQ 1.2 – Client transactions
 * ========================= */

async function getClientTx() {
  const clientId = document.getElementById("client-id").value;
  const year = document.getElementById("client-year").value;
  const month = document.getElementById("client-month").value;

  if (!clientId) {
    printResponse({ error: "Please enter a client ID" });
    return;
  }

  let url = `/clients/${clientId}/transactions`;
  const params = [];
  if (year) params.push(`year=${year}`);
  if (month) params.push(`month=${month}`);
  if (params.length) url += "?" + params.join("&");

  try {
    const res = await fetch(url);
    const txs = await res.json(); // backend returns a JSON array

    // Show only the important fields in a compact form
    const slim = txs.map(tx => ({
      id: tx.id,
      timestamp: tx.timestamp,
      amount: tx.amount,
      card_id: tx.card_id,
      merchant: `${tx.merchant_city}, ${tx.merchant_state}`,
      mcc: tx.mcc,
      is_online: tx.is_online,
    }));

    printResponse(slim);
  } catch (err) {
    printResponse({ error: String(err) });
  }
}

function deleteClientTx() {
  const clientId = document.getElementById("client-id").value;
  const year = document.getElementById("client-year").value;
  const month = document.getElementById("client-month").value;

  if (!clientId || !year || !month) {
    printResponse({ error: "Client ID, year, and month are required" });
    return;
  }

  const url = `/clients/${clientId}/transactions?year=${year}&month=${month}`;
  callApi(url, { method: "DELETE" });
}
