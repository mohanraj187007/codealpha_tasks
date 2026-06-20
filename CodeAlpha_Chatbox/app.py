# =============================================================
# PROJECT  : FAQ Chatbot Web App — Flask Backend
# FILE     : app.py
# =============================================================
# This file does everything on the SERVER side:
#   1. Starts a local web server on http://127.0.0.1:5000/
#   2. Serves the HTML page to your browser
#   3. Receives questions from the frontend (via fetch / AJAX)
#   4. Processes the question using NLP
#   5. Returns the best answer as JSON
# =============================================================


# -------------------------------------------------------
# PART 1: Imports
# -------------------------------------------------------

from flask import Flask, request, jsonify, render_template
# Flask      → the web framework
# request    → reads incoming data (the user's question)
# jsonify    → converts Python dict → JSON string for the browser
# render_template → serves the HTML file from /templates/

import pandas as pd          # Reads faqs.csv
import re                     # Text cleaning with regex
import sys                    # Clean program exit on error

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
# TfidfVectorizer  → converts text to numbers
# cosine_similarity → measures how similar two texts are

# Try loading NLTK for better text preprocessing
try:
    import nltk
    nltk.download('punkt',     quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('punkt_tab', quiet=True)
    from nltk.corpus import stopwords
    from nltk.stem import PorterStemmer

    STOP_WORDS = set(stopwords.words('english'))
    stemmer    = PorterStemmer()
    USE_NLTK   = True
    print("✓ NLTK loaded — using full NLP pipeline.")

except Exception:
    # If NLTK isn't installed, use a simple built-in word list
    STOP_WORDS = {
        'what','is','the','a','an','are','how','can','i','do','does',
        'for','of','to','in','on','at','and','or','be','it','my','me',
        'will','was','were','has','have','had','about','any','some',
        'this','that','with','from','by','as','if','but','not','your'
    }
    USE_NLTK = False
    print("✓ Running without NLTK — using built-in text cleaner.")


# -------------------------------------------------------
# PART 2: Create the Flask App
# -------------------------------------------------------

# Flask(__name__) creates the web application object.
# __name__ tells Flask where to look for templates/ and static/ folders.
app = Flask(__name__)


# -------------------------------------------------------
# PART 3: Text Preprocessing
# -------------------------------------------------------
# Cleans text before comparing it.
# "What are the FEES??" and "fee structure" should match.

def preprocess(text):
    """
    Cleans and normalizes a sentence for NLP comparison.

    Steps:
      a) Lowercase      : "FEES" → "fees"
      b) Remove punct   : "fees??" → "fees"
      c) Split to words : "fee structure" → ["fee", "structure"]
      d) Remove stops   : removes "what", "is", "the", etc.
      e) Stem (NLTK)    : "fees" → "fee", "courses" → "cours"
      f) Rejoin         : ["fee"] → "fee"
    """
    text   = text.lower()
    text   = re.sub(r'[^a-z\s]', '', text)
    tokens = text.split()
    tokens = [w for w in tokens if w not in STOP_WORDS]

    if USE_NLTK:
        tokens = [stemmer.stem(w) for w in tokens]

    return ' '.join(tokens)


# -------------------------------------------------------
# PART 4: Load FAQ Data and Build TF-IDF Model
# -------------------------------------------------------
# We load the CSV and build the model ONCE when the server starts.
# This keeps responses fast — no reloading on every question.

def load_and_build():
    """
    Loads faqs.csv and builds the TF-IDF model.

    Returns:
        df           → the full FAQ table (questions + answers)
        vectorizer   → the trained TF-IDF model
        tfidf_matrix → number vectors for all FAQ questions
    """
    try:
        df = pd.read_csv('faqs.csv').dropna()
        print(f"✓ Loaded {len(df)} FAQs from faqs.csv")
    except FileNotFoundError:
        print("ERROR: faqs.csv not found. Place it in the same folder as app.py")
        sys.exit(1)

    # Preprocess every FAQ question once
    cleaned_questions = [preprocess(q) for q in df['question']]

    # Build TF-IDF model
    # ngram_range=(1,2) → uses single words AND word pairs
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), analyzer='word', min_df=1)
    tfidf_matrix = vectorizer.fit_transform(cleaned_questions)

    return df, vectorizer, tfidf_matrix


