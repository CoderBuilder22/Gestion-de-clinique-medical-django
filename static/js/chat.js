document.addEventListener("DOMContentLoaded", function () {
  const messagesContainer = document.getElementById("messages-container");
  const messageForm = document.getElementById("message-form");
  const messageInput = document.getElementById("message-input");
  const sendButton = document.getElementById("send-button");

  if (!messagesContainer || !messageForm) {
    return;
  }

  const messagesUrl = messagesContainer.dataset.url;
  const currentUserId = messagesContainer.dataset.currentUserId;

  let lastMessageId = 0;

  function scrollToBottom() {
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
  }

  function displayMessage(message) {
    const emptyMessage = document.getElementById("empty-message");

    if (emptyMessage) {
      emptyMessage.remove();
    }

    const row = document.createElement("div");

    row.className = "message-row " + (message.is_mine ? "sent" : "received");

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";

    const content = document.createElement("p");
    content.textContent = message.content;

    const timestamp = document.createElement("small");
    timestamp.textContent = message.timestamp;

    bubble.appendChild(content);
    bubble.appendChild(timestamp);
    row.appendChild(bubble);

    messagesContainer.appendChild(row);

    lastMessageId = Math.max(lastMessageId, message.id);

    scrollToBottom();
  }

  async function loadMessages() {
    try {
      const response = await fetch(messagesUrl, {
        method: "GET",
        headers: {
          "X-Requested-With": "XMLHttpRequest",
        },
      });

      if (!response.ok) {
        return;
      }

      const data = await response.json();

      const messages = data.messages;

      messagesContainer.innerHTML = "";

      if (messages.length === 0) {
        const empty = document.createElement("div");

        empty.className = "empty-chat";
        empty.textContent = "No messages yet. Start the conversation!";

        messagesContainer.appendChild(empty);
      } else {
        messages.forEach(function (message) {
          const row = document.createElement("div");

          row.className =
            "message-row " + (message.is_mine ? "sent" : "received");

          const bubble = document.createElement("div");
          bubble.className = "message-bubble";

          const content = document.createElement("p");
          content.textContent = message.content;

          const timestamp = document.createElement("small");
          timestamp.textContent = message.timestamp;

          bubble.appendChild(content);
          bubble.appendChild(timestamp);

          row.appendChild(bubble);
          messagesContainer.appendChild(row);
        });

        lastMessageId = messages[messages.length - 1].id;
      }

      scrollToBottom();
    } catch (error) {
      console.error("Error loading messages:", error);
    }
  }

  messageForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const content = messageInput.value.trim();

    if (!content) {
      return;
    }

    sendButton.disabled = true;

    const formData = new FormData(messageForm);

    try {
      const response = await fetch(messagesUrl, {
        method: "POST",
        body: formData,
        headers: {
          "X-Requested-With": "XMLHttpRequest",
        },
      });

      const data = await response.json();

      if (!response.ok) {
        alert(data.error || "Unable to send message.");
        return;
      }

      displayMessage(data);

      messageInput.value = "";
      messageInput.focus();
    } catch (error) {
      console.error("Error sending message:", error);
      alert("An error occurred while sending the message.");
    } finally {
      sendButton.disabled = false;
    }
  });

  // Load existing messages
  loadMessages();

  // Check for new messages every 3 seconds
  setInterval(loadMessages, 3000);

  scrollToBottom();
});
