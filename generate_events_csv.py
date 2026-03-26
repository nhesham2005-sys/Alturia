import csv
import random
from datetime import datetime, timedelta

governorates = [
    "Cairo", "Giza", "Alexandria", "Port Said", "Suez", "Damietta", "Dakahlia",
    "Sharqia", "Gharbia", "Monufia", "Qalyubia", "Faiyum", "Beni Suef", "Minya",
    "Sohag", "Asyut", "Luxor", "Qena", "Aswan", "Red Sea", "North Sinai",
    "South Sinai", "Matrouh", "Ismailia"
]

event_meta = {
    "HR": ("Interviewing and screening new volunteers.", "Interviewing, Communication, HR Management"),
    "PR": ("Handling public relations and community outreach.", "Public Speaking, Networking, PR"),
    "FR": ("Managing fundraising campaigns and donor relations.", "Sales, Negotiation, Finance"),
    "Media": ("Creating content for social media and event coverage.", "Photography, Video Editing, Social Media"),
    "Welcoming Event": ("Coordinating the orientation for new members.", "Hospitality, Planning, Organization"),
    "Organizer": ("General logistics and event coordination.", "Logistics, Time Management, Leadership"),
    "General": ("General volunteering tasks as needed.", "Teamwork, Adaptability")
}

def random_date(start_year, end_year):
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    return start + timedelta(days=random.randint(0, (end - start).days))

with open('realistic_events.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow([
        "event_id", "event_name", "description", "location", "event_date", 
        "event_time", "duration_hours", "volunteers_required", 
        "volunteers_registered", "skills_required", "event_status", 
        "created_by", "created_at"
    ])
    
    for i in range(1, 1001):
        name = random.choice(list(event_meta.keys()))
        desc, skills = event_meta[name]
        loc = random.choice(governorates)
        e_date = random_date(2022, 2026)
        
        # event_time
        hour = random.randint(8, 20)
        minute = random.choice([0, 15, 30, 45])
        am_pm = "AM" if hour < 12 else "PM"
        hour_fmt = hour if hour <= 12 else hour - 12
        if hour_fmt == 0: hour_fmt = 12
        e_time = f"{hour_fmt:02d}:{minute:02d} {am_pm}"
        
        duration = random.randint(2, 12)
        req = random.randint(5, 100)
        reg = random.randint(0, req)
        
        status = random.choice(["Upcoming", "Ongoing", "Completed", "Cancelled"])
        creator = f"Admin_{random.randint(1, 5)}"
        
        # created_at <= event_date
        c_at = e_date - timedelta(days=random.randint(0, 60))
        
        writer.writerow([
            i, name, desc, loc, e_date.strftime("%Y-%m-%d"),
            e_time, duration, req, reg, skills, status,
            creator, c_at.strftime("%Y-%m-%d %H:%M:%S")
        ])

print("CSV generated successfully.")