# Build everything when the server starts
df, vectorizer, tfidf_matrix = load_and_build()


# -------------------------------------------------------
# PART 5: Answer-Finding Logic
# -------------------------------------------------------

def find_best_match(user_question, threshold=0.05):
    """
    Finds the best FAQ answer for a user's question.

    How it works:
      1. Clean the user's question
      2. Convert it to a TF-IDF vector
      3. Compare it with all FAQ vectors using cosine similarity
      4. Return the answer with the highest similarity score

    Parameters:
        user_question (str)  : raw question from the browser
        threshold     (float): minimum score to count as a match

    Returns:
        dict: {"answer": "...", "score": 0.82}
    """
    cleaned = preprocess(user_question)

    # If cleaning removed everything (e.g. "???")
    if not cleaned.strip():
        return {
            "answer": "Please type a proper question. Try asking about fees, hostel, courses, or admissions.",
            "score": 0
        }

    # Convert user question to TF-IDF vector using the SAME vocabulary
    user_vector = vectorizer.transform([cleaned])

    # Calculate cosine similarity against all FAQ questions
    scores      = cosine_similarity(user_vector, tfidf_matrix)[0]
    best_index  = scores.argmax()
    best_score  = float(scores[best_index])

    # If score is too low, the question is probably off-topic
    if best_score < threshold:
        return {
            "answer": (
                "Sorry, I couldn't find a matching answer.\n\n"
                "You can ask about:\n"
                "• Admissions process\n"
                "• Fees and scholarships\n"
                "• Hostel and transport\n"
                "• Courses and duration\n"
                "• Entrance exams\n"
                "• Documents required"
            ),
            "score": best_score
        }

    return {
        "answer": df.iloc[best_index]['answer'],
        "score":  round(best_score, 4)
    }


# -------------------------------------------------------
# PART 6: Flask Routes
# -------------------------------------------------------
# A "route" maps a URL path to a Python function.

# --- Route 1: Serve the main chatbot page ---
@app.route('/')
def index():
    """
    When someone visits http://127.0.0.1:5000/
    Flask looks in the templates/ folder for index.html
    and sends it to the browser.
    """
    return render_template('index.html')


# --- Route 2: Handle incoming questions from the frontend ---
@app.route('/ask', methods=['POST'])
def ask():
    """
    The browser sends a POST request to /ask with a JSON body:
        { "question": "What are the fees?" }

    This function:
      1. Reads that question
      2. Finds the best answer
      3. Returns JSON back to the browser:
        { "answer": "The fee ranges from ₹30,000 to ₹1,00,000 per year." }
    """
    # Read the JSON body sent by the browser
    data     = request.get_json()
    question = data.get('question', '').strip()

    # If the user sent an empty message
    if not question:
        return jsonify({"answer": "Please type a question first."})

    # Find the best answer
    result = find_best_match(question)

    # Send back JSON
    return jsonify({"answer": result["answer"]})


# -------------------------------------------------------
# PART 7: Start the Server
# -------------------------------------------------------

if __name__ == '__main__':
    print()
    print("=" * 55)
    print("   🎓  College Admission FAQ Chatbot — Flask")
    print("=" * 55)
    print("   Server starting...")
    print("   Open in browser → http://127.0.0.1:5000/")
    print("   Press Ctrl+C to stop the server.")
    print("=" * 55)
    print()

    # debug=True → auto-restarts server when you edit app.py
    #              shows detailed errors in the browser
    # host='127.0.0.1' → only accessible from your own computer
    # port=5000        → the URL port number
    app.run(debug=True, host='127.0.0.1', port=5000)