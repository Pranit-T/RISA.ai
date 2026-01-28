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

# 🔑 REPLACE THIS WITH YOUR NEW KEY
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
    print("🧠 [DEBUG] AI Memory Wiped.")

# --- HELPER: RELOAD MEMORY ---
def boot_up_agent():
    global index, index_map
    try:
        db = mysql.connector.connect(**DB_CONFIG)
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT narrative_id, vector_data FROM Embeddings")
        rows = cursor.fetchall()
        if rows:
            reset_memory()
            print(f"🔄 [DEBUG] Restoring {len(rows)} patterns from DB...")
            for r in rows:
                vec = np.array(json.loads(r['vector_data'])).astype('float32')
                index.add(np.array([vec]))
                index_map[index.ntotal - 1] = r['narrative_id']
            print(f"✅ [DEBUG] Memory Restored.")
        cursor.close()
        db.close()
    except Exception as e:
        print(f"❌ [DEBUG] Boot Error: {e}")

# --- 1. DATABASE SETUP ---
def setup_tables():
    # Keep existing setup logic
    try:
        db = mysql.connector.connect(**DB_CONFIG)
        cursor = db.cursor()
        cursor.execute("CREATE TABLE IF NOT EXISTS Sessions (id INT AUTO_INCREMENT PRIMARY KEY, title VARCHAR(255) DEFAULT 'New Chat', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
        cursor.execute("CREATE TABLE IF NOT EXISTS Narratives (id INT AUTO_INCREMENT PRIMARY KEY, session_id INT, name VARCHAR(255), category VARCHAR(100), status VARCHAR(50) DEFAULT 'Active', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (session_id) REFERENCES Sessions(id) ON DELETE CASCADE)")
        cursor.execute("CREATE TABLE IF NOT EXISTS Embeddings (id INT AUTO_INCREMENT PRIMARY KEY, narrative_id INT, vector_data JSON, FOREIGN KEY (narrative_id) REFERENCES Narratives(id) ON DELETE CASCADE)")
        # Ensure Snippets has reasoning/match_score
        try:
             cursor.execute("SELECT reasoning FROM Snippets LIMIT 1")
        except:
             print("⚠️ [DEBUG] Updating Snippets table schema...")
             cursor.execute("ALTER TABLE Snippets ADD COLUMN reasoning TEXT")
             cursor.execute("ALTER TABLE Snippets ADD COLUMN match_score FLOAT DEFAULT 0.0")
        
        db.commit()
        cursor.close()
        db.close()
    except Exception as e:
        print(f"❌ [DEBUG] DB Error: {e}")

# --- 2. AI REASONING (WITH DEBUGGING) ---
def get_autonomous_identity(text_snippet):
    print(f"\n🤖 [GROQ START] Asking AI to categorize: '{text_snippet}'")
    
    prompt = f"""
    Analyze this text: "{text_snippet}"
    Return ONLY a valid JSON object with these exact keys:
    {{
        "name": "Short Title",
        "category": "Broad Category (e.g. Tech, Finance, Personal)",
        "summary": "Summary"
    }}
    """
    try:
        chat_completion = groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
            response_format={"type": "json_object"}
        )
        
        content = chat_completion.choices[0].message.content
        print(f"📥 [GROQ RAW RESPONSE] {content}") # SEE WHAT GROQ SAYS
        
        data = json.loads(content)
        # Normalize keys
        clean_data = {k.lower(): v for k, v in data.items()}
        
        # Extract with Fallbacks
        cat = clean_data.get('category')
        if not cat: 
            print("⚠️ [GROQ WARNING] AI returned empty category. Using 'General'.")
            cat = "General"
            
        final_data = {
            "name": clean_data.get('name') or "New Analysis", 
            "category": cat,
            "summary": clean_data.get('summary') or "Skipped"
        }
        print(f"✅ [GROQ SUCCESS] Parsed: {final_data}")
        return final_data
        
    except Exception as e:
        print(f"❌ [GROQ FAILED] Error: {e}")
        # FALLBACK IF KEY IS INVALID
        return {"name": "Analysis Failed", "category": "General", "summary": "AI Error"}

# --- 3. PATTERN HANDLING ---
def process_text(new_text, session_id):
    try:
        db = mysql.connector.connect(**DB_CONFIG)
        cursor = db.cursor(dictionary=True)

        embedding = model.encode([new_text])[0].astype('float32')
        D, I = index.search(np.array([embedding]), k=10)
        
        narrative_id = None
        decision_reason = "New Signal: No matching patterns found."
        
        # Check matches
        for j in range(len(I[0])):
            idx = I[0][j]
            dist = D[0][j]
            if idx != -1 and dist < 1.1: 
                potential_id = index_map[idx]
                cursor.execute("SELECT name, id FROM Narratives WHERE id = %s AND session_id = %s", (potential_id, session_id))
                narrative = cursor.fetchone()
                if narrative:
                    narrative_id = potential_id
                    decision_reason = f"Merged into '{narrative['name']}'"
                    print(f"🔗 [MERGE] Merged into existing story: {narrative['name']}")
                    break 

        if not narrative_id:
            print("✨ [NEW] Creating new narrative...")
            identity = get_autonomous_identity(new_text)
            
            # --- CRITICAL: PRINT WHAT IS BEING SAVED ---
            print(f"💾 [DB INSERT] Saving Category: '{identity['category']}'")
            
            cursor.execute("INSERT INTO Narratives (session_id, name, category) VALUES (%s, %s, %s)", 
                           (session_id, identity['name'], identity['category']))
            narrative_id = cursor.lastrowid
            
            cursor.execute("INSERT INTO Embeddings (narrative_id, vector_data) VALUES (%s, %s)", 
                           (narrative_id, json.dumps(embedding.tolist())))
            index.add(np.array([embedding]))
            index_map[index.ntotal - 1] = narrative_id
            cursor.execute("UPDATE Sessions SET title = %s WHERE id = %s AND title = 'New Chat'", (identity['name'], session_id))

        # Save snippet
        cursor.execute("INSERT INTO Snippets (narrative_id, session_id, text_content, reasoning) VALUES (%s, %s, %s, %s)", 
                       (narrative_id, session_id, new_text, decision_reason))
        
        cursor.execute("SELECT category, name FROM Narratives WHERE id = %s", (narrative_id,))
        narrative_info = cursor.fetchone()
        
        db.commit()
        cursor.close()
        db.close()
        
        # FINAL SAFETY CHECK
        safe_cat = narrative_info['category'] if narrative_info['category'] else "General"
        
        return {
            "id": narrative_id, 
            "category": safe_cat,
            "title": narrative_info['name'],
            "reason": decision_reason 
        }
    except Exception as e:
        print(f"❌ [PROCESS ERROR] {e}")
        return None