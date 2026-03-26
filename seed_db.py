from app import create_app
from extensions import db, bcrypt
from models import User
from datetime import datetime

app = create_app()

def seed_users():
    with app.app_context():
        # Check if admin exists
        admin = User.query.filter_by(email='admin@example.com').first()
        if not admin:
            hashed_password = bcrypt.generate_password_hash('admin123').decode('utf-8')
            admin = User(
                full_name='System Admin',
                email='admin@example.com',
                password=hashed_password,
                phone_number='0000000000',
                national_id='ADMIN001',
                date_of_birth=datetime(1990, 1, 1).date(),
                city='Admin City',
                educational_level='graduated',
                user_type='admin',
                account_status='approved'
            )
            db.session.add(admin)
            db.session.commit()
            print("Admin user created: admin@example.com / admin123")
        else:
            print("Admin user already exists.")

        # Check if second admin exists
        admin2 = User.query.filter_by(email='admin1@gmail.com').first()
        if not admin2:
            hashed_password = bcrypt.generate_password_hash('123').decode('utf-8')
            admin2 = User(
                full_name='Second Admin',
                email='admin1@gmail.com',
                password=hashed_password,
                phone_number='0000000001',
                national_id='ADMIN002',
                date_of_birth=datetime(1995, 5, 5).date(),
                city='Admin City',
                educational_level='graduated',
                user_type='admin',
                account_status='approved'
            )
            db.session.add(admin2)
            db.session.commit()
            print("Second Admin user created: admin1@gmail.com / 123")
        else:
            print("Second Admin user already exists.")

        # Check if test volunteer exists
        volunteer = User.query.filter_by(email='volunteer@example.com').first()
        if not volunteer:
            hashed_password = bcrypt.generate_password_hash('volunteer123').decode('utf-8')
            volunteer = User(
                full_name='Test Volunteer',
                email='volunteer@example.com',
                password=hashed_password,
                phone_number='0123456789',
                national_id='VOL001',
                date_of_birth=datetime(2000, 1, 1).date(),
                city='Volunteer City',
                educational_level='undergraduate',
                user_type='volunteer',
                account_status='approved'
            )
            db.session.add(volunteer)
            db.session.commit()
            print("Test volunteer created: volunteer@example.com / volunteer123")
        else:
            print("Test volunteer already exists.")

if __name__ == '__main__':
    seed_users()
