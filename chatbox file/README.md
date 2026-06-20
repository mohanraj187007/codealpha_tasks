# 🎓 College Admission FAQ Chatbot — Flask Web App

A beginner-friendly chatbot that answers college admission questions, powered by NLP (TF-IDF + Cosine Similarity) and served via a Flask web server.

---

## 📁 Folder Structure

```
FAQ_Chatbot/
│
├── app.py               ← Flask backend (main server file)
├── faqs.csv             ← Dataset: questions & answers
├── requirements.txt     ← Python libraries to install
├── README.md            ← This guide
│
├── static/
│   ├── style.css        ← All visual styling (glassmorphism dark theme)
│   └── script.js        ← Frontend logic (fetch, typewriter, chips)
│
└── templates/
    └── index.html       ← The chatbot webpage (served by Flask)
```

---

## ⚙️ Step 1 — Check Python Version

Open your terminal (or VS Code terminal) and run:

```bash
python --version
```

You need **Python 3.7 or higher**. If you don't have it, download from https://python.org

---

## 📦 Step 2 — Install Required Libraries

Run this single command to install everything:

```bash
pip install flask pandas nltk scikit-learn
```

Or use the requirements file:

```bash
pip install -r requirements.txt
```

### What each library does:

| Library | Purpose |
|---|---|
| `flask` | Creates the local web server and handles URL routing |
| `pandas` | Reads faqs.csv into a table (DataFrame) |
| `nltk` | Text preprocessing: tokenize, remove stopwords, stem words |
| `scikit-learn` | TF-IDF vectorizer + cosine similarity calculations |

---

## ▶️ Step 3 — Run the Server

Make sure you are **inside the FAQ_Chatbot folder** in your terminal:

```bash
cd FAQ_Chatbot
```

Then start the Flask server:

```bash
python app.py
```

You will see output like this:

```
✓ NLTK loaded — using full NLP pipeline.
✓ Loaded 20 FAQs from faqs.csv

===================================================
   🎓  College Admission FAQ Chatbot — Flask
===================================================
   Server starting...
   Open in browser → http://127.0.0.1:5000/
   Press Ctrl+C to stop the server.
===================================================

 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

---

## 🌐 Step 4 — Open in Browser

Open your web browser and go to:

```
http://127.0.0.1:5000/
```

The chatbot UI will load. You can now type questions!

---

## 💬 Sample Questions to Try

- What are the fees?
- Is hostel available?
- How do I apply?
- What courses are offered?
- Is there a scholarship?
- What documents are required?
- What is the last date to apply?
- Is there an entrance exam?

---

## 🧠 How It Works

```
Browser (index.html)
   │  User types question
   │  fetch() sends POST to /ask
   ▼
Flask (app.py)
   │  Receives JSON: { "question": "What are fees?" }
   │  Preprocesses text (lowercase, stopwords, stemming)
   │  Converts to TF-IDF vector
   │  Computes cosine similarity vs all 20 FAQs
   │  Finds the best matching answer
   │  Returns JSON: { "answer": "The fee is ₹30,000..." }
   ▼
Browser (script.js)
   │  Receives JSON answer
   │  Displays it with typewriter animation
```

### Text Preprocessing
Before comparing questions, the text is cleaned:
- **Lowercase**: `"FEES"` → `"fees"`
- **Remove punctuation**: `"fees??"` → `"fees"`
- **Remove stop words**: `["what","are","fees"]` → `["fees"]`
- **Stemming**: `"fees"` → `"fee"` (base form)

### TF-IDF (Term Frequency – Inverse Document Frequency)
Converts sentences into number vectors. Important/unique words get high scores; common words get low scores.

### Cosine Similarity
Measures how similar two vectors are (0.0 = different, 1.0 = identical). The FAQ with the highest score is returned.

---

## ❓ Troubleshooting

**Problem**: `ModuleNotFoundError: No module named 'flask'`
**Fix**: `pip install flask`

**Problem**: `FileNotFoundError: faqs.csv not found`
**Fix**: Make sure `faqs.csv` is in the **same folder** as `app.py`

**Problem**: Browser shows "This site can't be reached"
**Fix**: Make sure the Flask server is running (`python app.py`)

**Problem**: Port 5000 already in use
**Fix**: Change `port=5000` to `port=5001` in the last line of `app.py`, then visit `http://127.0.0.1:5001/`

**Problem**: NLTK download error on first run
**Fix**: Check your internet connection. NLTK downloads small data files on first use only.

---

## ⚠️ Important: VS Code Live Server vs Flask Server

Do **NOT** open `index.html` directly with VS Code Live Server.
The HTML file uses Flask's `url_for()` and needs Flask's routing to work.

✅ Always run: `python app.py`
✅ Always open: `http://127.0.0.1:5000/`
❌ Do NOT open: `index.html` with Live Server or by double-clicking

---

## 🛑 Stopping the Server

Press `Ctrl + C` in the terminal where Flask is running.