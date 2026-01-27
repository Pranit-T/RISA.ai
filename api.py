import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import mysql.connector
import uvicorn
from backend import process_text, DB_CONFIG, reset_memory, setup_tables, boot_up_agent

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- INPUT MODELS ---
class UserInput(BaseModel):
    text: str
    session_id: int

class SessionInput(BaseModel):
    title: str

# --- SESSION ENDPOINTS ---
@app.post("/sessions/new")
async def create_session(data: SessionInput):
    try:
        db = mysql.connector.connect(**DB_CONFIG)
        cursor = db.cursor(dictionary=True)
        cursor.execute("INSERT INTO Sessions (title) VALUES (%s)", (data.title,))
        db.commit()
        new_id = cursor.lastrowid
        cursor.close()
        db.close()
        return {"id": new_id, "title": data.title}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/sessions")
async def get_sessions():
    try:
        db = mysql.connector.connect(**DB_CONFIG)
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Sessions ORDER BY id DESC")
        sessions = cursor.fetchall()
        cursor.close()
        db.close()
        return sessions
    except Exception as e:
        return []

@app.get("/sessions/{session_id}/messages")
async def get_session_history(session_id: int):
    try:
        db = mysql.connector.connect(**DB_CONFIG)
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT text_content, timestamp FROM Snippets WHERE session_id = %s ORDER BY timestamp ASC", (session_id,))
        messages = cursor.fetchall()
        cursor.close()
        db.close()
        return messages
    except Exception as e:
        return []

@app.get("/sessions/{session_id}/stats")
async def get_session_stats(session_id: int):
    try:
        db = mysql.connector.connect(**DB_CONFIG)
        cursor = db.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM Snippets WHERE session_id = %s", (session_id,))
        count_texts = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*), COUNT(DISTINCT category) FROM Narratives WHERE session_id = %s", (session_id,))
        res = cursor.fetchone()
        count_narratives = res[0]
        count_categories = res[1]

        cursor.close()
        db.close()
        
        noise_percentage = 0.0
        if count_texts > 0:
            ratio = 1.0 - (float(count_narratives) / float(count_texts))
            noise_percentage = round(ratio * 100, 1)
            if noise_percentage < 0: noise_percentage = 0.0
        
        return {
            "total_texts": count_texts,
            "narratives": count_narratives,
            "categories": count_categories,
            "noise_redacted": noise_percentage
        }
    except Exception as e:
        return {"total_texts": 0, "narratives": 0, "categories": 0, "noise_redacted": 0.0}

# --- CORE LOGIC ---
@app.post("/analyze")
async def analyze_narrative(data: UserInput):
    try:
        result = process_text(data.text, data.session_id)
        return {"status": "success", "data": result}
    except Exception as e:
        print(f"Server Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/clear")
async def clear_all_data():
    try:
        db = mysql.connector.connect(**DB_CONFIG)
        cursor = db.cursor()
        cursor.execute("DELETE FROM Snippets")
        cursor.execute("DELETE FROM Embeddings")
        cursor.execute("DELETE FROM Narratives")
        cursor.execute("DELETE FROM Sessions")
        db.commit()
        cursor.close()
        db.close()
        reset_memory()
        return {"status": "success", "message": "System Reset."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    setup_tables()
    boot_up_agent()
    uvicorn.run("api:app", host="0.0.0.0", port=9000, reload=False)