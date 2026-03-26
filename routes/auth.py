from flask import Blueprint, render_template, url_for, flash, redirect, request
from extensions import db, bcrypt
from models import User
from forms import RegistrationForm, LoginForm
from datetime import datetime, date
from flask_login import login_user, current_user, logout_user, login_required

auth = Blueprint('auth', __name__)

@auth.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.home')) # Assuming main.home exists
    
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        
        # Calculate age from actual date of birth
        today = date.today()
        dob = form.date_of_birth.data
        computed_age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        
        user = User(
            full_name=form.full_name.data,
            email=form.email.data,
            password=hashed_password,
            phone_number=form.phone_number.data,
            national_id=form.national_id.data,
            date_of_birth=dob,
            age=computed_age,
            city=form.city.data,
            gender=form.gender.data,
            department=form.department.data,
            educational_level=form.educational_level.data,
            faculty=form.faculty.data,
            academic_year=form.academic_year.data,
            skills=form.skills.data,
            has_volunteering_experience=form.has_volunteering_experience.data,
            years_of_experience=form.years_of_experience.data if form.has_volunteering_experience.data else None,
            user_type='volunteer',
            account_status='pending'
        )
        db.session.add(user)
        db.session.commit()
        flash('Your account has been created! You can now login pending admin approval.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('register.html', title='Register', form=form)

@auth.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.home')) # Redirect to appropriate dashboard
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and bcrypt.check_password_hash(user.password, form.password.data):
            if user.account_status == 'pending':
                flash('Your account is pending approval.', 'warning')
            elif user.account_status == 'rejected':
                flash('Your account has been rejected. Contact support.', 'danger')
            else:
                login_user(user, remember=form.remember.data)
                next_page = request.args.get('next')
                return redirect(next_page) if next_page else redirect(url_for('main.home'))
        else:
            flash('Login Unsuccessful. Please check email and password', 'danger')
    return render_template('login.html', title='Login', form=form)

@auth.route("/logout")
def logout():
    logout_user()
    return redirect(url_for('main.home'))
