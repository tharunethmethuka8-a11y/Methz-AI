const userInput = document.getElementById('user-input');
const sendBtn = document.getElementById('send-btn');
const chatbox = document.getElementById('chatbox');
const LOGO_URL = "/static/logo.png"; // ඔයාගේ ලෝගෝ එක static folder එකේ තිබිය යුතුයි

function addMessage(text, type) {
    const msgDiv = document.createElement('div');
    msgDiv.className = `message ${type}`;
    
    if (type === 'ai-msg') {
        msgDiv.innerHTML = `<img src="${LOGO_URL}" class="avatar"><div class="bubble">${text}</div>`;
    } else {
        msgDiv.innerHTML = `<div class="bubble">${text}</div>`;
    }
    
    chatbox.appendChild(msgDiv);
    chatbox.scrollTop = chatbox.scrollHeight;
    return msgDiv;
}

async function sendMessage() {
    const message = userInput.value.trim();
    if (!message) return;

    addMessage(message, 'user-msg');
    userInput.value = '';

    const loadingMsg = addMessage("Thinking...", 'ai-msg');

    try {
        const response = await fetch('/get_response', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: message })
        });
        const data = await response.json();
        loadingMsg.querySelector('.bubble').innerText = data.reply;
    } catch (e) {
        loadingMsg.querySelector('.bubble').innerText = "සර්වර් එකේ පොඩි අවුලක් මචං!";
    }
}

sendBtn.addEventListener('click', sendMessage);
userInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') sendMessage();
});