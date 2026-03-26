import string
from datetime import datetime, timedelta
import random

try:
    from faker import Faker
    from app import create_app
    from extensions import db, bcrypt
    from models import User

    app = create_app()
    fake = Faker()

    # Egyptian Governorates
    egypt_governorates = [
        "Cairo", "Giza", "Alexandria", "Port Said", "Suez", "Damietta", "Dakahlia",
        "Sharqia", "Gharbia", "Monufia", "Qalyubia", "Faiyum", "Beni Suef", "Minya",
        "Sohag", "Asyut", "Luxor", "Qena", "Aswan", "Red Sea", "North Sinai",
        "South Sinai", "Matrouh", "Ismailia"
    ]

    # Volunteering Fields
    all_fields = ['hr', 'pr', 'fr', 'media', 'Welcoming Event', 'Organizer', 'general']
    fields_requiring_interview = ['hr', 'pr', 'fr', 'media', 'Welcoming Event', 'Organizer']
    
    # Pre-defined lists for realism
    faculties = ['Engineering', 'Medicine', 'Commerce', 'Arts', 'Science', 'Law', 'Computer Science']
    skills_list = ['Leadership', 'Teamwork', 'Communication', 'Problem Solving', 'Public Speaking', 'Marketing', 'Photography', 'Graphic Design']
    academic_years = ['First Year', 'Second Year', 'Third Year', 'Fourth Year', 'Final Year']

    def generate_random_password(length_range=(4, 8)):
        length = random.randint(*length_range)
        chars = string.ascii_letters + string.digits
        while True:
            pwd = ''.join(random.choice(chars) for _ in range(length))
            if any(c.isalpha() for c in pwd) and any(c.isdigit() for c in pwd):
                return pwd

    def generate_unique_phone(existing_phones):
        while True:
            prefix = random.choice(['010', '011', '012'])
            phone = prefix + ''.join([str(random.randint(0, 9)) for _ in range(8)])
            if phone not in existing_phones:
                existing_phones.add(phone)
                return phone

    def generate_unique_nat_id(existing_ids):
        while True:
            nat_id = ''.join([str(random.randint(0, 9)) for _ in range(14)]) # Egyptian National ID is 14 digits
            if nat_id not in existing_ids:
                existing_ids.add(nat_id)
                return nat_id

    def get_random_skills():
        return ", ".join(random.sample(skills_list, random.randint(1, 4)))

    with app.app_context():
        # Clean start
        print("Re-creating database for new schema...")
        db.drop_all()
        db.create_all()
        
        print("Pre-hashing standard test password...")
        # Shorter password as requested
        standard_password_hash = bcrypt.generate_password_hash('pass1').decode('utf-8')
            
        print("Inserting 1500 complex volunteer records...")
        existing_phones = set()
        existing_ids = set()
        
        for i in range(1500):
            gender = random.choice(['Male', 'Female'])
            governorate = random.choice(egypt_governorates)
            field = random.choice(all_fields)
            
            # Age (18-60)
            age = random.randint(18, 60)
            dob = datetime.now().date() - timedelta(days=age*365 + random.randint(0, 364))
            
            # Unique Identifiers
            phone = generate_unique_phone(existing_phones)
            nat_id = generate_unique_nat_id(existing_ids)
            
            # Signup Date (2022-2026)
            start_date = datetime(2022, 1, 1)
            end_date = datetime(2026, 12, 31)
            days_diff = (end_date - start_date).days
            signup_date = start_date + timedelta(days=random.randint(0, days_diff))
            
            # Interview Logic
            interview_req = field in fields_requiring_interview
            int_date = None
            int_status = None
            if interview_req:
                int_date = signup_date + timedelta(days=random.randint(1, 14))
                int_status = random.choice(['Pending', 'Accepted', 'Rejected'])
            
            edu_level = random.choice(['graduated', 'undergraduate'])
            has_exp = random.choice([True, False])
            
            user = User(
                full_name=fake.name(),
                email=f"vol{i}_{fake.unique.email()}",
                password=standard_password_hash,
                phone_number=phone,
                national_id=nat_id,
                date_of_birth=dob,
                city=governorate,
                educational_level=edu_level,
                faculty=random.choice(faculties) if edu_level == 'graduated' else None,
                academic_year=random.choice(academic_years) if edu_level == 'undergraduate' else None,
                skills=get_random_skills(),
                has_volunteering_experience=has_exp,
                years_of_experience=random.randint(1, 10) if has_exp else 0,
                gender=gender,
                department=field,
                interview_required=interview_req,
                interview_date=int_date,
                interview_status=int_status,
                created_at=signup_date,
                user_type="volunteer",
                account_status="approved" if (not interview_req or int_status == 'Accepted') else ("rejected" if int_status == 'Rejected' else "pending")
            )
            db.session.add(user)
            
            if (i + 1) % 500 == 0:
                print(f"Inserted {i + 1} records...")

        db.session.commit()
        
        print("Inserting Admin accounts...")
        admin = User(
            full_name='System Admin',
            email='admin@example.com',
            password=bcrypt.generate_password_hash('pass1').decode('utf-8'),
            phone_number='01012345678',
            national_id='29001011234567',
            date_of_birth=datetime(1990, 1, 1).date(),
            city='Cairo',
            educational_level='graduated',
            user_type='admin',
            account_status='approved'
        )
        db.session.add(admin)
        
        admin2 = User(
            full_name='Second Admin',
            email='admin1@gmail.com',
            password=bcrypt.generate_password_hash('123').decode('utf-8'),
            phone_number='01112345678',
            national_id='29505051234567',
            date_of_birth=datetime(1995, 5, 5).date(),
            city='Giza',
            educational_level='graduated',
            user_type='admin',
            account_status='approved'
        )
        db.session.add(admin2)
        
        volunteer = User(
            full_name='Test Volunteer',
            email='volunteer@example.com',
            password=bcrypt.generate_password_hash('vol1').decode('utf-8'),
            phone_number='01212345678',
            national_id='30001011234567',
            date_of_birth=datetime(2000, 1, 1).date(),
            city='Alexandria',
            educational_level='undergraduate',
            user_type='volunteer',
            account_status='approved'
        )
        db.session.add(volunteer)
        db.session.commit()

    print("DONE ✅ - 1500 complex records inserted.")

except ImportError as e:
    print(f"ERROR: Missing dependency: {e}. Run: pip install Faker flask-bcrypt")
except Exception as e:
    print("ERROR:", e)
    import traceback
    traceback.print_exc()
