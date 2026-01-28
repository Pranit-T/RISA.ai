from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import mysql.connector
import backend  # Imports your AI logic
import uvicorn  # <--- CRITICAL IMPORT

# --- CONFIGURATION ---
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "ayaan123",
    "database": "narrative_hunter"
}

# --- LIFESPAN MANAGER ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 [STARTUP] Booting up RISA Agent...")
    try:
        backend.setup_tables()
        backend.boot_up_agent()
        print("✅ [STARTUP] Systems Online.")
    except Exception as e:
        print(f"❌ [STARTUP ERROR] {e}")
    yield
    # Shutdown
    print("🛑 [SHUTDOWN] Server stopping...")

app = FastAPI(lifespan=lifespan)

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Pydantic Models ---
class AuthReq(BaseModel):
    email: str
    password: str

class NewChatReq(BaseModel):
    title: str

class MessageReq(BaseModel):
    content: str

class PinReq(BaseModel):
    pinned: bool

# --- 1. AUTH ROUTES ---
@app.post("/auth/login")
async def login(req: AuthReq):
    return {"token": "simulated-token-123", "message": "Logged in"}

@app.post("/auth/signup")
async def signup(req: AuthReq):
    return {"token": "simulated-token-123", "message": "Signed up"}

# --- 2. CHAT MANAGEMENT ---
@app.get("/chats")
async def get_chats():
    try:
        db = mysql.connector.connect(**DB_CONFIG)
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT id, title, created_at FROM Sessions ORDER BY created_at DESC")
        chats = cursor.fetchall()
        for c in chats:
            if 'pinned' not in c: c['pinned'] = False
        cursor.close()
        db.close()
        return chats
    except Exception as e:
        print(f"Error fetching chats: {e}")
        return []

@app.post("/chats")
async def create_chat(req: NewChatReq):
    try:
        db = mysql.connector.connect(**DB_CONFIG)
        cursor = db.cursor(dictionary=True)
        cursor.execute("INSERT INTO Sessions (title) VALUES (%s)", (req.title,))
        db.commit()
        new_id = cursor.lastrowid
        cursor.close()
        db.close()
        print(f"✅ Created chat: {req.title} (ID: {new_id})")
        return {"id": new_id, "title": req.title, "pinned": False}
    except Exception as e:
        print(f"❌ Create Chat Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/chats")
async def clear_all_chats():
    try:
        db = mysql.connector.connect(**DB_CONFIG)
        cursor = db.cursor()
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        cursor.execute("TRUNCATE TABLE Snippets")
        cursor.execute("TRUNCATE TABLE Embeddings")
        cursor.execute("TRUNCATE TABLE Narratives")
        cursor.execute("TRUNCATE TABLE Sessions")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        db.commit()
        cursor.close()
        db.close()
        backend.reset_memory()
        return {"message": "All data wiped"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.patch("/chats/{chat_id}")
async def update_chat(chat_id: int, req: PinReq):
    return {"id": chat_id, "pinned": req.pinned}

# --- 3. MESSAGING & AI ---
@app.post("/chats/{chat_id}/messages")
async def send_message(chat_id: int, req: MessageReq):
    ai_result = backend.process_text(req.content, chat_id)
    if not ai_result:
        raise HTTPException(status_code=500, detail="AI Processing Failed")

    return {
        "text_content": req.content,
        "category": ai_result.get('category', 'General'),
        "reasoning": ai_result.get('reason', 'Processed'),
        "timestamp": "Just now"
    }

@app.get("/chats/{chat_id}/messages")
async def get_chat_history(chat_id: int):
    try:
        db = mysql.connector.connect(**DB_CONFIG)
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT s.text_content, s.reasoning, s.timestamp, n.category 
            FROM Snippets s
            LEFT JOIN Narratives n ON s.narrative_id = n.id
            WHERE s.session_id = %s
            ORDER BY s.timestamp ASC
        """, (chat_id,))
        messages = cursor.fetchall()
        for m in messages:
            if not m['category']: m['category'] = 'General'
            m['timestamp'] = str(m['timestamp'])
        cursor.close()
        db.close()
        return messages
    except Exception as e:
        print(f"History Error: {e}")
        return []

# --- 4. DASHBOARD DATA ---
@app.get("/sessions/{session_id}/stats")
async def get_stats(session_id: int):
    try:
        db = mysql.connector.connect(**DB_CONFIG)
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT COUNT(*) as count FROM Snippets WHERE session_id = %s", (session_id,))
        total = cursor.fetchone()['count']
        cursor.execute("SELECT COUNT(*) as count FROM Narratives WHERE session_id = %s", (session_id,))
        narratives = cursor.fetchone()['count']
        
        noise_redacted = 0
        if total > 0:
            noise_redacted = round((1 - (narratives / total)) * 100, 1)

        cursor.close()
        db.close()
        return {
            "total_texts": total,
            "narratives": narratives,
            "categories": narratives,
            "noise_redacted": noise_redacted
        }
    except Exception:
        return {"total_texts":0, "narratives":0, "categories":0, "noise_redacted":0}

@app.get("/sessions/{session_id}/audit")
async def get_audit(session_id: int):
    try:
        db = mysql.connector.connect(**DB_CONFIG)
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT s.text_content, s.reasoning, s.timestamp, n.category 
            FROM Snippets s
            LEFT JOIN Narratives n ON s.narrative_id = n.id
            WHERE s.session_id = %s
            ORDER BY s.timestamp DESC
        """, (session_id,))
        logs = cursor.fetchall()
        cursor.close()
        db.close()
        return logs
    except Exception:
        return []

# --- THE MISSING "START BUTTON" ---
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=9000)