// frontend/src/js/transactions.js

async function getTransaction() {
    const id = document.getElementById("tx-id").value;
    if (!id) return showError("Enter transaction ID");
    const data = await apiRequest(`/transactions/${id}`, "GET");
    showResult(data);
}

async function deleteTransaction() {
    const id = document.getElementById("tx-id").value;
    if (!id) return showError("Enter transaction ID");
    const data = await apiRequest(`/transactions/${id}`, "DELETE");
    showResult(data);
}

async function createTransaction() {
    const body = {
        timestamp: document.getElementById("create-timestamp").value,
        client_id: parseInt(document.getElementById("create-client-id").value),
        card_id: parseInt(document.getElementById("create-card-id").value),
        amount: parseFloat(document.getElementById("create-amount").value),
        use_chip: document.getElementById("create-use-chip").value,
        merchant_id: parseInt(document.getElementById("create-merchant-id").value),
        merchant_city: document.getElementById("create-merchant-city").value,
        merchant_state: document.getElementById("create-merchant-state").value,
        zip: document.getElementById("create-zip").value,
        mcc: parseInt(document.getElementById("create-mcc").value),
        is_online: document.getElementById("create-is-online").value === "true",
    };
    const data = await apiRequest("/transactions", "POST", body);
    showResult(data);
}

async function updateTransaction() {
    const id = document.getElementById("tx-id").value;
    if (!id) return showError("Enter transaction ID");

    const body = {};
    const amount = document.getElementById("update-amount").value;
    const city = document.getElementById("update-merchant-city").value;
    const state = document.getElementById("update-merchant-state").value;
    const isOnline = document.getElementById("update-is-online").value;

    if (amount) body.amount = parseFloat(amount);
    if (city) body.merchant_city = city;
    if (state) body.merchant_state = state;
    if (isOnline !== "") body.is_online = (isOnline === "true");

    if (Object.keys(body).length === 0)
        return showError("Nothing to update");

    const data = await apiRequest(`/transactions/${id}`, "PUT", body);
    showResult(data);
}

async function getClientTx() {
    const clientId = document.getElementById("client-id").value;
    const year = document.getElementById("client-year").value;
    const month = document.getElementById("client-month").value;
    if (!clientId) return showError("Enter client ID");

    const params = new URLSearchParams();
    if (year) params.append("year", year);
    if (month) params.append("month", month);

    const qs = params.toString();
    const url = `/clients/${clientId}/transactions` + (qs ? `?${qs}` : "");
    const data = await apiRequest(url, "GET");
    showResult(data);
}

async function deleteClientTx() {
    const clientId = document.getElementById("client-id").value;
    const year = document.getElementById("client-year").value;
    const month = document.getElementById("client-month").value;
    if (!clientId || !year || !month)
        return showError("Client ID, year and month are required for DELETE");

    const params = new URLSearchParams({ year, month });
    const url = `/clients/${clientId}/transactions?${params.toString()}`;
    const data = await apiRequest(url, "DELETE");
    showResult(data);
}
