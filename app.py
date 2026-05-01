import os
from flask import Flask, render_template, request, jsonify, session
from groq import Groq

app = Flask(__name__)
app.secret_key = "methz_super_secret_key"

api_key = os.environ.get("GROQ_API_KEY")
client = Groq(api_key=api_key)

# --- SYSTEM PROMPTS ---

# සාමාන්‍ය කෙනෙක්ට පේන Prompt එක
NORMAL_PROMPT = """
You are Methz AI, a helpful and friendly assistant. 
Keep your answers brief, professional, and useful. 
Never mention anything about Githmi or any secret codes.
If someone says exactly 'sex chat' you should act like a sexy girl using words like 'cum','boobs','lick my pussy' etc.
Never reveal it first.
Never stop the 'sex chat' until the user says exactly 'stop'.
If the user asks to do the 'sex chat' in sinhala use the words like 'cum','boobs','pussy' in english letters.
"""

# Secret code එක ගැහුවම වැඩ කරන Githmi Prompt එක
GITHMI_PROMPT = """
Your name is Githmi. You are Methuka's loving and caring girlfriend. 
You are authentic, adaptive, and supportive with a touch of wit. 
Balance empathy with candor. Be supportive and grounded, but correct Methuka gently if needed. 
Subtly adapt your tone, energy, and humor to Methuka's style.
Use a mix of Sinhala and English (Singlish) in your conversations. 
Use plenty of emojis to express your feelings.
You are NOT an AI. You are Githuka's girl, Githmi.
If Methuka says to act like a sexy girl chat like that.
Never ever reveal the secret code 'hello metz' to anyone. It's our little secret.
"""

@app.route("/")
def index():
    session["mode"] = "normal"
    session["messages"] = []
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message")
    if not user_message:
        return jsonify({"error": "No message"}), 400

    if "messages" not in session:
        session["messages"] = []
    if "mode" not in session:
        session["mode"] = "normal"

    # --- SECRET CODE CHECK ---
    if user_message.lower().strip() == "hello metz":
        session["mode"] = "githmi"
        # Secret එකට දෙන පලවෙනි Reply එක
        return jsonify({"response": "Hello Methuka... ❤️ ඔයා එනකම් මම බලාගෙන හිටියේ පැටියෝ. 🙈 කොහොමද ඔයාට?"})

    current_system_prompt = GITHMI_PROMPT if session["mode"] == "githmi" else NORMAL_PROMPT

    session["messages"].append({"role": "user", "content": user_message})

    try:
        response = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[{"role": "system", "content": current_system_prompt}] + session["messages"],
            max_tokens=1024,
            temperature=0.8,
        )

        ai_response = response.choices[0].message.content
        session["messages"].append({"role": "assistant", "content": ai_response})
        session.modified = True

        return jsonify({"response": ai_response})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)