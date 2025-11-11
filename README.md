# AI "Envolve" Prototype

Protótipo minimal de um agente que começa com conhecimento mínimo e cresce usando o botão **Envolve**.
Este projeto é um ponto de partida para testar e desenvolver a ideia.  

## O que inclui
- Backend (Flask): `app.py` — endpoints `/chat` e `/envolve`.
- Frontend simples: `static/index.html` com botão "Envolve".
- KB local: `kb.json` (armazena documentos indexados).
- `requirements.txt` com dependências opcionais.
- `run.sh` script para rodar localmente.

## Como usar (local)
1. Instale Python 3.10+.
2. Crie um virtualenv:
   ```bash
   python -m venv venv
   source venv/bin/activate   # Linux/macOS
   venv\Scripts\activate    # Windows (PowerShell)
   ```
3. Instale dependências:
   ```bash
   pip install -r requirements.txt
   ```
   *Obs:* O app funciona sem API de terceiros; para respostas LLM melhores, configure `OPENAI_API_KEY` no ambiente (opcional).
4. Rode:
   ```bash
   bash run.sh
   ```
   Acesse `http://127.0.0.1:5000` no navegador.

## Como funciona
- **Chat**: envia mensagens para `/chat`. Se `OPENAI_API_KEY` estiver configurada, o app usará a API da OpenAI (opcional). Caso contrário, usa apenas a KB local para responder.
- **Envolve**: ao clicar, o frontend chama `/envolve` com `topic` e `depth`.
  - `leve`: consulta a API da Wikipédia (sem chave) e armazena resumos.
  - `medio` e `profundo`: atualmente fazem múltiplas consultas à Wikipédia; servem como placeholders para futuras integrações com APIs de busca (Bing, News, arXiv, etc).
- Documentos extraídos são salvos em `kb.json` com metadados (source, date, confidence).

## Limitações e próximas etapas
- Este é um protótipo educativo: o "aprendizado" é apenas armazenamento + recuperação (RAG-like), **não** treina pesos do modelo automaticamente.
- Para evolução real: integrar Vector DB, embeddings, moderação, e pipeline de curadoria humana.
- Proteja suas chaves de API e siga políticas de uso das fontes.

Se quiser, eu posso:
- Gerar uma versão com suporte a Pinecone/Weaviate.
- Adicionar embedding com OpenAI/ sentence-transformers.
- Adicionar fila (Celery / RQ) para jobs do Envolve.