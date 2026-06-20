# =============================================================
# PROJECT  : FAQ Chatbot for College Admissions
# FILE     : faq_chatbot.py
# TOPIC    : Task 2 - NLP Chatbot (Beginner Friendly)
#
# HOW IT WORKS (Simple Version):
#   1. Load 20 FAQs from faqs.csv
#   2. Clean each question (lowercase, remove noise)
#   3. Convert questions to numbers using TF-IDF
#   4. When user asks something, find the most similar FAQ
#   5. Show the best matching answer
# =============================================================


# -------------------------------------------------------
# STEP 1: Import all the libraries we need
# -------------------------------------------------------

import pandas as pd      # Reads and manages the CSV file
import string            # Provides punctuation characters to remove
import sys               # Lets us exit the program cleanly
import re                # Regular expressions — helps clean text

# From scikit-learn (sklearn):
#   TfidfVectorizer    → converts text into numbers
#   cosine_similarity  → measures how similar two texts are
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Try to use NLTK for better preprocessing
# If NLTK is not installed, we fall back to our own simple cleaner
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
    # Fallback stop words list (no NLTK needed)
    STOP_WORDS = {
        'what','is','the','a','an','are','how','can','i','do','does',
        'for','of','to','in','on','at','and','or','be','it','my','me',
        'will','was','were','has','have','had','about','any','some',
        'this','that','with','from','by','as','if','but','not','your'
    }
    USE_NLTK = False
    print("✓ Running without NLTK — using built-in text cleaner.")


# -------------------------------------------------------
# STEP 2: Text Preprocessing Function
# -------------------------------------------------------
# This function cleans a sentence before comparing it.
#
# Why clean text?
#   "What are the FEES??" and "fee structure" should match.
#   But raw text won't match because of uppercase, punctuation,
#   and different word forms (fees vs fee).
#
# Cleaning steps:
#   a) Lowercase     : "FEES"       → "fees"
#   b) Remove punct  : "fees??"     → "fees"
#   c) Tokenize      : "what fees"  → ["what", "fees"]
#   d) Remove stops  : ["what","fees"] → ["fees"]
#   e) Stem (if NLTK): "fees"       → "fee"  (base form)
#   f) Rejoin        : ["fee"]      → "fee"

def preprocess(text):
    """
    Cleans a sentence for better text matching.

    What it does:
      - Makes everything lowercase
      - Removes punctuation and special characters
      - Removes common meaningless words (stop words)
      - Reduces words to their root form (stemming) if NLTK is available

    Example:
      Input : "What are the FEES for the course??"
      Output: "fee cours"  (with NLTK stemming)
      Output: "fees course" (without NLTK)

    Parameter:
        text (str): Any sentence or question

    Returns:
        str: Cleaned version of the text
    """

    # a) Lowercase everything so "FEE" and "fee" are treated the same
    text = text.lower()

    # b) Remove punctuation and keep only letters and spaces
    #    re.sub replaces anything that is NOT a letter or space with nothing
    text = re.sub(r'[^a-z\s]', '', text)

    # c) Split into individual words (tokens)
    #    "fee structure course" → ["fee", "structure", "course"]
    tokens = text.split()

    # d) Remove stop words
    #    Stop words = common words that don't add meaning
    #    Examples: is, the, what, a, are, do, how, ...
    tokens = [word for word in tokens if word not in STOP_WORDS]

    # e) Stemming (if NLTK is available)
    #    Stemming reduces words to their base/root form
    #    Examples:
    #      "fees"       → "fee"
    #      "courses"    → "cours"
    #      "available"  → "avail"
    #      "applying"   → "appli"
    #    This helps match "fees" in user input with "fee" in FAQ
    if USE_NLTK:
        tokens = [stemmer.stem(word) for word in tokens]

    # f) Join tokens back into a single string
    cleaned = ' '.join(tokens)

    return cleaned


# -------------------------------------------------------
# STEP 3: Load the FAQ Dataset from CSV
# -------------------------------------------------------

