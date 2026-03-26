from app import create_app
from extensions import db
from models import User, Event
import os

app = create_app()

with app.app_context():
    try:
        if os.path.exists('volunteer_system.db'):
            os.remove('volunteer_system.db')
            
        db.create_all()
        print("Database created successfully!")
        
        # Verify tables exist
        from sqlalchemy import inspect
        inspector = inspect(db.engine)
        tables = inspector.get_table_names()
        print(f"Tables found: {tables}")
        
        expected_tables = ['users', 'events', 'event_applications', 'attendance', 'event_ratings', 'certificate_requests']
        missing = [t for t in expected_tables if t not in tables]
        
        if not missing:
            print("All expected tables are present.")
        else:
            print(f"Missing tables: {missing}")
            
    except Exception as e:
        print(f"Error creating database: {e}")
