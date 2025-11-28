from nlp_engine import get_full_response_data, INTENTS 

def chat():
    print("🎓 University Chatbot (CLI) – type quit to exit\n")
    
    
    while True:
        user = input("You: ")
        if user.lower() == "quit":
            print("Bot: Goodbye 👋")
            break
        
        response_data = get_full_response_data(user, INTENTS) 
        
        bot_response_text = response_data.get("response", "Error: Could not get response text.")
        print("Bot:", bot_response_text)

        quick_replies = response_data.get("quick_replies")
        
        if quick_replies:
            print("\nSuggested Actions:")
            
            for i, reply in enumerate(quick_replies, 1):
                print(f"  [{i}] {reply['title']}") 
            
            print("\n") 
if __name__ == "__main__":


    chat()