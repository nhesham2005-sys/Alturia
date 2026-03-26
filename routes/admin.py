from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import User, Event, EventApplication, Attendance, CertificateRequest, db, Position, PositionApplication, EventRating
from forms import EventForm, PositionForm
from datetime import datetime

admin = Blueprint('admin', __name__)

@admin.route("/admin/dashboard")
@login_required
def dashboard():
    if current_user.user_type != 'admin':
        flash('Access denied. Admins only.', 'danger')
        return redirect(url_for('main.home'))
        
    stats = {
        'total_volunteers': User.query.filter_by(user_type='volunteer').count(),
        'pending_approvals': User.query.filter_by(account_status='pending').count(),
        'total_events': Event.query.count(),
        'upcoming_events': Event.query.filter_by(event_status='upcoming').count()
    }
    
    # Search and Filter logic
    search_query = request.args.get('q', '')
    edu_filter = request.args.get('edu', '')
    exp_filter = request.args.get('exp', '')
    dept_filter = request.args.get('dept', '')
    status_filter = request.args.get('status', 'pending') # Default to pending for the main list

    # Base query for volunteers
    volunteers_query = User.query.filter_by(user_type='volunteer')

    if search_query:
        volunteers_query = volunteers_query.filter(
            (User.full_name.ilike(f'%{search_query}%')) | 
            (User.email.ilike(f'%{search_query}%'))
        )
    
    if edu_filter:
        volunteers_query = volunteers_query.filter(User.educational_level == edu_filter)
    
    if dept_filter:
        volunteers_query = volunteers_query.filter(User.department == dept_filter)
        
    if exp_filter:
        try:
            exp_years = int(exp_filter)
            volunteers_query = volunteers_query.filter(User.years_of_experience >= exp_years)
        except ValueError:
            pass

    # For the "Pending" section, we filter by pending status unless a search happened
    # If a search happened, we might want to show all matching volunteers regardless of status
    # or keep it separated. Let's provide both or filter the main view.
    
    if search_query or edu_filter or exp_filter or dept_filter:
        # If searching/filtering, show ALL matches but categorized
        search_results = volunteers_query.all()
        pending_volunteers = [v for v in search_results if v.account_status == 'pending']
        approved_volunteers = [v for v in search_results if v.account_status == 'approved']
    else:
        pending_volunteers = volunteers_query.filter_by(account_status='pending').all()
        approved_volunteers = [] # Only show approved if searching or explicitly requested?
    
    events = Event.query.order_by(Event.event_date.desc()).all()
    
    return render_template('admin_dashboard.html', 
                         stats=stats, 
                         pending_volunteers=pending_volunteers, 
                         approved_volunteers=approved_volunteers,
                          events=events,
                          recent_ratings=EventRating.query.order_by(EventRating.rating_id.desc()).limit(5).all(),
                          search_params={
                              'q': search_query,
                              'edu': edu_filter,
                              'exp': exp_filter,
                              'dept': dept_filter
                          })

@admin.route("/admin/approve_user/<int:volunteer_id>")
@login_required
def approve_user(volunteer_id):
    if current_user.user_type != 'admin':
        return redirect(url_for('main.home'))
    user = User.query.get_or_404(volunteer_id)
    user.account_status = 'approved'
    db.session.commit()
    flash(f'{user.full_name} has been approved.', 'success')
    return redirect(url_for('admin.dashboard'))

@admin.route("/admin/reject_user/<int:volunteer_id>")
@login_required
def reject_user(volunteer_id):
    if current_user.user_type != 'admin':
        return redirect(url_for('main.home'))
    user = User.query.get_or_404(volunteer_id)
    user.account_status = 'rejected'
    db.session.commit()
    flash(f'{user.full_name} has been rejected.', 'danger')
    return redirect(url_for('admin.dashboard'))

@admin.route("/admin/create_event", methods=['GET', 'POST'])
@login_required
def create_event():
    if current_user.user_type != 'admin':
        return redirect(url_for('main.home'))
    
    form = EventForm()
    if form.validate_on_submit():
        event = Event(
            event_name=form.event_name.data,
            description=form.description.data,
            location=form.location.data,
            event_date=form.event_date.data,
            event_time=form.event_time.data,
            duration_hours=form.duration_hours.data,
            volunteers_required=form.volunteers_required.data,
            skills_required=form.skills_required.data,
            event_status=form.event_status.data,
            created_by=current_user.volunteer_id
        )
        db.session.add(event)
        db.session.commit()
        flash('Event created successfully!', 'success')
        return redirect(url_for('admin.dashboard'))
    return render_template('create_event.html', title='Create New Event', form=form)

@admin.route("/admin/event/<int:event_id>/applications")
@login_required
def manage_applications(event_id):
    if current_user.user_type != 'admin':
        return redirect(url_for('main.home'))
    
    event = Event.query.get_or_404(event_id)
    applications = EventApplication.query.filter_by(event_id=event_id).all()
    return render_template('manage_applications.html', event=event, applications=applications)

