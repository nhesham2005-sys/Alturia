import pandas as pd
from datetime import datetime

def calculate_age(dob):
    try:
        birth_date = datetime.strptime(dob, '%Y-%m-%d')
        today = datetime.today()
        return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
    except (ValueError, TypeError):
        return None

def update_volunteer_ages(csv_path):
    print(f"Reading {csv_path}...")
    df = pd.read_csv(csv_path)
    
    if 'date_of_birth' in df.columns:
        print("Calculating ages...")
        df['age'] = df['date_of_birth'].apply(calculate_age)
        
        # Insert 'age' after 'date_of_birth' for better column ordering
        cols = list(df.columns)
        age_idx = cols.index('date_of_birth') + 1
        new_cols = cols[:age_idx] + ['age'] + [c for c in cols[age_idx:] if c != 'age']
        df = df[new_cols]
        
        df.to_csv(csv_path, index=False)
        print(f"Successfully added age column to {csv_path}")
    else:
        print("Error: date_of_birth column not found.")

if __name__ == "__main__":
    volunteer_csv = r"c:\Users\nhesh\OneDrive\Documents\Desktop\New\exported_data.csv"
    update_volunteer_ages(volunteer_csv)
