import json
import random
from rapidfuzz import fuzz
import nltk
from nltk.stem import WordNetLemmatizer

try:
    nltk.data.find("tokenizers/punkt")
    nltk.data.find("corpora/wordnet")
except LookupError:
    nltk.download("punkt")
    nltk.download("wordnet")
    nltk.download("omw-1.4")

lemmatizer = WordNetLemmatizer()

with open("intents.json", "r", encoding="utf-8") as f:
    INTENTS = json.load(f)["intents"]

def preprocess(text):
    tokens = nltk.word_tokenize(text.lower())
    return [lemmatizer.lemmatize(t) for t in tokens if t.isalpha()]

def generate_ngrams(tokens, n=2):
    return [" ".join(tokens[i:i+n]) for i in range(len(tokens)-n+1)]

def fallback(intents):
    fb = next((i for i in intents if i.get("tag") == "fallback"), None)
    
    if fb:
        response_text = random.choice(fb.get("responses", ["Sorry, I didn't understand that. Can you rephrase?"]))
        quick_replies = fb.get("quick_replies", [])
    else:
        response_text = "Sorry, I didn't understand that. I need more specific training data."
        quick_replies = []
    
    return {
        "response": response_text,
        "quick_replies": quick_replies
    }

def get_full_response_data(user_input, intents):
    text = user_input.strip().lower()
    user_tokens = preprocess(text)

    if len(user_tokens) == 0:
        return fallback(intents)

    best_score = 0
    best_intent = None  

    ngrams_list = (
        user_tokens +
        generate_ngrams(user_tokens, 2) +
        generate_ngrams(user_tokens, 3)
    )

    for intent in intents:
        for pattern in intent.get("patterns", []):
            pattern_tokens = preprocess(pattern)

          
            token_score = len(set(user_tokens) & set(pattern_tokens)) * 10

           
            ngram_score = 0
            for ng in ngrams_list:
                if ng in pattern_tokens:
                    ngram_score += 10
                elif ng in generate_ngrams(pattern_tokens, 2):
                    ngram_score += 20
                elif ng in generate_ngrams(pattern_tokens, 3):
                    ngram_score += 30

            fuzzy_score = fuzz.token_sort_ratio(text, pattern)

          
            joined_input = ''.join(user_tokens)
            joined_pattern = ''.join(pattern_tokens)
            fuzzy_score_joined = fuzz.ratio(joined_input, joined_pattern)

            fuzzy_score = max(fuzzy_score, fuzzy_score_joined)

            total_score = token_score + ngram_score + fuzzy_score

            if total_score > best_score:
                best_score = total_score
                best_intent = intent 

    threshold = 40 if len(user_tokens) <= 2 else 55
    
    if best_score >= threshold and best_intent:
        return {
            "response": random.choice(best_intent.get("responses", ["No response found."])),
            "quick_replies": best_intent.get("quick_replies", [])
        }

 
    return fallback(intents)