@admin.route("/admin/application/<int:app_id>/<action>")
@login_required
def application_action(app_id, action):
    if current_user.user_type != 'admin':
        return redirect(url_for('main.home'))
    
    app = EventApplication.query.get_or_404(app_id)
    if action == 'approve':
        if app.application_status != 'approved':
            # CHECK CAPACITY
            if app.event.volunteers_registered >= app.event.volunteers_required:
                flash(f'Cannot approve. Event "{app.event.event_name}" has reached its capacity of {app.event.volunteers_required} volunteers.', 'warning')
                return redirect(url_for('admin.manage_applications', event_id=app.event_id))
            
            app.application_status = 'approved'
            app.reviewed_by = current_user.volunteer_id
            app.event.volunteers_registered += 1
            # Also could register them in attendance as 'registered' automatically or wait
    elif action == 'reject':
        if app.application_status == 'approved':
            app.event.volunteers_registered -= 1
        app.application_status = 'rejected'
        app.reviewed_by = current_user.volunteer_id
    
    db.session.commit()
    flash(f'Application {action}d successfully.', 'success')
    return redirect(url_for('admin.manage_applications', event_id=app.event_id))

@admin.route("/admin/event/<int:event_id>/edit", methods=['GET', 'POST'])
@login_required
def edit_event(event_id):
    if current_user.user_type != 'admin':
        return redirect(url_for('main.home'))
    
    event = Event.query.get_or_404(event_id)
    form = EventForm(obj=event)
    
    if form.validate_on_submit():
        previous_status = event.event_status
        
        event.event_name = form.event_name.data
        event.description = form.description.data
        event.location = form.location.data
        event.event_date = form.event_date.data
        event.event_time = form.event_time.data
        event.duration_hours = form.duration_hours.data
        event.volunteers_required = form.volunteers_required.data
        event.skills_required = form.skills_required.data
        event.event_status = form.event_status.data
        
        # Check for completion to credit hours
        if previous_status != 'completed' and event.event_status == 'completed':
            # Find all approved volunteers
            approved_apps = EventApplication.query.filter_by(event_id=event.event_id, application_status='approved').all()
            for app in approved_apps:
                # Check if attendance record already exists
                attendance = Attendance.query.filter_by(event_id=event.event_id, volunteer_id=app.volunteer_id).first()
                if not attendance:
                    attendance = Attendance(
                        event_id=event.event_id,
                        volunteer_id=app.volunteer_id,
                        attendance_status='confirmed',
                        confirmed_by=current_user.volunteer_id,
                        confirmed_at=datetime.utcnow(),
                        hours_credited=event.duration_hours
                    )
                    db.session.add(attendance)
                else:
                    attendance.attendance_status = 'confirmed'
                    attendance.confirmed_by = current_user.volunteer_id
                    attendance.confirmed_at = datetime.utcnow()
                    attendance.hours_credited = event.duration_hours
            
            flash(f'Event marked as completed. Hours credited to {len(approved_apps)} volunteers.', 'success')
        else:
            flash('Event updated successfully!', 'success')
            
        db.session.commit()
        return redirect(url_for('admin.dashboard'))
        
    return render_template('create_event.html', title='Edit Event', form=form, legend='Edit Event')
    
@admin.route("/admin/event/<int:event_id>/complete")
@login_required
def complete_event(event_id):
    if current_user.user_type != 'admin':
        return redirect(url_for('main.home'))
    
    event = Event.query.get_or_404(event_id)
    if event.event_status == 'completed':
        flash('Event is already completed.', 'info')
        return redirect(url_for('admin.dashboard'))
        
    event.event_status = 'completed'
    
    # Credit hours to all approved volunteers
    approved_apps = EventApplication.query.filter_by(event_id=event.event_id, application_status='approved').all()
    count = 0
    for app in approved_apps:
        attendance = Attendance.query.filter_by(event_id=event.event_id, volunteer_id=app.volunteer_id).first()
        if not attendance:
            attendance = Attendance(
                event_id=event.event_id,
                volunteer_id=app.volunteer_id,
                attendance_status='confirmed',
                confirmed_by=current_user.volunteer_id,
                confirmed_at=datetime.utcnow(),
                hours_credited=event.duration_hours
            )
            db.session.add(attendance)
            count += 1
        elif attendance.attendance_status != 'confirmed':
            attendance.attendance_status = 'confirmed'
            attendance.confirmed_by = current_user.volunteer_id
            attendance.confirmed_at = datetime.utcnow()
            attendance.hours_credited = event.duration_hours
            count += 1
            
    db.session.commit()
    flash(f'Event "{event.event_name}" completed. Hours credited to {count} volunteers.', 'success')
    return redirect(url_for('admin.dashboard'))