def load_faqs(filepath='faqs.csv'):
    """
    Reads the CSV file containing questions and answers.

    The CSV file has two columns:
      - question : The FAQ question (e.g. "What is the fee?")
      - answer   : The answer to that question

    Parameter:
        filepath (str): The path to the CSV file

    Returns:
        DataFrame: A table with all FAQ questions and answers
    """

    try:
        # pd.read_csv() reads the file and creates a table
        df = pd.read_csv(filepath)

        # Make sure the file has the correct columns
        required_columns = ['question', 'answer']
        for col in required_columns:
            if col not in df.columns:
                print(f"ERROR: Column '{col}' not found in faqs.csv")
                sys.exit(1)

        # Remove empty rows (rows with no data)
        df = df.dropna()

        print(f"✓ Loaded {len(df)} FAQs from {filepath}")
        return df

    except FileNotFoundError:
        print(f"ERROR: '{filepath}' not found.")
        print("Make sure faqs.csv is in the SAME FOLDER as faq_chatbot.py")
        sys.exit(1)


# -------------------------------------------------------
# STEP 4: Build the TF-IDF Model
# -------------------------------------------------------
# TF-IDF = Term Frequency × Inverse Document Frequency
#
# In simple English:
#   Imagine 20 FAQ questions. The word "fee" appears only in
#   1-2 questions — it's important and specific. The word "is"
#   appears in almost every question — it's not helpful.
#
#   TF-IDF gives HIGH scores to rare-but-important words
#   and LOW scores to very common words.
#
#   The result is a "vector" (list of numbers) for each question.
#   Example: "fee structure" → [0.0, 0.82, 0.0, 0.54, 0.0, ...]
#
# We use ngram_range=(1,2) which means:
#   The model looks at SINGLE words AND pairs of words together.
#   Example: "hostel facility" is treated as one unit.
#   This improves matching accuracy significantly!

def build_tfidf_model(questions):
    """
    Converts all FAQ questions into TF-IDF number vectors.

    Parameters:
        questions (list): List of preprocessed FAQ question strings

    Returns:
        vectorizer   : The trained TF-IDF model (to reuse for user input)
        tfidf_matrix : The number matrix for all FAQ questions
    """

    # TfidfVectorizer settings:
    #   ngram_range=(1,2)  → use single words AND word pairs
    #   min_df=1           → include words that appear at least once
    #   analyzer='word'    → split by words (not characters)
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),   # single words + word pairs for better matching
        analyzer='word',
        min_df=1
    )

    # fit_transform() does two jobs:
    #   fit       = learns the vocabulary of all questions
    #   transform = converts each question into a number vector
    tfidf_matrix = vectorizer.fit_transform(questions)

    return vectorizer, tfidf_matrix


# -------------------------------------------------------
# STEP 5: Find Best Matching FAQ Answer
# -------------------------------------------------------
# Cosine Similarity — the key idea:
#
#   Think of each question as an ARROW pointing in a direction
#   in a multi-dimensional space (one dimension per word).
#
#   If two questions talk about the same topic, their arrows
#   will point in a SIMILAR direction → high cosine similarity.
#
#   Cosine similarity score:
#     1.0 = Exactly same direction = Very similar questions
#     0.5 = Somewhat similar
#     0.0 = Completely different
#
#   We compare the user's question arrow with all 20 FAQ arrows
#   and pick the FAQ with the HIGHEST similarity score.

def find_best_match(user_question, vectorizer, tfidf_matrix, df, threshold=0.05):
    """
    Finds the best FAQ answer for the user's question.

    Parameters:
        user_question (str): The question the user typed
        vectorizer         : The TF-IDF model (trained on FAQs)
        tfidf_matrix       : Number vectors of all FAQ questions
        df                 : The original FAQ dataframe
        threshold (float)  : Minimum similarity score required

    Returns:
        str: The best matching answer, or a helpful message
    """

    # --- Step A: Clean the user's question the same way we cleaned FAQs ---
    cleaned = preprocess(user_question)

    # If cleaning removed everything (e.g. user typed "???")
    if not cleaned.strip():
        return "Please type a proper question. Try asking about fees, hostel, or courses."

    # --- Step B: Convert user question to a TF-IDF vector ---
    # We use transform() (NOT fit_transform) because we want to
    # use the SAME vocabulary learned from the FAQ questions
    user_vector = vectorizer.transform([cleaned])

    # --- Step C: Calculate similarity with all 20 FAQ questions ---
    # cosine_similarity returns a 2D array like:
    #   [[0.0, 0.45, 0.0, 0.82, 0.12, ...]]
    # Each number = similarity score between user Q and that FAQ
    similarity_scores = cosine_similarity(user_vector, tfidf_matrix)

    # similarity_scores[0] = the inner array of 20 scores (one per FAQ)
    scores = similarity_scores[0]

    # --- Step D: Find which FAQ has the HIGHEST similarity ---
    best_index = scores.argmax()   # position of highest score
    best_score = scores[best_index]  # the actual score

    # --- Step E: Check if the best match is good enough ---
    # If the score is too low, the user's question might be
    # completely unrelated to college admissions
    if best_score < threshold:
        return (
            "Sorry, I couldn't find a matching answer.\n"
            "You can ask about:\n"
            "  • Admissions process\n"
            "  • Fees and scholarships\n"
            "  • Hostel and transport\n"
            "  • Courses and duration\n"
            "  • Entrance exams\n"
            "  • Documents required"
        )

    # --- Step F: Return the answer from the best matching FAQ row ---
    return df.iloc[best_index]['answer']


