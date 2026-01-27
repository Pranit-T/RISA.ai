-- Create the database if it doesn't exist
USE narrative_hunter;

-- 1. Identity of the story (Narratives)
-- Stores the high-level story clusters identified by AI
CREATE TABLE IF NOT EXISTS Narratives (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    category VARCHAR(100),
    status VARCHAR(50) DEFAULT 'Active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Mathematical memory for FAISS (Embeddings)
-- Stores the 384-dimensional vector data for similarity searching
CREATE TABLE IF NOT EXISTS Embeddings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    narrative_id INT,
    vector_data JSON NOT NULL, 
    FOREIGN KEY (narrative_id) REFERENCES Narratives(id) ON DELETE CASCADE
);

-- 3. The actual news data stream (Snippets)
-- Stores the raw text and prevents duplicates using a Unique Key
CREATE TABLE IF NOT EXISTS Snippets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    narrative_id INT,
    text_content TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    -- Unique constraint to prevent identical news from saving twice
    UNIQUE KEY unique_text (text_content(255)),
    FOREIGN KEY (narrative_id) REFERENCES Narratives(id) ON DELETE CASCADE
);

-- Optional: Commands to reset/clear data for a fresh start
-- TRUNCATE TABLE Snippets;
-- TRUNCATE TABLE Embeddings;
-- SET FOREIGN_KEY_CHECKS = 0; 
-- TRUNCATE TABLE Narratives; 
-- SET FOREIGN_KEY_CHECKS = 1;

-- See the newest story categories first
SELECT id, name, category, created_at 
FROM Narratives 
ORDER BY id DESC;

SELECT * FROM narrative_hunter.Narratives;
SELECT * FROM narrative_hunter.Snippets;

