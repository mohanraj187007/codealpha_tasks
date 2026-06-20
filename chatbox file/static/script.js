// =============================================================
// FILE     : static/script.js
// PURPOSE  : Handles all interactivity in the chatbot UI
//
// What this file does:
//   1. Listens for the user pressing Send (button or Enter key)
//   2. Displays the user's message in the chat window
//   3. Shows a typing indicator while waiting for a reply
//   4. Sends the question to Flask via fetch() — NO page reload
//   5. Receives the answer as JSON and displays it with a
//      typewriter effect
//   6. Handles the quick-topic chip buttons
// =============================================================


// -------------------------------------------------------
// PART 1: Grab DOM elements we'll use throughout the file
// -------------------------------------------------------
// We store references once here so we don't search the DOM
// every time a function runs (more efficient).

const chatMessages = document.getElementById('chatMessages');  // the scrollable message area
const userInput    = document.getElementById('userInput');     // the text input field
const sendBtn      = document.getElementById('sendBtn');       // the send button
const chips        = document.querySelectorAll('.chip');       // all quick-topic chips


// -------------------------------------------------------
// PART 2: Utility — Scroll to the Latest Message
// -------------------------------------------------------
// Called after every new message so the user always sees
// the bottom of the chat (most recent content).

function scrollToBottom() {
  // setTimeout(0) defers until after the DOM has updated
  setTimeout(() => {
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }, 0);
}


// -------------------------------------------------------
// PART 3: Add a User Message to the Chat
// -------------------------------------------------------

function addUserMessage(text) {
  // Build the message row HTML
  const div = document.createElement('div');
  div.className = 'message user-message';
  div.innerHTML = `
    <div class="bubble user-bubble">${escapeHtml(text)}</div>
    <div class="avatar user-avatar">🧑</div>
  `;
  chatMessages.appendChild(div);
  scrollToBottom();
}


// -------------------------------------------------------
// PART 4: Show / Hide Typing Indicator
// -------------------------------------------------------
// Three bouncing dots appear while the bot processes.

function showTypingIndicator() {
  const div = document.createElement('div');
  div.className = 'message bot-message';
  div.id        = 'typingIndicator';  // id so we can remove it later
  div.innerHTML = `
    <div class="avatar bot-avatar">🎓</div>
    <div class="bubble bot-bubble">
      <div class="typing-indicator">
        <span></span><span></span><span></span>
      </div>
    </div>
  `;
  chatMessages.appendChild(div);
  scrollToBottom();
}

function hideTypingIndicator() {
  const indicator = document.getElementById('typingIndicator');
  if (indicator) indicator.remove();
}


// -------------------------------------------------------
// PART 5: Add a Bot Message with Typewriter Effect
// -------------------------------------------------------
// Instead of appearing all at once, the bot's answer
// is "typed out" character by character. This feels more
// natural and gives the user time to start reading.

function addBotMessage(text) {
  // Create the message row (bubble starts empty)
  const div = document.createElement('div');
  div.className = 'message bot-message';
  div.innerHTML = `
    <div class="avatar bot-avatar">🎓</div>
    <div class="bubble bot-bubble">
      <span class="answer-text"></span>
    </div>
  `;
  chatMessages.appendChild(div);

  // Reference to the <span> where we'll type characters
  const span = div.querySelector('.answer-text');

  // Typewriter loop:
  // We iterate through each character and add it with a delay
  let index = 0;
  const speed = 14; // milliseconds per character (lower = faster)

  function typeNext() {
    if (index < text.length) {
      span.textContent += text[index]; // add one character
      index++;
      scrollToBottom();                 // keep scroll at bottom as text grows
      setTimeout(typeNext, speed);      // schedule next character
    }
    // When done typing, re-enable the input
    else {
      setInputEnabled(true);
    }
  }

  typeNext(); // kick off the animation
}


// -------------------------------------------------------
// PART 6: Enable / Disable Input While Waiting
// -------------------------------------------------------
// We disable the input and send button while the bot is
// typing so the user can't send another message mid-flight.

function setInputEnabled(enabled) {
  userInput.disabled  = !enabled;
  sendBtn.disabled    = !enabled;
  if (enabled) {
    userInput.focus();   // return focus to input when ready
  }
}


// -------------------------------------------------------
// PART 7: Security — Escape HTML Special Characters
// -------------------------------------------------------
// Never inject user text as raw HTML — this prevents XSS attacks.
// e.g. if a user types <script>alert('hack')</script>
// it should display as text, not execute as code.

function escapeHtml(text) {
  const map = { '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#039;' };
  return text.replace(/[&<>"']/g, ch => map[ch]);
}


// -------------------------------------------------------
// PART 8: Core — Send Message to Flask and Show Answer
// -------------------------------------------------------
// This is the main function. It:
//   1. Reads the user's typed question
//   2. Adds it to the chat as a user message
//   3. Shows typing indicator
//   4. Sends a POST request to Flask /ask endpoint
//   5. Receives the JSON answer
//   6. Removes typing indicator and shows the answer

async function sendMessage() {
  // Read and trim the user's input
  const question = userInput.value.trim();

  // Don't send empty messages
  if (!question) return;

  // Clear the input field immediately
  userInput.value = '';

  // Disable input while waiting for a reply
  setInputEnabled(false);

  // Show the user's message in the chat
  addUserMessage(question);

  // Show the "bot is typing" animation
  showTypingIndicator();

  // ── Fetch: send question to Flask ──────────────────────
  // fetch() is the modern JavaScript way to make HTTP requests.
  // It is ASYNCHRONOUS — the page does NOT freeze or reload.
  // We use 'await' to pause this function until the response arrives.

  try {
    const response = await fetch('/ask', {
      method: 'POST',                    // HTTP POST request
      headers: {
        'Content-Type': 'application/json'  // tell Flask we're sending JSON
      },
      body: JSON.stringify({ question })    // send: { "question": "..." }
    });

    // Parse the JSON response from Flask
    // Flask sends back: { "answer": "The fee is ₹30,000..." }
    const data = await response.json();

    // Remove typing indicator, then show the answer
    hideTypingIndicator();
    addBotMessage(data.answer || "Sorry, I couldn't get an answer. Please try again.");

  } catch (error) {
    // Network error or Flask server is down
    console.error('Fetch error:', error);
    hideTypingIndicator();
    addBotMessage("⚠️ Could not reach the server. Make sure Flask is running with: python app.py");
    setInputEnabled(true);
  }
}


// -------------------------------------------------------
// PART 9: Event Listeners
// -------------------------------------------------------

// Listen for click on the Send button
sendBtn.addEventListener('click', sendMessage);

// Listen for Enter key press in the input field
// (Shift+Enter is ignored — could be used for multiline in future)
userInput.addEventListener('keydown', function(event) {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault();   // prevent form submit / newline
    sendMessage();
  }
});

// Quick-topic chips: clicking a chip fills the input and sends
chips.forEach(chip => {
  chip.addEventListener('click', function() {
    const question = this.getAttribute('data-q'); // read the preset question
    userInput.value = question;                    // put it in the input
    sendMessage();                                 // send immediately
  });
});


// -------------------------------------------------------
// PART 10: Focus Input on Page Load
// -------------------------------------------------------
// So the user can start typing right away without clicking.

window.addEventListener('load', () => {
  userInput.focus();
});