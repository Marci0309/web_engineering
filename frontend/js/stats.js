// frontend/src/js/stats.js

async function avgAmountCity() {
    const city = document.getElementById("avg-city").value;
    const year = document.getElementById("avg-year").value;
    const month = document.getElementById("avg-month").value;
    if (!city || !year || !month)
        return showError("City, year and month required");

    const params = new URLSearchParams({ city, year, month });
    const data = await apiRequest(`/stats/average-amount?${params.toString()}`);
    showResult(data);
}

async function totalByDay() {
    const state = document.getElementById("total-state").value;
    const year = document.getElementById("total-year").value;
    const month = document.getElementById("total-month").value;
    const batch = document.getElementById("total-batch").value;
    const page = document.getElementById("total-page").value || "1";

    if (!state || !year || !month)
        return showError("State, year and month required");

    const params = new URLSearchParams({ state, year, month, batch, page });
    const data = await apiRequest(`/stats/total-amount-by-day?${params.toString()}`);
    showResult(data);
}

async function extremeTx() {
    const mode = document.getElementById("extreme-mode").value;
    const N = document.getElementById("extreme-n").value;
    const year = document.getElementById("extreme-year").value;
    const prev = document.getElementById("extreme-prev").value;

    if (!year) return showError("Year required");

    const params = new URLSearchParams({ mode, N, year });
    if (prev) params.append("prev_years", prev);

    const data = await apiRequest(`/stats/extreme-transactions?${params.toString()}`);
    showResult(data);
}
