from extensions import db, login_manager
from flask_login import UserMixin
from datetime import datetime

@login_manager.user_loader
def load_user(volunteer_id):
    return User.query.get(int(volunteer_id))

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    
    volunteer_id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)
    phone_number = db.Column(db.String(20), unique=True, nullable=False)
    national_id = db.Column(db.String(30), unique=True, nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    age = db.Column(db.Integer, nullable=True)
    city = db.Column(db.String(50), nullable=False)
    
    # Education
    educational_level = db.Column(db.Enum('graduated', 'undergraduate', name='edu_level'), nullable=False)
    faculty = db.Column(db.String(100), nullable=True) # For graduated
    academic_year = db.Column(db.String(20), nullable=True) # For undergraduates
    
    # Professional
    skills = db.Column(db.Text, nullable=True) # JSON or comma-separated
    has_volunteering_experience = db.Column(db.Boolean, nullable=False, default=False)
    years_of_experience = db.Column(db.Integer, nullable=True)
    gender = db.Column(db.Enum('Male', 'Female', name='gender'), nullable=True)
    department = db.Column(db.String(50), nullable=True) # hr, pr, fr, media, event management, emergencies, general
    
    # System
    user_type = db.Column(db.Enum('volunteer', 'admin', name='user_type'), default='volunteer')
    account_status = db.Column(db.Enum('pending', 'approved', 'rejected', name='account_status'), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    applications = db.relationship('EventApplication', foreign_keys='EventApplication.volunteer_id', backref='applied_volunteer', lazy=True)
    position_applications = db.relationship('PositionApplication', backref='applied_volunteer', lazy=True)
    attendance_records = db.relationship('Attendance', foreign_keys='Attendance.volunteer_id', backref='attendance_volunteer', lazy=True)
    ratings = db.relationship('EventRating', backref='rating_volunteer', lazy=True)
    certificate_requests = db.relationship('CertificateRequest', foreign_keys='CertificateRequest.volunteer_id', backref='requesting_volunteer', lazy=True)

    def get_id(self):
        return str(self.volunteer_id)

class Event(db.Model):
    __tablename__ = 'events'
    
    event_id = db.Column(db.Integer, primary_key=True)
    event_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    location = db.Column(db.String(100), nullable=False)
    event_date = db.Column(db.Date, nullable=False)
    event_time = db.Column(db.Time, nullable=False)
    duration_hours = db.Column(db.Numeric(5, 2), nullable=False)
    volunteers_required = db.Column(db.Integer, nullable=False)
    volunteers_registered = db.Column(db.Integer, default=0)
    skills_required = db.Column(db.Text, nullable=True)
    event_status = db.Column(db.Enum('upcoming', 'ongoing', 'completed', 'cancelled', name='event_status'), default='upcoming')
    
    created_by = db.Column(db.Integer, db.ForeignKey('users.volunteer_id'), nullable=False) # Admin ID
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    applications = db.relationship('EventApplication', backref='event', lazy=True)
    attendance_records = db.relationship('Attendance', backref='event', lazy=True)
    ratings = db.relationship('EventRating', backref='event', lazy=True)


class EventApplication(db.Model):
    __tablename__ = 'event_applications'
    
    application_id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('events.event_id'), nullable=False)
    volunteer_id = db.Column(db.Integer, db.ForeignKey('users.volunteer_id'), nullable=False)
    application_status = db.Column(db.Enum('pending', 'approved', 'rejected', name='app_status'), default='pending')
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)


class Attendance(db.Model):
    __tablename__ = 'attendance'
    
    attendance_id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('events.event_id'), nullable=False)
    volunteer_id = db.Column(db.Integer, db.ForeignKey('users.volunteer_id'), nullable=False)
    attendance_status = db.Column(db.Enum('registered', 'confirmed', 'rejected', name='att_status'), default='registered')
    
    confirmed_by = db.Column(db.Integer, db.ForeignKey('users.volunteer_id'), nullable=True)
    hours_credited = db.Column(db.Numeric(5, 2), default=0)


class EventRating(db.Model):
    __tablename__ = 'event_ratings'
    
    rating_id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('events.event_id'), nullable=False)
    volunteer_id = db.Column(db.Integer, db.ForeignKey('users.volunteer_id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False) # Legacy rating column (1-5)
    work_environment_rating = db.Column(db.Integer, nullable=True) # 1-5
    team_collaboration_rating = db.Column(db.Integer, nullable=True) # 1-5
    organization_rating = db.Column(db.Integer, nullable=True) # 1-5
    task_clarity_rating = db.Column(db.Integer, nullable=True) # 1-5
    leadership_support_rating = db.Column(db.Integer, nullable=True) # 1-5
    overall_satisfaction = db.Column(db.Integer, nullable=True) # 1-5
    review_text = db.Column(db.Text, nullable=True)
    suggestions_text = db.Column(db.Text, nullable=True)


class CertificateRequest(db.Model):
    __tablename__ = 'certificate_requests'
    
    request_id = db.Column(db.Integer, primary_key=True)
    volunteer_id = db.Column(db.Integer, db.ForeignKey('users.volunteer_id'), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey('events.event_id'), nullable=True) # Null for overall
    request_type = db.Column(db.Enum('single_event', 'total_hours', name='cert_type'), nullable=False)
    total_hours = db.Column(db.Numeric(10, 2), nullable=False)
    request_status = db.Column(db.Enum('pending', 'approved', 'issued', 'rejected', name='req_status'), default='pending')
    requested_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    processed_at = db.Column(db.DateTime, nullable=True)

    event = db.relationship('Event', backref='certificate_requests', lazy=True)

class Position(db.Model):
    __tablename__ = 'positions'
    
    position_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    department = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    applications = db.relationship('PositionApplication', backref='position', lazy=True, cascade="all, delete-orphan")

class PositionApplication(db.Model):
    __tablename__ = 'position_applications'
    
    application_id = db.Column(db.Integer, primary_key=True)
    position_id = db.Column(db.Integer, db.ForeignKey('positions.position_id'), nullable=False)
    volunteer_id = db.Column(db.Integer, db.ForeignKey('users.volunteer_id'), nullable=False)
    status = db.Column(db.Enum('pending', 'approved', 'rejected', name='pos_status'), default='pending')
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
