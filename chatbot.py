import openai
import json
import os
from PyPDF2 import PdfReader

openai.api_key = os.getenv("OPENAI_API_KEY")

MAX_MESSAGES = 20

class Chatbot:
    def __init__(self):
        self.memory_file = "memory.json"
        self.brain_file = "brain.json"

        self.conversation = self.load_json(self.memory_file)
        self.brain = self.load_json(self.brain_file)

    def load_json(self, file):
        if os.path.exists(file):
            with open(file, "r") as f:
                return json.load(f)
        return {}

    def save_json(self, file, data):
        with open(file, "w") as f:
            json.dump(data, f, indent=2)

    def learn(self, message):
        # 🧠 apprentissage simple
        if "je m'appelle" in message.lower():
            name = message.split("je m'appelle")[-1].strip()
            self.brain["name"] = name

        if "j'aime" in message.lower():
            self.brain["likes"] = message

        self.save_json(self.brain_file, self.brain)

    def read_pdf(self, path):
        try:
            reader = PdfReader(path)
            text = ""
            for page in reader.pages:
                text += page.extract_text()
            return text[:3000]
        except:
            return "Erreur lecture PDF."

    def ask(self, message):

        # RESET
        if message.lower() == "reset":
            self.conversation = []
            self.save_json(self.memory_file, self.conversation)
            return "Mémoire effacée."

        # 📄 commande PDF
        if message.startswith("pdf:"):
            path = message.replace("pdf:", "").strip()
            content = self.read_pdf(path)
            message = f"Voici un document:\n{content}\n\nRésume-le."

        # 🧠 apprendre
        self.learn(message)

        # injecter mémoire utilisateur
        system_memory = f"Infos utilisateur connues: {self.brain}"

        messages = [
            {"role": "system", "content": "Tu es une IA intelligente et empathique."},
            {"role": "system", "content": system_memory}
        ] + self.conversation[-MAX_MESSAGES:]

        messages.append({"role": "user", "content": message})

        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=messages
        )

        reply = response.choices[0].message.content

        self.conversation.append({"role": "user", "content": message})
        self.conversation.append({"role": "assistant", "content": reply})

        self.save_json(self.memory_file, self.conversation)

        return reply