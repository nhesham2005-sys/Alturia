from app import create_app
from extensions import db
from sqlalchemy import text
import pandas as pd
import random
from models import User

faculties = ['Engineering', 'Medicine', 'Commerce', 'Arts', 'Science', 'Law', 'Computer Science']

def migrate_and_fix():
    app = create_app()
    with app.app_context():
        # 1. Add 'age' column if missing
        try:
            db.session.execute(text("ALTER TABLE users ADD COLUMN age INTEGER"))
            db.session.commit()
            print("Added 'age' column to 'users' table.")
        except Exception as e:
            print(f"Age column handled: {e}")
            db.session.rollback()

        # 2. Update CSV and Relational Realism
        csv_path = r"c:\Users\nhesh\OneDrive\Documents\Desktop\New\exported_data.csv"
        df = pd.read_csv(csv_path)
        
        def adjust_row(row):
            # Fix age realism
            if row['age'] > 26 and row['educational_level'] == 'undergraduate':
                row['educational_level'] = 'graduated'
                row['faculty'] = random.choice(faculties)
                row['academic_year'] = None
            
            # Fix department renames
            if row['department'] in ['Organizer', 'Welcoming Event']:
                row['department'] = 'event management'
            return row
        
        df = df.apply(adjust_row, axis=1)
        df.to_csv(csv_path, index=False)
        print("CSV updated with realism fix and department renames.")

        # Sync all users from CSV to DB
        print("Syncing data to database...")
        users = User.query.all()
        user_dict = {u.volunteer_id: u for u in users}
        
        for _, row in df.iterrows():
            user = user_dict.get(row['volunteer_id'])
            if user:
                user.age = row['age']
                user.educational_level = row['educational_level']
                user.faculty = row['faculty']
                user.academic_year = row['academic_year']
                user.department = row['department']
        
        db.session.commit()
        print("Database updated successfully.")

if __name__ == "__main__":
    migrate_and_fix()
