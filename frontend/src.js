const board = document.getElementById("board");
const input = document.getElementById("input");
const form = document.getElementById("form");
const mic = document.getElementById("mic");
const voiceStatus = document.getElementById("voice-status");
const teacher = document.getElementById("teacher");
const sendButton = document.getElementById("send-button");
const responseAudio = document.getElementById("response-audio");

const settingsDialog = document.getElementById("settings-dialog");
const settingsToggle = document.getElementById("settings-toggle");
const settingsForm = document.getElementById("settings-form");
const settingsClose = document.getElementById("settings-close");
const settingsCancel = document.getElementById("settings-cancel");

const API_BASE = window.location.protocol === "file:"
    ? "http://127.0.0.1:7770"
    : window.location.origin;
const CHAT_ENDPOINT = API_BASE + "/api/chat";

const DEFAULT_SETTINGS = {
    character: "miku",
    tts_endpoint: "http://localhost:7771",
    tts_api_key: "",
    rvc_endpoint: "http://localhost:7772",
    rvc_api_key: ""
};

function loadSettings() {
    try {
        const saved = JSON.parse(localStorage.getItem("quintsensei.settings") || "{}");
        return { ...DEFAULT_SETTINGS, ...saved, character: "miku" };
    } catch {
        return { ...DEFAULT_SETTINGS };
    }
}

let settings = loadSettings();
let teacher_now = settings.character;

function setBoardText(text) {
    board.textContent = text;
}

function setTeacher(teacher_name, expression) {
    teacher.src = "character/" + teacher_name + "_" + expression + ".png";
}

function setStatus(message) {
    voiceStatus.textContent = message;
}

function populateSettingsForm() {
    document.getElementById("character-select").value = settings.character;
    document.getElementById("tts-endpoint").value = settings.tts_endpoint;
    document.getElementById("tts-api-key").value = settings.tts_api_key;
    document.getElementById("rvc-endpoint").value = settings.rvc_endpoint;
    document.getElementById("rvc-api-key").value = settings.rvc_api_key;
}

function normalizeEndpoint(value) {
    const url = new URL(value.trim());
    if (url.protocol !== "http:" && url.protocol !== "https:") {
        throw new Error("Endpoints must use HTTP or HTTPS.");
    }
    if (url.username || url.password || url.search || url.hash) {
        throw new Error("Remove credentials, query strings, and fragments from endpoint URLs.");
    }
    let endpoint = url.toString();
    while (endpoint.endsWith("/")) endpoint = endpoint.slice(0, -1);
    return endpoint;
}

function openSettings() {
    populateSettingsForm();
    settingsDialog.showModal();
}

settingsToggle.addEventListener("click", openSettings);
settingsClose.addEventListener("click", () => settingsDialog.close());
settingsCancel.addEventListener("click", () => settingsDialog.close());

settingsForm.addEventListener("submit", (event) => {
    event.preventDefault();

    try {
        settings = {
            character: document.getElementById("character-select").value,
            tts_endpoint: normalizeEndpoint(document.getElementById("tts-endpoint").value),
            tts_api_key: document.getElementById("tts-api-key").value.trim(),
            rvc_endpoint: normalizeEndpoint(document.getElementById("rvc-endpoint").value),
            rvc_api_key: document.getElementById("rvc-api-key").value.trim()
        };

        localStorage.setItem("quintsensei.settings", JSON.stringify(settings));
        teacher_now = settings.character;
        setTeacher(teacher_now, "idle");
        settingsDialog.close();
        setStatus("Settings saved in this browser.");
    } catch (error) {
        setStatus(error.message || "Could not save settings.");
    }
});

setTeacher(teacher_now, "idle");
setBoardText("Hello. I'm Miku. What would you like to learn today?");

const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

