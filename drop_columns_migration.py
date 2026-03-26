"""
Migration: Drop deprecated columns from users, event_applications, and attendance tables.
SQLite does not support DROP COLUMN in older versions, so we recreate each table.
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'instance', 'volunteer_system.db')

def migrate(conn):
    cur = conn.cursor()
    cur.execute("PRAGMA foreign_keys=OFF;")

    # ---------- users table ----------
    cur.execute("""
        CREATE TABLE users_new (
            volunteer_id INTEGER PRIMARY KEY,
            full_name VARCHAR(100) NOT NULL,
            email VARCHAR(120) UNIQUE NOT NULL,
            password VARCHAR(60) NOT NULL,
            phone_number VARCHAR(20) UNIQUE NOT NULL,
            national_id VARCHAR(30) UNIQUE NOT NULL,
            date_of_birth DATE NOT NULL,
            age INTEGER,
            city VARCHAR(50) NOT NULL,
            educational_level VARCHAR(12) NOT NULL,
            faculty VARCHAR(100),
            academic_year VARCHAR(20),
            skills TEXT,
            has_volunteering_experience BOOLEAN NOT NULL DEFAULT 0,
            years_of_experience INTEGER,
            gender VARCHAR(6),
            department VARCHAR(50),
            user_type VARCHAR(9) DEFAULT 'volunteer',
            account_status VARCHAR(8) DEFAULT 'pending',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        INSERT INTO users_new
        SELECT volunteer_id, full_name, email, password, phone_number, national_id,
               date_of_birth, age, city, educational_level, faculty, academic_year,
               skills, has_volunteering_experience, years_of_experience, gender,
               department, user_type, account_status, created_at
        FROM users
    """)
    cur.execute("DROP TABLE users;")
    cur.execute("ALTER TABLE users_new RENAME TO users;")

    # ---------- event_applications table ----------
    cur.execute("""
        CREATE TABLE event_applications_new (
            application_id INTEGER PRIMARY KEY,
            event_id INTEGER NOT NULL REFERENCES events(event_id),
            volunteer_id INTEGER NOT NULL REFERENCES users(volunteer_id),
            application_status VARCHAR(8) DEFAULT 'pending',
            applied_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        INSERT INTO event_applications_new
        SELECT application_id, event_id, volunteer_id, application_status, applied_at
        FROM event_applications
    """)
    cur.execute("DROP TABLE event_applications;")
    cur.execute("ALTER TABLE event_applications_new RENAME TO event_applications;")

    # ---------- attendance table ----------
    cur.execute("""
        CREATE TABLE attendance_new (
            attendance_id INTEGER PRIMARY KEY,
            event_id INTEGER NOT NULL REFERENCES events(event_id),
            volunteer_id INTEGER NOT NULL REFERENCES users(volunteer_id),
            check_in_time DATETIME,
            attendance_status VARCHAR(9) DEFAULT 'registered',
            confirmed_by INTEGER REFERENCES users(volunteer_id),
            hours_credited NUMERIC(5,2) DEFAULT 0
        )
    """)
    cur.execute("""
        INSERT INTO attendance_new
        SELECT attendance_id, event_id, volunteer_id, check_in_time,
               attendance_status, confirmed_by, hours_credited
        FROM attendance
    """)
    cur.execute("DROP TABLE attendance;")
    cur.execute("ALTER TABLE attendance_new RENAME TO attendance;")

    cur.execute("PRAGMA foreign_keys=ON;")
    conn.commit()
    print("Migration complete. Dropped columns:")
    print("  users            -> interview_required, interview_date, interview_status, updated_at")
    print("  event_applications -> reviewed_by, reviewed_at")
    print("  attendance       -> confirmed_at")

if __name__ == '__main__':
    if not os.path.exists(DB_PATH):
        # Try alternate names
        alt = os.path.join(os.path.dirname(__file__), 'instance', 'site.db')
        if os.path.exists(alt):
            DB_PATH = alt
        else:
            print("ERROR: Could not find database file. Check the DB_PATH variable.")
            exit(1)
    conn = sqlite3.connect(DB_PATH)
    try:
        migrate(conn)
    except Exception as e:
        conn.rollback()
        print(f"ERROR: {e}")
    finally:
        conn.close()
