from flask import Blueprint, render_template, flash, redirect, url_for, request
from flask_login import login_required, current_user
from models import Event, EventApplication, db, Position, PositionApplication, EventRating
from datetime import datetime
from forms import CertificateRequestForm, EditProfileForm, EventRatingForm

volunteer = Blueprint('volunteer', __name__)

@volunteer.route("/volunteer/dashboard")
@login_required
def dashboard():
    if current_user.user_type != 'volunteer':
        flash('Access denied.', 'danger')
        return redirect(url_for('main.home'))
        
    total_hours = sum([record.hours_credited for record in current_user.attendance_records if record.hours_credited]) or 0
    
    # Calculate Level
    # Beginner: 0-50, Active: 50-200, Highly Active: 200+
    level = "Beginner"
    if total_hours >= 200:
        level = "Highly Active"
    elif total_hours >= 50:
        level = "Active"

    # Fetch history
    my_applications = EventApplication.query.filter_by(volunteer_id=current_user.volunteer_id).join(Event).order_by(Event.event_date.desc()).all()
    participation_history = [att for att in current_user.attendance_records if att.attendance_status == 'confirmed']
    
    # Fetch certificates
    certificates = current_user.certificate_requests
    
    return render_template('volunteer_dashboard.html', 
                           applications=my_applications, 
                           participation_history=participation_history,
                           total_hours=total_hours, 
                           level=level,
                           certificates=certificates)

@volunteer.route("/events")
@login_required
def events_list():
    # Show upcoming events
    events = Event.query.filter(Event.event_status == 'upcoming').order_by(Event.event_date).all()
    user_apps = [app.event_id for app in current_user.applications]
    return render_template('events_list.html', events=events, user_apps=user_apps)

@volunteer.route("/event/<int:event_id>/apply")
@login_required
def apply_event(event_id):
    if current_user.user_type != 'volunteer':
        return redirect(url_for('main.home'))

    event = Event.query.get_or_404(event_id)
    if event.event_status != 'upcoming':
        flash('Cannot apply to this event.', 'warning')
        return redirect(url_for('volunteer.events_list'))
    
    if event.volunteers_registered >= event.volunteers_required:
        flash(f'Sorry, the event "{event.event_name}" is already full.', 'info')
        return redirect(url_for('volunteer.events_list'))

    existing_app = EventApplication.query.filter_by(event_id=event_id, volunteer_id=current_user.volunteer_id).first()
    if existing_app:
        flash('You have already applied/registered for this event.', 'info')
    else:
        new_app = EventApplication(event_id=event_id, volunteer_id=current_user.volunteer_id)
        db.session.add(new_app)
        db.session.commit()
        flash(f'Successfully applied for {event.event_name}!', 'success')
        
    return redirect(url_for('volunteer.events_list'))


from forms import CertificateRequestForm
from models import CertificateRequest

@volunteer.route("/volunteer/request_certificate", methods=['GET', 'POST'])
@login_required
def request_certificate():
    if current_user.user_type != 'volunteer':
        return redirect(url_for('main.home'))
    
    form = CertificateRequestForm()
    # Populate events choices where the user has attended/confirmed
    # Only confirmed attendance qualifies for event certificates
    confirmed_events = [att.event for att in current_user.attendance_records if att.attendance_status == 'confirmed']
    form.event_id.choices = [(0, 'Select Event')] + [(e.event_id, e.event_name) for e in confirmed_events]
    
    if form.validate_on_submit():
        if form.request_type.data == 'single_event':
            if form.event_id.data == 0:
                flash('Please select an event.', 'danger')
                return render_template('request_certificate.html', title='Request Certificate', form=form)
            
            # Check for existing request
            existing = CertificateRequest.query.filter_by(volunteer_id=current_user.volunteer_id, event_id=form.event_id.data, request_type='single_event').first()
            if existing:
                flash('You have already requested a certificate for this event.', 'warning')
                return redirect(url_for('volunteer.dashboard'))
                
            event_credit = next((att.hours_credited for att in current_user.attendance_records if att.event_id == int(form.event_id.data)), 0)
            req = CertificateRequest(
                volunteer_id=current_user.volunteer_id,
                event_id=form.event_id.data,
                request_type='single_event',
                total_hours=event_credit
            )
            db.session.add(req)
        
        else: # total_hours
            total = sum([att.hours_credited for att in current_user.attendance_records if att.attendance_status == 'confirmed'])
            req = CertificateRequest(
                volunteer_id=current_user.volunteer_id,
                request_type='total_hours',
                total_hours=total
            )
            db.session.add(req)
            
        db.session.commit()
        flash('Certificate request submitted successfully.', 'success')
        return redirect(url_for('volunteer.dashboard'))
        
    return render_template('request_certificate.html', title='Request Certificate', form=form)


