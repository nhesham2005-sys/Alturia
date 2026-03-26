import pandas as pd
import random
from datetime import datetime, timedelta
import faker

fake = faker.Faker()

# Load source data
volunteers_df = pd.read_csv(r"c:\Users\nhesh\OneDrive\Documents\Desktop\New\exported_data.csv")
events_df = pd.read_csv(r"c:\Users\nhesh\OneDrive\Documents\Desktop\New\realistic_events.csv")

# Ensure date formats are correct
events_df['event_date'] = pd.to_datetime(events_df['event_date'])

# Map data for easier access
volunteer_ids = volunteers_df['volunteer_id'].tolist()
# Filter for meaningful events (Upcoming, Completed)
event_ids_completed = events_df[events_df['event_status'] == 'Completed']['event_id'].tolist()
event_ids_all = events_df['event_id'].tolist()

# Data Generation Containers
registrations = []
attendance = []
ratings = []

# Constants
TARGET_ATTENDANCE_COUNT = 2100  # A bit over 2000 to be safe
ADMIN_IDS = [f"Admin_{i}" for i in range(1, 6)]
STATUS_OPTIONS = ['Present', 'Absent', 'Late', 'Excused']
STATUS_WEIGHTS = [0.75, 0.1, 0.1, 0.05]

# Track existing pairs to avoid duplicates
registration_pairs = set()

print(f"Starting generation of {TARGET_ATTENDANCE_COUNT} attendance records...")

count = 0
while count < TARGET_ATTENDANCE_COUNT:
    v_id = random.choice(volunteer_ids)
    e_id = random.choice(event_ids_all)
    
    if (v_id, e_id) in registration_pairs:
        continue
        
    registration_pairs.add((v_id, e_id))
    
    # Get event details
    event = events_df[events_df['event_id'] == e_id].iloc[0]
    e_date = event['event_date']
    e_duration = float(event['duration_hours'])
    e_status = event['event_status']
    
    # 1. Registration Record
    reg_id = count + 1
    reg_status = 'Pending' if e_status == 'Upcoming' else 'Accepted'
    registrations.append({
        'application_id': reg_id,
        'event_id': e_id,
        'volunteer_id': v_id,
        'application_status': reg_status,
        'applied_at': (e_date - timedelta(days=random.randint(5, 15))).strftime('%Y-%m-%d %H:%M:%S')
    })

    # 2. Attendance Record (Only if event is Completed or Ongoing)
    if e_status == 'Completed':
        status = random.choices(STATUS_OPTIONS, weights=STATUS_WEIGHTS)[0]
        
        # Logic for check-in time (same date as event)
        e_time_str = event['event_time']
        try:
            e_time = datetime.strptime(e_time_str, '%I:%M %p').time()
        except:
            e_time = datetime.strptime("09:00 AM", '%I:%M %p').time()
            
        check_in = datetime.combine(e_date, e_time)
        
        if status == 'Late':
            check_in += timedelta(minutes=random.randint(15, 60))
        elif status == 'Present':
            check_in -= timedelta(minutes=random.randint(0, 30))
            
        # Hours credited logic
        hours = 0
        if status == 'Present':
            hours = e_duration
        elif status == 'Late':
            hours = max(0, e_duration - 0.5)
        
        # Confirmation
        conf_by = random.choice(ADMIN_IDS)
        conf_at = (check_in + timedelta(hours=random.randint(2, 6))).strftime('%Y-%m-%d %H:%M:%S')

        attendance.append({
            'attendance_id': count + 1,
            'event_id': e_id,
            'volunteer_id': v_id,
            'check_in_time': check_in.strftime('%Y-%m-%d %H:%M:%S'),
            'attendance_status': status,
            'confirmed_by': conf_by,
            'confirmed_at': conf_at,
            'hours_credited': hours
        })
        
        # 3. Rating Record (Only if Present or Late and event is Completed)
        if status in ['Present', 'Late'] and random.random() < 0.6: # 60% chance to leave a rating
            review_templates = [
                "Great event! Loved the organization.",
                "The team was very supportive.",
                "Learned a lot today, thanks for the opportunity!",
                "It was a bit crowded but well managed.",
                "Looking forward to more events like this.",
                "The location was convenient and the tasks were clear.",
                "Had a wonderful time volunteering here.",
                "Well-coordinated and impactful.",
                "A bit unorganized at first, but ended well.",
                "Very rewarding experience."
            ]
            
            ratings.append({
                'rating_id': len(ratings) + 1,
                'event_id': e_id,
                'volunteer_id': v_id,
                'rating': random.randint(3, 5) if status == 'Present' else random.randint(2, 4),
                'review_text': random.choice(review_templates),
                'rated_at': (e_date + timedelta(days=random.randint(0, 2))).strftime('%Y-%m-%d %H:%M:%S')
            })
        
        count += 1

# Convert to DataFrames and Save
pd.DataFrame(registrations).to_csv(r"c:\Users\nhesh\OneDrive\Documents\Desktop\New\exported_registrations.csv", index=False)
pd.DataFrame(attendance).to_csv(r"c:\Users\nhesh\OneDrive\Documents\Desktop\New\exported_attendance.csv", index=False)
pd.DataFrame(ratings).to_csv(r"c:\Users\nhesh\OneDrive\Documents\Desktop\New\exported_ratings.csv", index=False)

print(f"Generated {len(registrations)} registrations.")
print(f"Generated {len(attendance)} attendance records.")
print(f"Generated {len(ratings)} rating records.")
