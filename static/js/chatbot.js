
document.addEventListener("DOMContentLoaded", function () {

    const chatbot = document.getElementById("chatbot");
    const chatForm = document.getElementById("chat-form");
    const messageInput = document.getElementById("message-input");
    const messagesContainer = document.getElementById("chat-messages");
    const welcomeMessage = document.getElementById("welcome-message");
    const typingIndicator = document.getElementById("typing-indicator");
    const sendButton = document.getElementById("send-btn");
    const newChatButton = document.getElementById("new-chat");

    const sendUrl = chatbot.dataset.sendUrl;

    let sessionId = null;

    function scrollToBottom() {
        const body = document.querySelector(".chatbot-body");
        body.scrollTop = body.scrollHeight;
    }

    function addMessage(message, sender) {

        welcomeMessage.style.display = "none";

        const messageElement = document.createElement("div");
        messageElement.className = `message ${sender}`;

        const avatar = document.createElement("div");
        avatar.className = "message-avatar";
        avatar.textContent = sender === "patient" ? "👤" : "✚";

        const content = document.createElement("div");
        content.className = "message-content";

        // Use textContent to prevent HTML injection.
        content.textContent = message;

        messageElement.appendChild(avatar);
        messageElement.appendChild(content);

        messagesContainer.appendChild(messageElement);

        scrollToBottom();
    }

    function getCSRFToken() {
        return document.querySelector(
            '[name=csrfmiddlewaretoken]'
        ).value;
    }

    async function sendMessage(message) {

        if (!message.trim()) return;

        addMessage(message, "patient");

        messageInput.value = "";
        messageInput.style.height = "auto";

        sendButton.disabled = true;
        typingIndicator.classList.add("active");

        try {

            const response = await fetch(sendUrl, {
                method: "POST",

                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": getCSRFToken()
                },

                body: JSON.stringify({
                    message: message,
                    session_id: sessionId
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || "Something went wrong.");
            }

            sessionId = data.session_id;

            addMessage(data.answer, "bot");

        } catch (error) {

            addMessage(
                "Error: " + error.message,
                "bot"
            );

        } finally {

            typingIndicator.classList.remove("active");
            sendButton.disabled = false;
            messageInput.focus();

        }
    }

    chatForm.addEventListener("submit", function (event) {

        event.preventDefault();

        const message = messageInput.value.trim();

        if (message) {
            sendMessage(message);
        }

    });

    messageInput.addEventListener("input", function () {

        this.style.height = "auto";

        this.style.height =
            Math.min(this.scrollHeight, 120) + "px";

    });

    messageInput.addEventListener("keydown", function (event) {

        if (event.key === "Enter" && !event.shiftKey) {

            event.preventDefault();
            chatForm.requestSubmit();

        }

    });

    document.querySelectorAll(".suggestion-btn").forEach(button => {

        button.addEventListener("click", function () {

            sendMessage(this.textContent.trim());

        });

    });

    newChatButton.addEventListener("click", function () {

        sessionId = null;

        messagesContainer.innerHTML = "";

        welcomeMessage.style.display = "block";

        messageInput.value = "";
        messageInput.focus();

    });

});