# -------------------------------------------------------
# STEP 6: Print the Welcome Banner
# -------------------------------------------------------

def show_banner():
    """Displays a welcome message when the chatbot starts."""

    print()
    print("=" * 60)
    print("       🎓  COLLEGE ADMISSION FAQ CHATBOT  🎓")
    print("=" * 60)
    print("  I can answer questions about college admissions!")
    print()
    print("  Topics I know about:")
    print("  ✦ Admission process & documents")
    print("  ✦ Fees, scholarships & refund policy")
    print("  ✦ Hostel, transport & sports")
    print("  ✦ Courses, duration & entrance exams")
    print("  ✦ Accreditation & helpline")
    print()
    print("  💡 Tip: Type 'exit' or 'quit' to stop.")
    print("  💡 Tip: Press Ctrl+C to force quit anytime.")
    print("=" * 60)
    print()


# -------------------------------------------------------
# STEP 7: Main Chatbot Loop
# -------------------------------------------------------
# This is the core of the chatbot.
# It repeatedly asks the user a question and shows an answer
# until the user types 'exit'.

def run_chatbot():
    """
    Main function — runs the full chatbot from start to finish.

    Flow:
      1. Show welcome banner
      2. Load FAQs from CSV
      3. Preprocess all FAQ questions
      4. Build TF-IDF model
      5. Loop: ask user → find answer → show answer → repeat
    """

    # Show welcome message
    show_banner()

    # --- Load FAQs ---
    df = load_faqs('faqs.csv')

    # --- Preprocess all FAQ questions ---
    # We do this ONCE at startup so it's fast during conversation
    print("🔄 Processing questions...")
    preprocessed_questions = [preprocess(q) for q in df['question']]

    # --- Build the TF-IDF model ---
    vectorizer, tfidf_matrix = build_tfidf_model(preprocessed_questions)

    print("✅ Chatbot is ready! Start asking questions.\n")
    print("-" * 60)

    # ---- CONVERSATION LOOP ----
    # This keeps running until the user types 'exit'
    while True:

        try:
            # Show prompt and wait for user to type something
            print()
            user_input = input("Ask me something (type 'exit' to quit):\n>> ").strip()

        except KeyboardInterrupt:
            # Handle Ctrl+C gracefully
            print("\n\nGoodbye! Best of luck with your admission! 🎓")
            break

        # --- Check for exit command ---
        if user_input.lower() in ['exit', 'quit', 'bye', 'goodbye', 'q']:
            print("\nGoodbye! Best of luck with your college admission! 🎓\n")
            break

        # --- Check for empty input ---
        if not user_input:
            print("⚠  Please type a question first.")
            continue

        # --- Find and display the best answer ---
        answer = find_best_match(user_input, vectorizer, tfidf_matrix, df)

        # Display the answer in a clear box
        print()
        print("─" * 60)
        print("  📌 Answer:")
        print()
        # Indent the answer with 4 spaces for readability
        for line in answer.split('\n'):
            print(f"  {line}")
        print("─" * 60)


# -------------------------------------------------------
# STEP 8: Entry Point
# -------------------------------------------------------
# This is standard Python.
# __name__ == "__main__" means:
#   "Run this block ONLY when the file is directly executed"
#   (not when it is imported as a module by another script)

if __name__ == "__main__":
    run_chatbot()