if (!SpeechRecognition) {
    mic.disabled = true;
    setStatus("Voice recognition is not supported by this browser. You can still type your question.");
} else {
    const recognition = new SpeechRecognition();
    recognition.lang = "en-US";
    recognition.interimResults = true;
    recognition.continuous = true;

    let shouldKeepListening = false;
    let previousTranscript = "";

    mic.addEventListener("click", () => {
        if (shouldKeepListening) {
            shouldKeepListening = false;
            recognition.stop();
            return;
        }

        shouldKeepListening = true;
        previousTranscript = "";
        setStatus("Requesting microphone access...");

        try {
            recognition.start();
        } catch (error) {
            shouldKeepListening = false;
            setStatus("Could not start voice recognition: " + error.message);
        }
    });

    recognition.addEventListener("start", () => {
        mic.classList.add("active");
        mic.setAttribute("aria-pressed", "true");
        mic.setAttribute("aria-label", "Stop voice recognition");
        mic.title = "Stop voice recognition";
        setStatus("Listening...");
    });

    recognition.addEventListener("result", (event) => {
        const transcript = Array.from(event.results)
            .map((result) => result[0].transcript)
            .join("");
        input.value = previousTranscript + transcript;
    });

    recognition.addEventListener("error", (event) => {
        const messages = {
            "not-allowed": "Microphone access was denied. Allow microphone access to use voice recognition.",
            "service-not-allowed": "The browser blocked the voice recognition service.",
            "no-speech": "No speech detected. Keep speaking or stop listening when you are finished.",
            "audio-capture": "No microphone was found or the microphone could not be used."
        };

        if (event.error !== "no-speech") {
            shouldKeepListening = false;
        }

        setStatus(messages[event.error] || "Voice recognition failed: " + event.error + ".");
    });

    recognition.addEventListener("end", () => {
        if (shouldKeepListening) {
            previousTranscript = input.value;
            try {
                recognition.start();
                return;
            } catch (error) {
                shouldKeepListening = false;
                setStatus("Could not restart voice recognition: " + error.message);
            }
        }

        mic.classList.remove("active");
        mic.setAttribute("aria-pressed", "false");
        mic.setAttribute("aria-label", "Start voice recognition");
        mic.title = "Start voice recognition";

        if (voiceStatus.textContent === "Listening...") {
            setStatus("Voice recognition stopped.");
        }
    });
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const prompt = input.value.trim();
    if (!prompt) {
        setStatus("Enter a question first.");
        input.focus();
        return;
    }

    if (!settings.tts_api_key || !settings.rvc_api_key) {
        setStatus("Add both TTS and RVC API keys in Settings before sending a question.");
        openSettings();
        return;
    }

    sendButton.disabled = true;
    input.disabled = true;
    mic.disabled = true;
    sendButton.textContent = "Thinking...";
    responseAudio.hidden = true;
    responseAudio.removeAttribute("src");

    setTeacher(teacher_now, "think");
    setBoardText("Let me think about that...");
    setStatus("Generating an explanation and preparing Miku's voice...");

    try {
        const response = await fetch(CHAT_ENDPOINT, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                text: prompt,
                character: teacher_now,
                tts_endpoint: settings.tts_endpoint,
                tts_api_key: settings.tts_api_key,
                rvc_endpoint: settings.rvc_endpoint,
                rvc_api_key: settings.rvc_api_key
            })
        });

        const result = await response.json().catch(() => ({}));
        if (!response.ok) {
            throw new Error(result.error || "The connector returned HTTP " + response.status + ".");
        }

        if (typeof result.text !== "string" || typeof result.audio_url !== "string") {
            throw new Error("The connector returned an incomplete response.");
        }

        setBoardText(result.text);
        setTeacher(teacher_now, "explain");

        responseAudio.src = new URL(result.audio_url, API_BASE).toString();
        responseAudio.hidden = false;
        responseAudio.load();

        input.value = "";
        try {
            await responseAudio.play();
            setStatus("Miku's explanation is ready.");
        } catch {
            setStatus("The explanation is ready. Use the audio player to start playback.");
        }
    } catch (error) {
        setTeacher(teacher_now, "idle");
        setStatus(error.message || "Something went wrong while generating the response.");
    } finally {
        sendButton.disabled = false;
        input.disabled = false;
        mic.disabled = !SpeechRecognition;
        sendButton.textContent = "Send";
        input.focus();
    }
});
