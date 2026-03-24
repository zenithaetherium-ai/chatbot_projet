from flask import Flask, render_template, request, jsonify
from chatbot import Chatbot

app = Flask(__name__)
bot = Chatbot()

# 🧠 personnalité
bot.set_personality(
    "Tu es une IA très intelligente, calme, empathique et claire. "
    "Tu aides les humains à comprendre profondément et à avancer."
)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()

    if not data or "message" not in data:
        return jsonify({"reply": "Message vide."})

    user_message = data["message"]
    reply = bot.ask(user_message)

    return jsonify({"reply": reply})

if __name__ == "__main__":
    app.run(debug=True)