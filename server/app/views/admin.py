from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash
from ..models import db, User, Doctor, Patient, Department, Appointment

admin_bp = Blueprint('admin', __name__)


def admin_required():
    return current_user.is_authenticated and current_user.role == 'admin'

@admin_bp.before_request
def check_admin():
    if request.endpoint and not admin_required():
        return redirect(url_for('auth.login'))

@admin_bp.route('/dashboard')
def dashboard():
    stats = {
        'doctors': Doctor.query.count(),
        'patients': Patient.query.count(),
        'appointments': Appointment.query.count(),
    }
    upcoming = Appointment.query.order_by(Appointment.date, Appointment.time).limit(10).all()
    return render_template('admin/dashboard.html', stats=stats, upcoming=upcoming)

@admin_bp.route('/doctors')
def doctors_list():
    q = request.args.get('q')
    if q:
        doctors = Doctor.query.join(User).filter(User.name.ilike(f"%{q}%")).all()
    else:
        doctors = Doctor.query.all()
    departments = Department.query.all()
    return render_template('admin/doctors.html', doctors=doctors, departments=departments)

@admin_bp.route('/doctors/create', methods=['POST'])
def doctors_create():
    email = request.form['email']
    name = request.form['name']
    spec = request.form['specialization']
    dept_id = request.form.get('department_id')
    temp_pw = email[::-1]
    user = User(email=email, password=generate_password_hash(temp_pw), role='doctor', name=name)  # hashed temp password
    if User.query.filter_by(email=email).first():
        flash('Email already exists', 'warning')
        return redirect(url_for('admin.doctors_list'))
    age = request.form.get('age')
    exp = request.form.get('experience_years')
    photo_url = request.form.get('photo_url')
    bio = request.form.get('bio')
    db.session.add(user)
    db.session.flush()
    doctor = Doctor(
        user_id=user.id,
        specialization=spec,
        department_id=int(dept_id) if dept_id else None,
        age=int(age) if age else None,
        experience_years=int(exp) if exp else None,
        photo_url=photo_url,
        bio=bio
    )
    db.session.add(doctor)
    db.session.commit()
    flash('Doctor created (temp password = reversed email).', 'success')
    return redirect(url_for('admin.doctors_list'))

@admin_bp.route('/doctors/<int:id>/update', methods=['POST'])
def doctors_update(id):
    doctor = Doctor.query.get_or_404(id)
    doctor.specialization = request.form.get('specialization')
    doctor.department_id = int(request.form.get('department_id')) if request.form.get('department_id') else None
    doctor.user.name = request.form.get('name')
    doctor.age = int(request.form.get('age')) if request.form.get('age') else doctor.age
    doctor.experience_years = int(request.form.get('experience_years')) if request.form.get('experience_years') else doctor.experience_years
    doctor.photo_url = request.form.get('photo_url', doctor.photo_url)
    doctor.bio = request.form.get('bio', doctor.bio)
    db.session.commit()
    flash('Doctor updated', 'success')
    return redirect(url_for('admin.doctors_list'))

@admin_bp.route('/doctors/<int:id>/blacklist', methods=['POST'])
def doctors_blacklist(id):
    doctor = Doctor.query.get_or_404(id)
    doctor.is_blacklisted = True
    doctor.user.active = False
    db.session.commit()
    flash('Doctor blacklisted', 'info')
    return redirect(url_for('admin.doctors_list'))

@admin_bp.route('/patients')
def patients_list():
    q = request.args.get('q')
    query = Patient.query.join(User)
    if q:
        query = query.filter((User.name.ilike(f"%{q}%")) | (User.email.ilike(f"%{q}%")) | (User.phone.ilike(f"%{q}%")))
    patients = query.all()
    return render_template('admin/patients.html', patients=patients)

@admin_bp.route('/patients/<int:id>/update', methods=['POST'])
def patients_update(id):
    patient = Patient.query.get_or_404(id)
    user = patient.user
    user.name = request.form.get('name', user.name)
    user.phone = request.form.get('phone', user.phone)
    patient.address = request.form.get('address', patient.address)
    db.session.commit()
    flash('Patient updated', 'success')
    return redirect(url_for('admin.patients_list'))

@admin_bp.route('/patients/<int:id>/blacklist', methods=['POST'])
def patients_blacklist(id):
    patient = Patient.query.get_or_404(id)
    patient.is_blacklisted = True
    patient.user.active = False
    db.session.commit()
    flash('Patient blacklisted', 'info')
    return redirect(url_for('admin.patients_list'))

@admin_bp.route('/appointments')
def appointments():
    apps = Appointment.query.order_by(Appointment.date.desc(), Appointment.time.desc()).all()
    return render_template('admin/appointments.html', appointments=apps)

@admin_bp.route('/appointments/<int:id>/status', methods=['POST'])
def appointments_set_status(id):
    appt = Appointment.query.get_or_404(id)
    status = request.form.get('status')
    if status in ['Booked', 'Completed', 'Cancelled']:
        appt.status = status
        db.session.commit()
        flash('Appointment status updated', 'success')
    else:
        flash('Invalid status', 'warning')
    return redirect(url_for('admin.appointments'))
