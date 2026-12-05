const $ = (id) => document.getElementById(id);
const DEFAULTS = { baseUrl: "http://localhost:8080/api/translate", user: "", pass: "" };
let lastTs = 0;

function basicAuth(user, pass) {
    const bytes = new TextEncoder().encode(user + ":" + pass);
    return "Basic " + btoa(String.fromCharCode(...bytes));
}

async function translate(text) {
    if (!text.trim()) return;
    $("status").textContent = "Translating…";
    $("result").textContent = "";
    try {
        const { baseUrl, user, pass } = await chrome.storage.local.get(DEFAULTS);
        const res = await fetch(baseUrl, {
            method: "POST",
            headers: { "Content-Type": "application/json", "Authorization": basicAuth(user, pass) },
            body: JSON.stringify({ text })
        });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(data.error || "HTTP " + res.status);
        $("result").textContent = data.translation;
        $("status").textContent = "";
    } catch (e) {
        $("status").textContent = "Error: " + e.message;
    }
}

// text coming from the context menu
function handlePending(p) {
    if (!p || p.ts === lastTs) return;
    lastTs = p.ts;
    $("input").value = p.text;
    translate(p.text);
    chrome.storage.session.remove("pending");
}
chrome.storage.session.get("pending").then((r) => handlePending(r.pending));
chrome.storage.onChanged.addListener((changes, area) => {
    if (area === "session" && changes.pending && changes.pending.newValue)
        handlePending(changes.pending.newValue);
});

// UI
$("go").addEventListener("click", () => translate($("input").value));
$("input").addEventListener("keydown", (e) => {
    if (e.key === "Enter" && e.ctrlKey) translate($("input").value);
});
$("save").addEventListener("click", async () => {
    await chrome.storage.local.set({
        baseUrl: $("baseUrl").value.trim(), user: $("user").value, pass: $("pass").value
    });
    $("status").textContent = "Saved.";
});
chrome.storage.local.get(DEFAULTS).then((c) => {
    $("baseUrl").value = c.baseUrl; $("user").value = c.user; $("pass").value = c.pass;
});