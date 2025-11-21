// frontend/src/js/api.js
async function apiRequest(url, method = "GET", body = null) {
    const options = { method };
    if (body) {
        options.headers = { "Content-Type": "application/json" };
        options.body = JSON.stringify(body);
    }
    const res = await fetch(url, options);
    let data;
    try {
        data = await res.json();
    } catch {
        data = { status: res.status, statusText: res.statusText };
    }
    return data;
}

function showResult(data) {
    document.getElementById("output").textContent =
        JSON.stringify(data, null, 2);
}

function showError(err) {
    document.getElementById("output").textContent =
        "Error: " + err;
}
