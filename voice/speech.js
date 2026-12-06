const startButton = document.getElementById("startListening");
const stopButton = document.getElementById("stopListening");
const voiceStatus = document.getElementById("voiceStatus");
const transcript = document.getElementById("transcript");

const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition;

let recognition = null;
let isListening = false;
let speechDetected = false;

if (!SpeechRecognition) {
    voiceStatus.textContent =
        "Voice recognition is not supported in this browser.";

    startButton.disabled = true;
    stopButton.disabled = true;

} else {

    recognition = new SpeechRecognition();

    recognition.lang = "en-US";
    recognition.continuous = true;
    recognition.interimResults = true;

    recognition.onstart = function () {
        isListening = true;
        speechDetected = false;

        voiceStatus.textContent = "Listening... Speak now.";

        startButton.disabled = true;
        stopButton.disabled = false;
    };

    recognition.onresult = function (event) {
        let finalText = "";
        let interimText = "";

        for (let i = 0; i < event.results.length; i++) {
            const result = event.results[i];

            if (result.isFinal) {
                finalText += result[0].transcript + " ";
                speechDetected = true;
            } else {
                interimText += result[0].transcript;
            }
        }

        transcript.value = finalText + interimText;
    };

    recognition.onerror = function (event) {
        isListening = false;

        voiceStatus.textContent =
            "Voice error: " + event.error;

        startButton.disabled = false;
        stopButton.disabled = true;
    };

    recognition.onend = function () {
        isListening = false;

        if (speechDetected) {
            voiceStatus.textContent = "Voice recording completed.";
        } else {
            voiceStatus.textContent =
                "No speech detected. Please try again.";
        }

        startButton.disabled = false;
        stopButton.disabled = true;
    };

    startButton.addEventListener("click", function () {
        if (isListening) return;

        try {
            recognition.start();
        } catch (error) {
            voiceStatus.textContent =
                "Unable to start. Please try again.";
        }
    });

    stopButton.addEventListener("click", function () {
        if (isListening) {
            recognition.stop();
            voiceStatus.textContent = "Stopping...";
        }
    });

    stopButton.disabled = true;
}