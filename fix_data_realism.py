import pandas as pd
import random
from app import create_app
from extensions import db
from models import User

faculties = ['Engineering', 'Medicine', 'Commerce', 'Arts', 'Science', 'Law', 'Computer Science']

def fix_realism():
    # 1. Update CSV
    csv_path = r"c:\Users\nhesh\OneDrive\Documents\Desktop\New\exported_data.csv"
    print(f"Updating {csv_path}...")
    df = pd.read_csv(csv_path)
    
    def adjust_edu(row):
        if row['age'] > 26 and row['educational_level'] == 'undergraduate':
            row['educational_level'] = 'graduated'
            row['faculty'] = random.choice(faculties)
            row['academic_year'] = None
        return row

    df = df.apply(adjust_edu, axis=1)
    df.to_csv(csv_path, index=False)
    print("CSV updated.")

    # 2. Update Database
    app = create_app()
    with app.app_context():
        print("Updating database records...")
        users = User.query.filter(User.age > 26, User.educational_level == 'undergraduate').all()
        for user in users:
            user.educational_level = 'graduated'
            user.faculty = random.choice(faculties)
            user.academic_year = None
        db.session.commit()
        print(f"Updated {len(users)} records in database.")

if __name__ == "__main__":
    fix_realism()
