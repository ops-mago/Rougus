from flask import Flask, request, jsonify, send_from_directory
import os, json, requests, datetime
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__, static_folder='static')

KB_PATH = 'kb.json'
OPENAI_KEY = os.getenv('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')

# Ensure KB exists
if not os.path.exists(KB_PATH):
    with open(KB_PATH, 'w', encoding='utf-8') as f:
        json.dump({'docs': []}, f, ensure_ascii=False, indent=2)

def load_kb():
    with open(KB_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_kb(kb):
    with open(KB_PATH, 'w', encoding='utf-8') as f:
        json.dump(kb, f, ensure_ascii=False, indent=2)

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json or {}
    message = data.get('message', '')
    topic = data.get('topic', None)
    kb = load_kb()
    # simple retrieval: return docs that contain any word from message (case-insensitive)
    words = [w.lower() for w in message.split() if len(w) > 3]
    retrieved = []
    for doc in kb.get('docs', []):
        text = doc.get('text', '').lower()
        if any(w in text for w in words):
            retrieved.append({'title': doc.get('title'), 'source': doc.get('source'), 'excerpt': text[:800]})
    # If OPENAI_KEY is provided, forward prompt + retrieved to OpenAI (optional)
    if OPENAI_KEY:
        try:
            import openai
            openai.api_key = OPENAI_KEY
            prompt = "Você é um assistente que tem acesso a estes documentos:\n"
            for r in retrieved[:5]:
                prompt += f"TITLE: {r['title']} SOURCE: {r['source']} EXCERPT: {r['excerpt'][:500]}\n---\n"
            prompt += f"Usuário perguntou: {message}\nResponda concisamente em português, usando as fontes quando útil."
            resp = openai.Completion.create(engine='text-davinci-003', prompt=prompt, max_tokens=300)
            answer = resp.choices[0].text.strip()
            return jsonify({'reply': answer, 'retrieved': retrieved})
        except Exception as e:
            print('OpenAI call failed:', e)
    # Fallback: basic answer using retrieved docs or default reply
    if retrieved:
        reply = "Encontrei estes trechos relevantes:\n"
        for r in retrieved[:3]:
            reply += f"- {r['title']} ({r['source']})\n"
        reply += "\nPergunta: " + message
    else:
        reply = "Ainda não sei responder isso. Use o botão 'Envolve' para me ensinar sobre o assunto."
    return jsonify({'reply': reply, 'retrieved': retrieved})

@app.route('/envolve', methods=['POST'])
def envolve():
    data = request.json or {}
    topic = data.get('topic', '')
    depth = data.get('depth', 'leve')  # leve, medio, profundo
    # For prototype: use Wikipedia REST summary and search
    results = []
    try:
        # search
        search_url = f"https://en.wikipedia.org/w/api.php"
        params = {
            'action': 'query',
            'list': 'search',
            'srsearch': topic,
            'format': 'json',
            'srlimit': 5 if depth=='leve' else 10
        }
        r = requests.get(search_url, params=params, timeout=15)
        data = r.json()
        hits = data.get('query', {}).get('search', [])
        for h in hits:
            title = h.get('title')
            # fetch summary
            summ = requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{title}", timeout=15).json()
            extract = summ.get('extract', '')
            doc = {
                'title': title,
                'source': 'wikipedia',
                'url': summ.get('content_urls', {}).get('desktop', {}).get('page', ''),
                'text': extract,
                'fetched_at': datetime.datetime.utcnow().isoformat() + 'Z',
                'confidence': 0.6 if depth=='leve' else 0.8
            }
            results.append(doc)
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500
    # save to KB
    kb = load_kb()
    kb_docs = kb.get('docs', [])
    appended = 0
    for doc in results:
        # avoid duplicates by title
        if not any(d.get('title')==doc.get('title') for d in kb_docs):
            kb_docs.append(doc)
            appended += 1
    kb['docs'] = kb_docs
    save_kb(kb)
    summary = {
        'status': 'done',
        'topic': topic,
        'count_found': len(results),
        'count_added': appended,
        'confidence_avg': sum(d['confidence'] for d in results)/len(results) if results else 0
    }
    return jsonify(summary)

@app.route('/kb', methods=['GET'])
def get_kb():
    kb = load_kb()
    return jsonify(kb)

import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)