from nlp_engine import get_response

def chat():
    print("🎓 University Chatbot (CLI) – type quit to exit\n")
    while True:
        user = input("You: ")
        if user.lower() == "quit":
            print("Bot: Goodbye 👋")
            break
        print("Bot:", get_response(user))

if __name__ == "__main__":
    chat()
