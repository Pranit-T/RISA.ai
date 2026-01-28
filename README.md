# 🧠 RISA.ai (Raw Input Structured Agent)

![RISA Dashboard](path/to/your/screenshot.png) **

**RISA.ai** is an autonomous intelligence agent designed to filter signal from noise. It ingests raw text streams, uses vector embeddings to cluster related concepts, and utilizes Large Language Models (LLMs) to categorize and name emerging narratives in real-time.

Built with a **FastAPI** backend and a **React** frontend, RISA features a high-fidelity "Glassmorphism" UI that visualizes the AI's decision-making process live.

## 🚀 Key Features

* **🕵️‍♂️ Autonomous Pattern Recognition:** Automatically links related texts using **FAISS** vector search and **SentenceTransformers**.
* **🤖 AI-Powered Categorization:** Uses **Groq (Llama-3.3-70b)** to intelligently tag and summarize content (e.g., Finance, Tech, Personal).
* **📊 Live Analysis Dashboard:** A cyberpunk-themed dashboard showing active narratives, noise reduction stats, and a real-time audit log of AI decisions.
* **🧠 Persistent Memory:** Stores embeddings and narrative clusters in **MySQL**, allowing the agent to "remember" context across sessions.
* **🎨 Sci-Fi UI/UX:** A responsive, glassmorphism interface built with React and custom CSS variables.

## 🛠️ Tech Stack

### **Backend (Python)**
* **Framework:** FastAPI (Uvicorn server)
* **AI & ML:** * `sentence-transformers` (all-MiniLM-L6-v2) for embeddings
    * `faiss-cpu` for high-performance vector similarity search
    * `groq` SDK for LLM inference
* **Database:** MySQL (via `mysql-connector-python`)

### **Frontend (React)**
* **Core:** React.js (Vite recommended)
* **Styling:** Pure CSS (Glassmorphism, Neon Accents, Inter font)
* **Icons:** Lucide React / Custom SVG Icons
* **Integration:** REST API connection to Python backend

## ⚙️ How It Works

1.  **Ingestion:** The user sends a text message via the chat interface.
2.  **Embedding:** The backend converts the text into a 384-dimensional vector using `all-MiniLM-L6-v2`.
3.  **Vector Search:** RISA searches its FAISS index for similar past vectors (narratives).
    * *Match Found (< 1.1 distance):* The text is merged into the existing narrative.
    * *No Match:* A new narrative cluster is created.
4.  **LLM Analysis:** If a new cluster is formed, Groq (Llama 3) analyzes the text to generate a Title and Category.
5.  **Visualization:** The Frontend updates the "Decision Log" and "Category Breakdown" tables in real-time.

## 📦 Installation & Setup

### Prerequisites
* Python 3.9+
* Node.js & npm
* MySQL Server
* Groq API Key

### 1. Database Setup
Create a MySQL database named `narrative_hunter` and update the `DB_CONFIG` in `api.py`.

### 2. Backend Setup
```bash
cd backend
pip install fastapi uvicorn mysql-connector-python faiss-cpu sentence-transformers groq
# Add your GROQ_KEY in backend.py
python api.py
