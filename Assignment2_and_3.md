# Assignment 2

## 1. How I Rate Myself

| Area | Rating |
|---|---|
| LLM | B |
| Deep Learning | B |
| AI | B |
| ML | B |

---

## 2. Building a Chatbot on an LLM

A chatbot isn't just "send the question to the model and show the reply." On its own, the model doesn't know your data, forgets the conversation, and sometimes makes things up. So you build a few pieces around it.

```
User → Chat UI → Backend → Memory + Document Search + Tools → Prompt → LLM → Answer
```

- **Chat UI** – where the user types, like a website or an app.
- **Backend** – a simple API that takes the message and passes it along.
- **LLM** – the brain, for example GPT, Claude or Llama.
- **Memory** – keeps the recent chat so the bot remembers what was said.
- **Document search (RAG)** – our documents are stored in a vector database. When a question comes in, we pull out the most relevant parts and give them to the model, so it answers from real information.
- **Tools** – lets the bot fetch live data, like order status or weather.
- **Guardrails** – stop harmful inputs and make the bot say "I don't know" instead of guessing.

**My approach:** start with a clear use case, load the documents into a vector database, get a simple question → search → answer flow working, then add memory, tools and safety checks. Test it with real questions and keep improving.

---

## 3. Vector Databases

An embedding model turns text into a list of numbers called a vector. Text with a similar meaning gets similar numbers. A vector database stores these and quickly finds the ones closest to your question.

So a search for "cheap laptop for college" can find "budget notebook for students", even though the words are different. This is what powers document search in chatbots, recommendations and semantic search.

Popular options are **Pinecone** (cloud, easy), **Qdrant** (open source, fast), **ChromaDB** (simple, good for prototypes), **Milvus** (very large scale) and **pgvector** (inside PostgreSQL).

**My example:** a hospital wants a chatbot that helps doctors search their medical guidelines. The data is private and must stay on the hospital's own servers.

**I'd pick Qdrant**, because:
- it's open source and can run on the hospital's own servers, so the data stays private
- it can filter results, for example "only cardiology, only the latest version"
- it's fast and easy to set up

Pinecone is cloud-only, so it doesn't fit here, and ChromaDB is better suited to small projects than to a hospital.

---

# Assignment 3

## Project I'm Proud Of: AI Assistant

**Link:** https://github.com/chandu15781/Test-AI-Assistant

**Why it's hard:**
1. LLMs can sound confident even when they're wrong, so making the answers reliable took a lot of testing.
2. It has to remember the conversation while staying fast and within the model's limits.
3. Connecting it to real tools means handling errors and unexpected inputs so it works every time, not just in a demo.
