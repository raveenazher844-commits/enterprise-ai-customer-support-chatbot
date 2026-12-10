
const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const chatArea = document.getElementById("chatArea");
const sendBtn = document.getElementById("sendBtn");
const clearBtn = document.getElementById("clearBtn");
const welcome = document.getElementById("welcome");

function addMessage(text, sender) {

    if (welcome) {
        welcome.remove();
    }

    const message = document.createElement("div");

    message.classList.add("message");

    if (sender === "user") {
        message.classList.add("user-message");
    } else if (sender === "error") {
        message.classList.add("error-message");
    } else {
        message.classList.add("ai-message");
    }

    message.textContent = text;

    chatArea.appendChild(message);

    chatArea.scrollTop = chatArea.scrollHeight;
}

async function sendMessage(text) {

    if (!text.trim()) {
        return;
    }

    addMessage(text, "user");

    messageInput.value = "";
    sendBtn.disabled = true;
    sendBtn.textContent = "Wait...";

    try {

        const response = await fetch("/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: text
            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Something went wrong.");
        }

        addMessage(data.reply, "ai");

    } catch (error) {

        addMessage(error.message, "error");

    } finally {

        sendBtn.disabled = false;
        sendBtn.textContent = "Send ➤";
        messageInput.focus();

    }
}

// Send message
chatForm.addEventListener("submit", function(event) {

    event.preventDefault();

    const message = messageInput.value.trim();

    if (!message) {
        return;
    }

    sendMessage(message);

});

// Suggested questions
document.querySelectorAll(".suggestion").forEach(button => {

    button.addEventListener("click", function() {

        sendMessage(this.textContent.trim());

    });

});

// Clear conversation
clearBtn.addEventListener("click", async function() {

    try {

        const response = await fetch("/clear", {
            method: "POST"
        });

        if (!response.ok) {
            throw new Error("Unable to clear conversation.");
        }

        chatArea.innerHTML = `
            <div class="welcome" id="welcome">
                <div class="welcome-icon">✦</div>
                <h1>How can I help you today?</h1>
                <p>Ask me anything. I'm your AI-powered customer support assistant.</p>
            </div>
        `;

        messageInput.value = "";

    } catch (error) {

        addMessage(error.message, "error");

    }

});