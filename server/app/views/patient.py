from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime
from ..models import db, User, Patient, Doctor, Department, Appointment, Availability

patient_bp = Blueprint('patient', __name__)


def patient_required():
    return current_user.is_authenticated and current_user.role == 'patient'

@patient_bp.before_request
def check_patient():
    if request.endpoint and not patient_required():
        return redirect(url_for('auth.login'))

@patient_bp.route('/dashboard')
def dashboard():
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    departments = Department.query.all()
    upcoming = Appointment.query.filter_by(patient_id=patient.id).order_by(Appointment.date, Appointment.time).all()
    completed = [a for a in upcoming if a.status == 'Completed']
    return render_template('patient/dashboard.html', departments=departments, upcoming=upcoming, completed=completed)

@patient_bp.route('/profile', methods=['GET','POST'])
def profile():
    user = User.query.get(current_user.id)
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    if request.method == 'POST':
        user.name = request.form.get('name')
        user.phone = request.form.get('phone')
        patient.address = request.form.get('address')
        db.session.commit()
        flash('Profile updated', 'success')
        return redirect(url_for('patient.profile'))
    return render_template('patient/profile.html', user=user, patient=patient)

@patient_bp.route('/search')
def search():
    spec = request.args.get('specialization')
    dept_id = request.args.get('department_id')
    q = Doctor.query
    if spec:
        q = q.filter(Doctor.specialization.ilike(f"%{spec}%"))
    if dept_id:
        q = q.filter(Doctor.department_id == int(dept_id))
    doctors = q.all()
    departments = Department.query.all()
    return render_template('patient/search.html', doctors=doctors, departments=departments)

@patient_bp.route('/book', methods=['GET','POST'])
def book():
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    if request.method == 'POST':
        doctor_id = int(request.form['doctor_id'])
        date_v = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
        time_v = datetime.strptime(request.form['time'], '%H:%M').time()
        # Prevent double booking for doctor at same date/time
        exists = Appointment.query.filter_by(doctor_id=doctor_id, date=date_v, time=time_v).first()
        if exists:
            flash('Selected slot is already booked', 'warning')
            return redirect(url_for('patient.book'))
        appt = Appointment(patient_id=patient.id, doctor_id=doctor_id, date=date_v, time=time_v, status='Booked')
        db.session.add(appt)
        db.session.commit()
        flash('Appointment booked', 'success')
        return redirect(url_for('patient.dashboard'))
    doctors = Doctor.query.all()
    return render_template('patient/book.html', doctors=doctors)

@patient_bp.route('/appointments/<int:id>/reschedule', methods=['POST'])
def reschedule(id):
    appt = Appointment.query.get_or_404(id)
    date_v = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
    time_v = datetime.strptime(request.form['time'], '%H:%M').time()
    exists = Appointment.query.filter_by(doctor_id=appt.doctor_id, date=date_v, time=time_v).first()
    if exists:
        flash('Selected slot unavailable', 'warning')
    else:
        appt.date = date_v
        appt.time = time_v
        db.session.commit()
        flash('Rescheduled successfully', 'success')
    return redirect(url_for('patient.dashboard'))

@patient_bp.route('/appointments/<int:id>/cancel', methods=['POST'])
def cancel(id):
    appt = Appointment.query.get_or_404(id)
    appt.status = 'Cancelled'
    db.session.commit()
    flash('Appointment cancelled', 'info')
    return redirect(url_for('patient.dashboard'))

@patient_bp.route('/appointments/<int:id>')
def appointment_detail(id):
    appt = Appointment.query.get_or_404(id)
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    if appt.patient_id != patient.id:
        flash('Not authorized', 'danger')
        return redirect(url_for('patient.dashboard'))
    return render_template('patient/appointment_detail.html', appointment=appt)
