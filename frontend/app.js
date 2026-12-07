// Configurable backend URL
console.log("Config loaded:", window.CONFIG);

const API_BASE_URL =
    window.CONFIG?.API_BASE_URL ||
    "https://scamshield-api-guc0.onrender.com";


// Get HTML elements
const messageInput = document.getElementById("messageInput");
const urlInput = document.getElementById("urlInput");
const transcriptInput = document.getElementById("transcript");

const analyzeTextBtn = document.getElementById("analyzeText");
const analyzeUrlBtn = document.getElementById("analyzeUrl");
const analyzeTranscriptBtn = document.getElementById("analyzeTranscript");

// Audio elements
const audioFileInput = document.getElementById("audioFile");
const audioFileName = document.getElementById("audioFileName");
const uploadAudioBtn = document.getElementById("uploadAudio");
const audioStatus = document.getElementById("audioStatus");
const audioTranscript = document.getElementById("audioTranscript");

// Result elements
const verdict = document.getElementById("verdict");
const riskLevel = document.getElementById("riskLevel");
const riskScore = document.getElementById("riskScore");
const reasons = document.getElementById("reasons");


// Display scan results
function displayResults(data) {
    if (!data || typeof data !== "object" || Array.isArray(data)) {
        displayError("Invalid response received from backend.");
        return;
    }

    if (verdict) {
        verdict.textContent =
            "Verdict: " + (data.verdict ?? "Not provided");
    }

    if (riskLevel) {
        riskLevel.textContent =
            "Risk Level: " + (data.risk_level ?? "Not provided");
    }

    if (riskScore) {
        riskScore.textContent =
            "Risk Score: " + (data.risk_score ?? "Not provided");
    }

    const reasonText = Array.isArray(data.reasons)
        ? data.reasons.join(", ")
        : (data.reasons ?? "Not provided");

    if (reasons) {
        reasons.textContent = "Reasons: " + reasonText;
    }
}


// Display errors
function displayError(message) {
    if (verdict) verdict.textContent = "Status: Error";
    if (riskLevel) riskLevel.textContent = "Risk Level: --";
    if (riskScore) riskScore.textContent = "Risk Score: --";
    if (reasons) reasons.textContent = "Message: " + message;
}


// Reusable API function for JSON requests
async function sendRequest(endpoint, payload) {
    try {
        if (verdict) verdict.textContent = "Status: Analyzing...";
        if (riskLevel) riskLevel.textContent = "Risk Level: Loading...";
        if (riskScore) riskScore.textContent = "Risk Score: Loading...";
        if (reasons) reasons.textContent = "Please wait...";

        const response = await fetch(API_BASE_URL + endpoint, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const responseText = await response.text();
        let data;

        try {
            data = responseText ? JSON.parse(responseText) : {};
        } catch {
            throw new Error("Backend returned an invalid response.");
        }

        if (!response.ok) {
            throw new Error(
                data.detail ||
                data.message ||
                `Server error (${response.status})`
            );
        }

        displayResults(data);
        return true;

    } catch (error) {
        if (error.name === "TypeError") {
            displayError(
                "Unable to connect to backend. Check the server and API URL."
            );
        } else {
            displayError(error.message || "Something went wrong.");
        }

        return false;
    }
}


// TEXT SCANNER
if (analyzeTextBtn && messageInput) {
    analyzeTextBtn.addEventListener("click", () => {
        const text = messageInput.value.trim();

        if (!text) {
            alert("Please enter a message first.");
            messageInput.focus();
            return;
        }

        sendRequest("/api/check-text", { text });
    });
}


// URL SCANNER
if (analyzeUrlBtn && urlInput) {
    analyzeUrlBtn.addEventListener("click", () => {
        const url = urlInput.value.trim();

        if (!url) {
            alert("Please enter a URL first.");
            urlInput.focus();
            return;
        }

        sendRequest("/api/check-url", { url });
    });
}


// VOICE TRANSCRIPT SCANNER
if (analyzeTranscriptBtn && transcriptInput) {
    analyzeTranscriptBtn.addEventListener("click", () => {
        const transcript = transcriptInput.value.trim();

        if (!transcript) {
            alert("Please speak or enter a message first.");
            transcriptInput.focus();
            return;
        }

        sendRequest("/api/check-text", { text: transcript });
    });
}


// AUDIO FILE SELECTION
if (audioFileInput) {
    audioFileInput.addEventListener("change", () => {
        const file = audioFileInput.files[0];

        if (audioFileName) {
            audioFileName.textContent = file
                ? "Selected file: " + file.name
                : "No file selected";
        }

        if (audioTranscript) audioTranscript.value = "";
        if (audioStatus) audioStatus.textContent = "Ready";
    });
}


// AUDIO SCANNER
if (uploadAudioBtn && audioFileInput) {
    uploadAudioBtn.addEventListener("click", async () => {

        const file = audioFileInput.files[0];

        // Check file selection
        if (!file) {
            if (audioStatus) {
                audioStatus.textContent = "Please select an audio file.";
            }
            return;
        }

        // Check file format
        const allowedExtensions = ["mp3", "wav", "webm"];

        const extension = file.name
            .split(".")
            .pop()
            .toLowerCase();

        if (!allowedExtensions.includes(extension)) {
            if (audioStatus) {
                audioStatus.textContent =
                    "Invalid format. Please upload MP3, WAV or WebM.";
            }
            return;
        }

        // Check empty file
        if (file.size === 0) {
            if (audioStatus) {
                audioStatus.textContent =
                    "The selected audio file is empty.";
            }
            return;
        }

        uploadAudioBtn.disabled = true;
        uploadAudioBtn.textContent = "Processing...";

        if (audioStatus) {
            audioStatus.textContent =
                "Uploading audio and generating transcript...";
        }

        if (audioTranscript) audioTranscript.value = "";

        try {
            // Prepare audio upload
            const formData = new FormData();
            formData.append("file", file);

            // Send audio to backend
            const response = await fetch(
                API_BASE_URL + "/api/transcribe-audio",
                {
                    method: "POST",
                    body: formData
                }
            );

            const responseText = await response.text();
            let data;

            try {
                data = responseText ? JSON.parse(responseText) : {};
            } catch {
                throw new Error(
                    "Invalid transcription response from backend."
                );
            }

            if (!response.ok) {
                throw new Error(
                    data.detail ||
                    data.message ||
                    `Transcription failed (${response.status})`
                );
            }

            // Extract transcript
            const text = data.transcript?.trim();

            if (!text) {
                throw new Error(
                    "No speech detected. Please upload another audio file."
                );
            }

            // Display transcript
            if (audioTranscript) audioTranscript.value = text;

            if (audioStatus) {
                audioStatus.textContent =
                    "Transcription successful! Analyzing for scams...";
            }

            // Send transcript to text scanner
            const success = await sendRequest(
                "/api/check-text",
                { text }
            );

            if (audioStatus) {
                audioStatus.textContent = success
                    ? "Audio transcription and scam analysis completed!"
                    : "Transcription completed, but text analysis failed.";
            }

        } catch (error) {
            const message = error.name === "TypeError"
                ? "Backend connection failed. Please check the API URL."
                : error.message || "Audio processing failed.";

            if (audioStatus) audioStatus.textContent = message;

            displayError(message);

        } finally {
            uploadAudioBtn.disabled = false;
            uploadAudioBtn.textContent = "Upload & Analyze";
        }
    });
}

console.log("ScamShield frontend initialized successfully.");