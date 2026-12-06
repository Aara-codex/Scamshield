const API_BASE_URL = "http://127.0.0.1:8000";

// Get HTML elements
const messageInput = document.getElementById("messageInput");
const urlInput = document.getElementById("urlInput");

const analyzeTextBtn = document.getElementById("analyzeText");
const analyzeUrlBtn = document.getElementById("analyzeUrl");
const analyzeTranscriptBtn = document.getElementById("analyzeTranscript");

const verdict = document.getElementById("verdict");
const riskLevel = document.getElementById("riskLevel");
const riskScore = document.getElementById("riskScore");
const reasons = document.getElementById("reasons");

// Display scan results
function displayResults(data) {
    verdict.textContent = "Verdict: " + (data.verdict ?? "Not provided");
    riskLevel.textContent = "Risk Level: " + (data.risk_level ?? "Not provided");
    riskScore.textContent = "Risk Score: " + (data.risk_score ?? "Not provided");

    if (Array.isArray(data.reasons)) {
        reasons.textContent = "Reasons: " + data.reasons.join(", ");
    } else {
        reasons.textContent = "Reasons: " + (data.reasons ?? "Not provided");
    }
}

// Display errors
function displayError(message) {
    verdict.textContent = "Status: Error";
    riskLevel.textContent = "Risk Level: --";
    riskScore.textContent = "Risk Score: --";
    reasons.textContent = "Message: " + message;
}

// Reusable API function
async function sendRequest(endpoint, payload) {
    try {
        verdict.textContent = "Status: Analyzing...";
        riskLevel.textContent = "Risk Level: Loading...";
        riskScore.textContent = "Risk Score: Loading...";
        reasons.textContent = "Please wait...";

        const response = await fetch(API_BASE_URL + endpoint, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || data.message || "Server error");
        }

        displayResults(data);

    } catch (error) {
        displayError(error.message || "Unable to connect to backend.");
    }
}

// Text Scanner
analyzeTextBtn.addEventListener("click", function () {
    const text = messageInput.value.trim();

    if (!text) {
        alert("Please enter a message first.");
        messageInput.focus();
        return;
    }

    sendRequest("/api/check-text", { text: text });
});

// URL Scanner
analyzeUrlBtn.addEventListener("click", function () {
    const url = urlInput.value.trim();

    if (!url) {
        alert("Please enter a website URL first.");
        urlInput.focus();
        return;
    }

    try {
        const parsedUrl = new URL(url);

        if (parsedUrl.protocol !== "http:" &&
            parsedUrl.protocol !== "https:") {
            throw new Error("Invalid URL");
        }

    } catch {
        alert("Please enter a valid website URL.");
        urlInput.focus();
        return;
    }

    sendRequest("/api/check-url", { url: url });
});

// Voice transcript Scanner
if (analyzeTranscriptBtn) {
    analyzeTranscriptBtn.addEventListener("click", function () {
        const transcript = document.getElementById("transcript").value.trim();

        if (!transcript) {
            alert("Please speak or enter a message first.");
            return;
        }

        sendRequest("/api/check-text", { text: transcript });
    });
}