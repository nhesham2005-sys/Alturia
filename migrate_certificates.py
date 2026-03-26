import sqlite3
import os

# SQLite path from app.py: sqlite:///volunteer_system.db
# Usually lives in the 'instance' folder
DB_PATH = os.path.join(os.path.dirname(__file__), 'instance', 'volunteer_system.db')

def migrate():
    if not os.path.exists(DB_PATH):
        print(f"Error: Database not found at {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    
    try:
        print("Starting migration...")
        cur.execute("PRAGMA foreign_keys=OFF;")
        
        # 1. Create new table without the 2 columns
        cur.execute("""
            CREATE TABLE certificate_requests_new (
                request_id INTEGER PRIMARY KEY,
                volunteer_id INTEGER NOT NULL REFERENCES users(volunteer_id),
                event_id INTEGER REFERENCES events(event_id),
                request_type VARCHAR(12) NOT NULL,
                total_hours NUMERIC(10,2) NOT NULL,
                request_status VARCHAR(8) DEFAULT 'pending',
                requested_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                processed_at DATETIME
            )
        """)
        
        # 2. Copy data
        cur.execute("""
            INSERT INTO certificate_requests_new (
                request_id, volunteer_id, event_id, request_type, 
                total_hours, request_status, requested_at, processed_at
            )
            SELECT request_id, volunteer_id, event_id, request_type, 
                   total_hours, request_status, requested_at, processed_at
            FROM certificate_requests
        """)
        
        # 3. Drop old table
        cur.execute("DROP TABLE certificate_requests")
        
        # 4. Rename new table
        cur.execute("ALTER TABLE certificate_requests_new RENAME TO certificate_requests")
        
        cur.execute("PRAGMA foreign_keys=ON;")
        conn.commit()
        print("Migration successful: Columns 'processed_by' and 'certificate_file_path' removed.")
        
    except Exception as e:
        conn.rollback()
        print(f"Migration failed: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()