from forms import EditProfileForm

@volunteer.route("/volunteer/edit_profile", methods=['GET', 'POST'])
@login_required
def edit_profile():
    if current_user.user_type != 'volunteer':
        return redirect(url_for('main.home'))
    
    form = EditProfileForm()
    if form.validate_on_submit():
        current_user.full_name = form.full_name.data
        current_user.phone_number = form.phone_number.data
        current_user.city = form.city.data
        current_user.skills = form.skills.data
        db.session.commit()
        flash('Your profile has been updated!', 'success')
        return redirect(url_for('volunteer.dashboard'))
    elif request.method == 'GET':
        form.full_name.data = current_user.full_name
        form.phone_number.data = current_user.phone_number
        form.city.data = current_user.city
        form.skills.data = current_user.skills
        
    return render_template('edit_profile.html', title='Edit Profile', form=form)

@volunteer.route("/positions")
@login_required
def positions_list():
    if current_user.user_type != 'volunteer':
        return redirect(url_for('main.home'))
    
    positions = Position.query.order_by(Position.created_at.desc()).all()
    user_pos_apps = {app.position_id: app.status for app in current_user.position_applications}
    
    return render_template('positions_list.html', positions=positions, user_pos_apps=user_pos_apps)

@volunteer.route("/position/<int:position_id>/apply")
@login_required
def apply_position(position_id):
    if current_user.user_type != 'volunteer':
        return redirect(url_for('main.home'))
    
    pos = Position.query.get_or_404(position_id)
    
    # Check for existing application
    existing = PositionApplication.query.filter_by(position_id=position_id, volunteer_id=current_user.volunteer_id).first()
    if existing:
        flash('You have already applied for this position.', 'info')
    else:
        new_app = PositionApplication(position_id=position_id, volunteer_id=current_user.volunteer_id)
        db.session.add(new_app)
        db.session.commit()
        flash(f'Application for "{pos.title}" submitted!', 'success')
        
    return redirect(url_for('volunteer.positions_list'))

@volunteer.route("/event/<int:event_id>/rate", methods=['GET', 'POST'])
@login_required
def rate_event(event_id):
    if current_user.user_type != 'volunteer':
        return redirect(url_for('main.home'))
    
    event = Event.query.get_or_404(event_id)
    
    # Check if user actually attended and it was confirmed
    attendance = next((att for att in current_user.attendance_records if att.event_id == event_id and att.attendance_status == 'confirmed'), None)
    if not attendance:
        flash('You can only rate events you have attended and were confirmed for.', 'danger')
        return redirect(url_for('volunteer.dashboard'))
    
    # Check if already rated
    existing_rating = EventRating.query.filter_by(event_id=event_id, volunteer_id=current_user.volunteer_id).first()
    if existing_rating:
        flash('You have already rated this event.', 'info')
        return redirect(url_for('volunteer.dashboard'))
    
    form = EventRatingForm()
    if form.validate_on_submit():
        # Calculate overall legacy rating as average of the 6 core metrics
        detailed_ratings = [
            form.work_environment_rating.data,
            form.team_collaboration_rating.data,
            form.organization_rating.data,
            form.task_clarity_rating.data,
            form.leadership_support_rating.data,
            form.overall_satisfaction.data
        ]
        avg_rating = int(round(sum(detailed_ratings) / len(detailed_ratings)))
        
        new_rating = EventRating(
            event_id=event_id,
            volunteer_id=current_user.volunteer_id,
            rating=avg_rating, # Legacy/average rating
            work_environment_rating=form.work_environment_rating.data,
            team_collaboration_rating=form.team_collaboration_rating.data,
            organization_rating=form.organization_rating.data,
            task_clarity_rating=form.task_clarity_rating.data,
            leadership_support_rating=form.leadership_support_rating.data,
            overall_satisfaction=form.overall_satisfaction.data,
            review_text=form.review_text.data,
            suggestions_text=form.suggestions_text.data
        )
        db.session.add(new_rating)
        db.session.commit()
        flash(f'Thank you for your feedback on "{event.event_name}"!', 'success')
        return redirect(url_for('volunteer.dashboard'))
        
    return render_template('rate_event.html', title='Rate Event', form=form, event=event)

