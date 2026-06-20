# LinguaBridge – Language Translator

A clean, modern web-based language translator built with Python Flask and vanilla HTML, CSS, and JavaScript. Powered by the free MyMemory Translation API.

---

## Features

- **20+ language pairs** — translate between English, French, German, Spanish, Japanese, Arabic, Tamil, Hindi, and many more
- **Swap languages** — instantly flip source and target languages with a single click
- **Copy to clipboard** — one-click copy of the translated output with visual feedback
- **Text-to-speech** — reads the translation aloud using the browser's built-in Web Speech API
- **Character counter** — live 0 / 500 counter with a warning colour at 90% capacity
- **Keyboard shortcut** — `Ctrl+Enter` triggers translation without reaching for the mouse
- **Loading state** — spinner and disabled button prevent duplicate requests during fetch
- **Error handling** — clear inline error messages for network failures and empty input
- **Fully responsive** — stacks to a single-column layout on mobile

---

## Project Structure

```
translater/
├── app.py              # Flask backend – serves the HTML page
├── README.md           # Project documentation
├── static/
│   ├── style.css       # Design system – CSS variables, layout, animations
│   └── script.js       # All logic – API calls, swap, copy, speak, char counter
└── templates/
    └── index.html      # Markup – header, language selectors, text panels, buttons
```

---

## Getting Started

### Requirements

- Python 3.x
- Flask

### Installation

**Step 1: Install Flask**
```bash
pip install flask
```

**Step 2: Go to the project folder**
```bash
cd translater
```

**Step 3: Run the app**
```bash
python app.py
```

**Step 4: Open in browser**
```
http://127.0.0.1:5002
```

---

## Usage

1. Select a **source language** in the **From** dropdown
2. Select a **target language** in the **To** dropdown
3. Type or paste text (up to 500 characters) into the left panel
4. Click **Translate** or press `Ctrl+Enter`
5. The translation appears in the right panel
6. Use **Copy** to copy it to your clipboard
7. Use **Speak** to hear it read aloud
8. Click the **⇅ swap button** to flip the languages

---

## API

Translation is handled by the **MyMemory Translation API** — a free, no-key-required REST service.

```
GET https://api.mymemory.translated.net/get?langpair=en|ta&q=Hello
```

**Free tier limits:** ~1,000 words/day per IP address.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| Markup | HTML5 |
| Styling | CSS3 – custom properties, Grid, Flexbox |
| Logic | Vanilla JavaScript (ES2017+, async/await) |
| Fonts | Google Fonts – Syne, Inter |
| Translation | MyMemory REST API |
| Speech | Web Speech API (browser built-in) |

---

## License

This project is released under the MIT License.