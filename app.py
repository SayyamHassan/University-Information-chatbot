from flask import Flask, render_template, request, jsonify
from nlp_engine import get_response, INTENTS

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_msg = request.json.get("message", "")
    response = get_response(user_msg, INTENTS)
    return jsonify({"response": response})

if __name__ == "__main__":
    app.run(debug=True)