@admin.route("/admin/event/<int:event_id>/cancel")
@login_required
def cancel_event(event_id):
    if current_user.user_type != 'admin':
        return redirect(url_for('main.home'))
    
    event = Event.query.get_or_404(event_id)
    event.event_status = 'cancelled'
    db.session.commit()
    flash(f'Event "{event.event_name}" has been cancelled.', 'warning')
    return redirect(url_for('admin.dashboard'))

@admin.route("/admin/volunteer/<int:volunteer_id>/stats")
@login_required
def volunteer_stats(volunteer_id):
    if current_user.user_type != 'admin':
        return redirect(url_for('main.home'))
    
    volunteer = User.query.get_or_404(volunteer_id)
    attendance_records = Attendance.query.filter_by(volunteer_id=volunteer_id).join(Event).order_by(Event.event_date.desc()).all()
    applications = EventApplication.query.filter_by(volunteer_id=volunteer_id).join(Event).order_by(Event.event_date.desc()).all()
    
    total_hours = db.session.query(db.func.sum(Attendance.hours_credited)).filter_by(volunteer_id=volunteer_id).scalar() or 0
    
    return render_template('volunteer_stats.html', 
                           volunteer=volunteer, 
                           attendance_records=attendance_records, 
                           applications=applications,
                           total_hours=total_hours)

@admin.route("/admin/positions", methods=['GET', 'POST'])
@login_required
def manage_positions():
    if current_user.user_type != 'admin':
        return redirect(url_for('main.home'))
    
    form = PositionForm()
    if form.validate_on_submit():
        new_pos = Position(
            title=form.title.data,
            description=form.description.data,
            department=form.department.data
        )
        db.session.add(new_pos)
        db.session.commit()
        flash('New position added successfully!', 'success')
        return redirect(url_for('admin.manage_positions'))
    
    positions = Position.query.order_by(Position.created_at.desc()).all()
    return render_template('manage_positions.html', positions=positions, form=form)

@admin.route("/admin/position/<int:position_id>/delete")
@login_required
def delete_position(position_id):
    if current_user.user_type != 'admin':
        return redirect(url_for('main.home'))
    
    pos = Position.query.get_or_404(position_id)
    db.session.delete(pos)
    db.session.commit()
    flash('Position deleted.', 'info')
    return redirect(url_for('admin.manage_positions'))

@admin.route("/admin/position/<int:position_id>/applications")
@login_required
def manage_position_apps(position_id):
    if current_user.user_type != 'admin':
        return redirect(url_for('main.home'))
    
    pos = Position.query.get_or_404(position_id)
    apps = PositionApplication.query.filter_by(position_id=position_id).order_by(PositionApplication.applied_at.desc()).all()
    return render_template('manage_position_apps.html', position=pos, applications=apps)

@admin.route("/admin/position/application/<int:app_id>/<string:action>")
@login_required
def position_app_action(app_id, action):
    if current_user.user_type != 'admin':
        return redirect(url_for('main.home'))
    
    app = PositionApplication.query.get_or_404(app_id)
    if action == 'approve':
        app.status = 'approved'
        flash(f'Application for {app.applied_volunteer.full_name} approved.', 'success')
    elif action == 'reject':
        app.status = 'rejected'
        flash(f'Application for {app.applied_volunteer.full_name} rejected.', 'danger')
    
    db.session.commit()
    return redirect(url_for('admin.manage_position_apps', position_id=app.position_id))

@admin.route("/admin/certificates")
@login_required
def manage_certificates():
    if current_user.user_type != 'admin':
        return redirect(url_for('main.home'))
        
    requests = CertificateRequest.query.order_by(CertificateRequest.requested_at.desc()).all()
    return render_template('manage_certificates.html', requests=requests)

@admin.route("/admin/certificate/<int:req_id>/<action>")
@login_required
def process_certificate(req_id, action):
    if current_user.user_type != 'admin':
        return redirect(url_for('main.home'))
        
    req = CertificateRequest.query.get_or_404(req_id)
    if action == 'issue':
        req.request_status = 'issued'
        req.processed_at = datetime.utcnow()
        flash('Certificate marked as issued.', 'success')
    elif action == 'reject':
        req.request_status = 'rejected'
        req.processed_at = datetime.utcnow()
        flash('Certificate request rejected.', 'danger')
        
    db.session.commit()
    return redirect(url_for('admin.manage_certificates'))

@admin.route("/admin/ratings")
@login_required
def view_ratings():
    if current_user.user_type != 'admin':
        return redirect(url_for('main.home'))
    
    event_id = request.args.get('event_id', type=int)
    
    query = EventRating.query.order_by(db.desc(EventRating.rating_id))
    if event_id:
        query = query.filter_by(event_id=event_id)
    
    ratings = query.all()
    events = Event.query.all()
    
    return render_template('view_ratings.html', ratings=ratings, events=events, selected_event_id=event_id)
