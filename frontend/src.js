const board = document.getElementById("board");
const input = document.getElementById("input");
const form = document.getElementById("form");
const mic = document.getElementById("mic");
const voiceStatus = document.getElementById("voice-status");
const teacher = document.getElementById("teacher");

function setBoardText(text) {
    board.textContent = text;
}

function setTeacher(teacher_name, expression) {
    teacher.src = `character/${teacher_name}_${expression}.png`;
}

setTeacher("miku", "welcome");

const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

if (!SpeechRecognition) {
    mic.disabled = true;
    voiceStatus.textContent = "Voice recognition is not supported by this browser.";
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
        voiceStatus.textContent = "Requesting microphone access...";

        try {
            recognition.start();
        } catch (error) {
            shouldKeepListening = false;
            voiceStatus.textContent = `Could not start voice recognition: ${error.message}`;
        }
    });

    recognition.addEventListener("start", () => {
        mic.classList.add("active");
        mic.setAttribute("aria-pressed", "true");
        mic.setAttribute("aria-label", "Stop voice recognition");
        mic.title = "Stop voice recognition";
        voiceStatus.textContent = "Listening...";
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
            "no-speech": "No speech detected. Keep speaking or pause when you are finished.",
            "audio-capture": "No microphone was found or the microphone could not be used."
        };
        if (event.error !== "no-speech") {
            shouldKeepListening = false;
        }
        voiceStatus.textContent = messages[event.error]
            || `Voice recognition failed: ${event.error}.`;
    });

    recognition.addEventListener("end", () => {
        if (shouldKeepListening) {
            previousTranscript = input.value;
            try {
                recognition.start();
                return;
            } catch (error) {
                shouldKeepListening = false;
                voiceStatus.textContent = `Could not restart voice recognition: ${error.message}`;
            }
        }

        mic.classList.remove("active");
        mic.setAttribute("aria-pressed", "false");
        mic.setAttribute("aria-label", "Start voice recognition");
        mic.title = "Start voice recognition";

        if (voiceStatus.textContent === "Listening...") {
            voiceStatus.textContent = "Voice recognition stopped.";
        }
    });
}

form.addEventListener("submit", async function ask(submit) {
    submit.preventDefault();

    const text = input.value.trim();
    
    // interact with backend
});
