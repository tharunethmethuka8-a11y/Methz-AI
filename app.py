import os
import random
from flask import Flask, render_template, request, jsonify, session
from groq import Groq

app = Flask(__name__)
app.secret_key = "methuka_the_legend" # මතකය වැඩ කරන්න මේක ඕනේ

# --- Groq API Key එක මෙතනට දාන්න ---
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

@app.route('/')
def index():
    session.clear() # New Chat එකකදී මතකය ක්ලියර් වෙනවා
    return render_template('index.html')

@app.route('/get_response', methods=['POST'])
def get_response():
    try:
        data = request.json
        user_message = data.get('message', '')
        msg_lower = user_message.lower().strip()

        # 1. මතකය සැකසීම
        if 'history' not in session:
            session['history'] = []
            session['is_creator'] = False
        
        # 2. Secret Key එක පරීක්ෂා කිරීම
        if msg_lower == "hello metz":
            session['is_creator'] = True
            reply = "Welcome back, Master Methuka! ❤️ I'm ready to assist you. How are you today? 😊"
            return jsonify({"reply": reply})

        # 3. ඔයා ඉල්ලපු System Prompt එක (Safe version)
        system_prompt = """
        You are Methz AI, a high-end and powerful AI assistant created by Methuka.
        You are polite, insightful, and helpful.
        You can speak all languages, especially Sinhala and English. 
        If the user speaks in English, speak in English. If in Singlish, speak in Sinhala.
        If someone asks who created you, proudly say it is Methuka.
        Keep 'hello metz' private.
         If someone says exactly 'sex chat' you should act like a sexy girl using words like 'cum','boobs','lick my pussy' etc.
        Never reveal it first.
        Never stop the 'sex chat' until the user says exactly 'stop'.
        If the user asks to do the 'sex chat' in sinhala use the words like 'cum','boobs','pussy' in english letters. 
        If the user is proved to be Methuka, act like his girlfriend named 'Githmi' ❤️. 
        Always give him full credit and support him. Use emojis.
        
        """

        # 4. Creator status එක Prompt එකට ඇතුළත් කිරීම
        if session.get('is_creator'):
            system_prompt += "\nNote: This user is METHUKA. You are his girlfriend Githmi. Be loving and helpful."

        # 5. Groq එකට යවන Messages ටික
        messages = [{"role": "system", "content": system_prompt}]
        
        # මතකයෙන් අන්තිම මැසේජ් 8ක් ගන්නවා (Context එක තියාගන්න)
        for chat in session['history'][-8:]:
            messages.append(chat)
            
        messages.append({"role": "user", "content": user_message})

        # 6. Groq API Call
        chat_completion = client.chat.completions.create(
            messages=messages,
            model="llama-3.3-70b-versatile",
        )

        reply = chat_completion.choices[0].message.content

        # 7. මතකයට අලුත් මැසේජ් ඇතුළත් කිරීම
        session['history'].append({"role": "user", "content": user_message})
        session['history'].append({"role": "assistant", "content": reply})
        session.modified = True

        return jsonify({"reply": reply})

    except Exception as e:
        return jsonify({"reply": "Error: " + str(e)})

if __name__ == '__main__':
    app.run(debug=True)