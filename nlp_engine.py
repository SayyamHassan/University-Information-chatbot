import json
import random
from rapidfuzz import fuzz
import nltk
from nltk.stem import WordNetLemmatizer

# ------------------ NLTK SETUP ------------------
try:
    nltk.data.find("tokenizers/punkt")
    nltk.data.find("corpora/wordnet")
except LookupError:
    nltk.download("punkt")
    nltk.download("wordnet")
    nltk.download("omw-1.4")

lemmatizer = WordNetLemmatizer()

# ------------------ LOAD INTENTS ------------------
with open("intents.json", "r", encoding="utf-8") as f:
    INTENTS = json.load(f)["intents"]

# ------------------ PREPROCESS ------------------
def preprocess(text):
    tokens = nltk.word_tokenize(text.lower())
    return [lemmatizer.lemmatize(t) for t in tokens if t.isalpha()]

# ------------------ N-GRAMS ------------------
def generate_ngrams(tokens, n=2):
    return [" ".join(tokens[i:i+n]) for i in range(len(tokens)-n+1)]

# ------------------ RESPONSE ENGINE ------------------
def get_response(user_input, intents):
    text = user_input.strip().lower()
    user_tokens = preprocess(text)

    if len(user_tokens) == 0:
        return fallback(intents)

    best_score = 0
    best_responses = None

    # N-grams 1,2,3 for better matching
    ngrams_list = (
        user_tokens +
        generate_ngrams(user_tokens, 2) +
        generate_ngrams(user_tokens, 3)
    )

    for intent in intents:
        for pattern in intent.get("patterns", []):
            pattern_tokens = preprocess(pattern)

            # Token overlap (single words)
            token_score = len(set(user_tokens) & set(pattern_tokens)) * 10

            # N-gram overlap
            ngram_score = 0
            for ng in ngrams_list:
                if ng in generate_ngrams(pattern_tokens, 1):
                    ngram_score += 10
                elif ng in generate_ngrams(pattern_tokens, 2):
                    ngram_score += 20
                elif ng in generate_ngrams(pattern_tokens, 3):
                    ngram_score += 30

            # Fuzzy matching full pattern
            fuzzy_score = fuzz.token_sort_ratio(text, pattern)

            # Fuzzy on joined tokens to catch split words
            joined_input = ''.join(user_tokens)
            joined_pattern = ''.join(pattern_tokens)
            fuzzy_score_joined = fuzz.ratio(joined_input, joined_pattern)

            fuzzy_score = max(fuzzy_score, fuzzy_score_joined)

            # Total score
            total_score = token_score + ngram_score + fuzzy_score

            if total_score > best_score:
                best_score = total_score
                best_responses = intent.get("responses", [])

    # Dynamic threshold based on query length
    threshold = 40 if len(user_tokens) <= 2 else 55
    if best_score >= threshold and best_responses:
        return random.choice(best_responses)

    return fallback(intents)


# ------------------ FALLBACK ------------------
def fallback(intents):
    fb = next((i for i in intents if i.get("tag") == "fallback"), None)
    if fb:
        return random.choice(fb.get("responses", ["Sorry, I didn't understand that."]))
    return "Sorry, I didn't understand that."
