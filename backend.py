import mysql.connector
import faiss
import numpy as np
import json
import time
from sentence_transformers import SentenceTransformer
from groq import Groq

# --- CONFIGURATION ---
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "ayaan123",
    "database": "narrative_hunter"
}

# 🔑 Groq Key
GROQ_KEY = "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"
groq_client = Groq(api_key=GROQ_KEY)

# Vector Search Setup
model = SentenceTransformer('all-MiniLM-L6-v2')
dimension = 384
index = faiss.IndexFlatL2(dimension)
index_map = {}

# --- HELPER: RESET MEMORY ---
def reset_memory():
    global index, index_map
    index.reset()
    index_map = {}
    print("🧠 AI Memory Wiped.")

# --- HELPER: RELOAD MEMORY ON STARTUP ---
def boot_up_agent():
    """Reads SQL database and restores AI memory."""
    global index, index_map
    try:
        db = mysql.connector.connect(**DB_CONFIG)
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT narrative_id, vector_data FROM Embeddings")
        rows = cursor.fetchall()
        
        if rows:
            reset_memory()
            print(f"🔄 Restoring {len(rows)} patterns from database...")
            for r in rows:
                vec = np.array(json.loads(r['vector_data'])).astype('float32')
                index.add(np.array([vec]))
                index_map[index.ntotal - 1] = r['narrative_id']
            print(f"✅ AI Memory Fully Restored! Ready to merge.")
        else:
            print("📭 Database is empty. Starting fresh.")
        cursor.close()
        db.close()
    except Exception as e:
        print(f"❌ Boot Error: {e}")

# --- 1. DATABASE SETUP ---
def setup_tables():
    try:
        db = mysql.connector.connect(**DB_CONFIG)
        cursor = db.cursor()
        cursor.execute("CREATE TABLE IF NOT EXISTS Sessions (id INT AUTO_INCREMENT PRIMARY KEY, title VARCHAR(255) DEFAULT 'New Chat', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
        cursor.execute("CREATE TABLE IF NOT EXISTS Narratives (id INT AUTO_INCREMENT PRIMARY KEY, session_id INT, name VARCHAR(255), category VARCHAR(100), status VARCHAR(50) DEFAULT 'Active', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (session_id) REFERENCES Sessions(id) ON DELETE CASCADE)")
        cursor.execute("CREATE TABLE IF NOT EXISTS Embeddings (id INT AUTO_INCREMENT PRIMARY KEY, narrative_id INT, vector_data JSON, FOREIGN KEY (narrative_id) REFERENCES Narratives(id) ON DELETE CASCADE)")
        cursor.execute("CREATE TABLE IF NOT EXISTS Snippets (id INT AUTO_INCREMENT PRIMARY KEY, narrative_id INT, session_id INT, text_content TEXT NOT NULL, timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (narrative_id) REFERENCES Narratives(id) ON DELETE CASCADE, FOREIGN KEY (session_id) REFERENCES Sessions(id) ON DELETE CASCADE)")
        db.commit()
        cursor.close()
        db.close()
    except Exception as e:
        print(f"❌ Database Error: {e}")

# --- 2. AI REASONING ---
def get_autonomous_identity(text_snippet):
    prompt = f"""
    Analyze this text: "{text_snippet}"
    Return ONLY a JSON object:
    {{
        "name": "Short Title (Max 4 words)",
        "category": "Broad Category",
        "summary": "One sentence summary"
    }}
    """
    try:
        chat_completion = groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
            response_format={"type": "json_object"}
        )
        return json.loads(chat_completion.choices[0].message.content)
    except Exception as e:
        print(f"Groq Error: {e}")
        return {"name": "New Analysis", "category": "General", "summary": "Skipped."}

# --- 3. PATTERN HANDLING (TUNED) ---
def process_text(new_text, session_id):
    try:
        db = mysql.connector.connect(**DB_CONFIG)
        cursor = db.cursor(dictionary=True)

        # 1. Generate Embedding
        embedding = model.encode([new_text])[0].astype('float32')
        
        # 2. Search deeper (Top 10 matches to find any connection)
        D, I = index.search(np.array([embedding]), k=10)
        
        narrative_id = None
        
        # 3. Iterate through matches
        # --- FIX: Relaxed Threshold to 1.1 for aggressive merging ---
        for j in range(len(I[0])):
            idx = I[0][j]
            dist = D[0][j]
            
            if idx != -1 and dist < 1.1: 
                potential_id = index_map[idx]
                # Verify this narrative belongs to the CURRENT session
                cursor.execute("SELECT id FROM Narratives WHERE id = %s AND session_id = %s", (potential_id, session_id))
                if cursor.fetchone():
                    narrative_id = potential_id
                    print(f"🎯 Aggressive Match Found (Distance: {dist:.4f}). Merging into Narrative #{narrative_id}")
                    break 

        # 4. If no local match found, create new
        if not narrative_id:
            print("✨ New Unique Pattern! Creating new cluster...")
            identity = get_autonomous_identity(new_text)
            
            cursor.execute("INSERT INTO Narratives (session_id, name, category) VALUES (%s, %s, %s)", 
                           (session_id, identity['name'], identity['category']))
            narrative_id = cursor.lastrowid
            
            cursor.execute("INSERT INTO Embeddings (narrative_id, vector_data) VALUES (%s, %s)", 
                           (narrative_id, json.dumps(embedding.tolist())))
            
            index.add(np.array([embedding]))
            index_map[index.ntotal - 1] = narrative_id
            
            cursor.execute("UPDATE Sessions SET title = %s WHERE id = %s AND title = 'New Chat'", 
                           (identity['name'], session_id))

        cursor.execute("INSERT INTO Snippets (narrative_id, session_id, text_content) VALUES (%s, %s, %s)", 
                       (narrative_id, session_id, new_text))
        
        cursor.execute("SELECT category, name FROM Narratives WHERE id = %s", (narrative_id,))
        narrative_info = cursor.fetchone()
        
        db.commit()
        cursor.close()
        db.close()
        
        return {
            "id": narrative_id, 
            "text": new_text,
            "category": narrative_info['category'],
            "title": narrative_info['name'],
            "session_id": session_id
        }
    except Exception as e:
        print(f"Processing Error: {e}")
        return None