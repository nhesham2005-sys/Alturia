from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField, DateField, SelectField, TextAreaField, IntegerField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError, NumberRange
from datetime import date
from models import User

class RegistrationForm(FlaskForm):
    full_name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=4, max=15)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    phone_number = StringField('Phone Number', validators=[DataRequired(), Length(11)])
    national_id = StringField('National ID', validators=[DataRequired(), Length(min=14, max=30)])
    date_of_birth = DateField('Date of Birth', format='%Y-%m-%d', validators=[DataRequired()])
    gender = SelectField('Gender', choices=[('Male', 'Male'), ('Female', 'Female')], validators=[DataRequired()])
    department = SelectField('Department', choices=[
        ('hr', 'HR'), ('pr', 'PR'), ('fr', 'FR'), ('media', 'Media'), 
    ('event management', 'Event Management'), ('emergencies', 'Emergencies'), ('general', 'General')
    ], validators=[DataRequired()])
    
    egypt_governorates = [
        ("Cairo", "Cairo"), ("Giza", "Giza"), ("Alexandria", "Alexandria"), 
        ("Port Said", "Port Said"), ("Suez", "Suez"), ("Damietta", "Damietta"), 
        ("Dakahlia", "Dakahlia"), ("Sharqia", "Sharqia"), ("Gharbia", "Gharbia"), 
        ("Monufia", "Monufia"), ("Qalyubia", "Qalyubia"), ("Faiyum", "Faiyum"), 
        ("Beni Suef", "Beni Suef"), ("Minya", "Minya"), ("Sohag", "Sohag"), 
        ("Asyut", "Asyut"), ("Luxor", "Luxor"), ("Qena", "Qena"), ("Aswan", "Aswan"), 
        ("Red Sea", "Red Sea"), ("North Sinai", "North Sinai"), 
        ("South Sinai", "South Sinai"), ("Matrouh", "Matrouh"), ("Ismailia", "Ismailia")
    ]
    city = SelectField('City', choices=egypt_governorates, validators=[DataRequired()])
    
    educational_level = SelectField('Educational Level', choices=[('graduated', 'Graduated'), ('undergraduate', 'Undergraduate')], validators=[DataRequired()])
    faculty = StringField('Faculty')
    academic_year = StringField('Academic Year')
    
    skills = TextAreaField('Skills (Comma separated)')
    has_volunteering_experience = BooleanField('Do you have previous volunteering experience?')
    years_of_experience = IntegerField('Years of Experience', validators=[NumberRange(min=0)])
    
    submit = SubmitField('Sign Up')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('That email is taken. Please choose a different one.')

    def validate_national_id(self, national_id):
        user = User.query.filter_by(national_id=national_id.data).first()
        if user:
            raise ValidationError('That National ID is already registered.')

    def validate_date_of_birth(self, date_of_birth):
        if date_of_birth.data:
            today = date.today()
            age = today.year - date_of_birth.data.year - (
                (today.month, today.day) < (date_of_birth.data.month, date_of_birth.data.day)
            )
            if age < 18:
                raise ValidationError('You must be at least 18 years old to register.')
            if age > 60:
                raise ValidationError('Age must not exceed 60 years.')

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Login')

from wtforms import DateField, TimeField, FloatField, SelectField
class EventForm(FlaskForm):
    event_name = StringField('Event Name', validators=[DataRequired()])
    description = TextAreaField('Description', validators=[DataRequired()])
    location = StringField('Location', validators=[DataRequired()])
    event_date = DateField('Event Date', validators=[DataRequired()], format='%Y-%m-%d')
    event_time = TimeField('Event Time', validators=[DataRequired()], format='%H:%M')
    duration_hours = FloatField('Duration (Hours)', validators=[DataRequired(), NumberRange(min=0.5)])
    volunteers_required = IntegerField('Volunteers Required', validators=[DataRequired(), NumberRange(min=1)])
    skills_required = TextAreaField('Skills Required (Comma separated)')
    event_status = SelectField('Status', choices=[('upcoming', 'Upcoming'), ('ongoing', 'Ongoing'), ('completed', 'Completed'), ('cancelled', 'Cancelled')])
    submit = SubmitField('Create Event')

class CertificateRequestForm(FlaskForm):
    request_type = SelectField('Request Type', choices=[('total_hours', 'Total Volunteer Hours'), ('single_event', 'Specific Event')], validators=[DataRequired()])
    event_id = SelectField('Event (if applicable)', coerce=int, validators=[]) # validation handled manually/dynamically
    submit = SubmitField('Request Certificate')

class EditProfileForm(FlaskForm):
    full_name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    phone_number = StringField('Phone Number', validators=[DataRequired(), Length(11)])
    egypt_governorates = [
        ("Cairo", "Cairo"), ("Giza", "Giza"), ("Alexandria", "Alexandria"), 
        ("Port Said", "Port Said"), ("Suez", "Suez"), ("Damietta", "Damietta"), 
        ("Dakahlia", "Dakahlia"), ("Sharqia", "Sharqia"), ("Gharbia", "Gharbia"), 
        ("Monufia", "Monufia"), ("Qalyubia", "Qalyubia"), ("Faiyum", "Faiyum"), 
        ("Beni Suef", "Beni Suef"), ("Minya", "Minya"), ("Sohag", "Sohag"), 
        ("Asyut", "Asyut"), ("Luxor", "Luxor"), ("Qena", "Qena"), ("Aswan", "Aswan"), 
        ("Red Sea", "Red Sea"), ("North Sinai", "North Sinai"), 
        ("South Sinai", "South Sinai"), ("Matrouh", "Matrouh"), ("Ismailia", "Ismailia")
    ]
    city = SelectField('City', choices=egypt_governorates, validators=[DataRequired()])
    skills = TextAreaField('Skills (Comma separated)')
    submit = SubmitField('Update Profile')

class PositionForm(FlaskForm):
    title = StringField('Position Title', validators=[DataRequired(), Length(min=2, max=100)])
    description = TextAreaField('Description', validators=[DataRequired()])
    department = SelectField('Department', choices=[
        ('hr', 'HR'), ('pr', 'PR'), ('fr', 'FR'), ('media', 'Media'), 
        ('event management', 'Event Management'), ('emergencies', 'Emergencies'), ('general', 'General')
    ], validators=[DataRequired()])
    submit = SubmitField('Add Position')

class EventRatingForm(FlaskForm):
    work_environment_rating = IntegerField('Work Environment (1-5)', validators=[DataRequired(), NumberRange(min=1, max=5)])
    team_collaboration_rating = IntegerField('Team Collaboration (1-5)', validators=[DataRequired(), NumberRange(min=1, max=5)])
    organization_rating = IntegerField('Organization & Logistics (1-5)', validators=[DataRequired(), NumberRange(min=1, max=5)])
    task_clarity_rating = IntegerField('Task Clarity (1-5)', validators=[DataRequired(), NumberRange(min=1, max=5)])
    leadership_support_rating = IntegerField('Leadership Support (1-5)', validators=[DataRequired(), NumberRange(min=1, max=5)])
    overall_satisfaction = IntegerField('Overall Satisfaction (1-5)', validators=[DataRequired(), NumberRange(min=1, max=5)])
    review_text = TextAreaField('General Review/Comment')
    suggestions_text = TextAreaField('Any Suggestions for Improvement?')
    submit = SubmitField('Submit Rating')
