from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime, date, time
from ..models import db, User, Doctor, Appointment, Treatment, Availability

doctor_bp = Blueprint('doctor', __name__)


def doctor_required():
    return current_user.is_authenticated and current_user.role == 'doctor'

@doctor_bp.before_request
def check_doctor():
    if request.endpoint and not doctor_required():
        return redirect(url_for('auth.login'))

@doctor_bp.route('/dashboard')
def dashboard():
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    upcoming = Appointment.query.filter_by(doctor_id=doctor.id, status='Booked').order_by(Appointment.date, Appointment.time).all()
    patients = {a.patient for a in Appointment.query.filter_by(doctor_id=doctor.id).all()}
    return render_template('doctor/dashboard.html', upcoming=upcoming, patients=patients)

@doctor_bp.route('/patients/<int:patient_id>/history')
def patient_history(patient_id):
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    # Show full history of this patient with this doctor and others for informed consultation
    apps = Appointment.query.filter_by(patient_id=patient_id).order_by(Appointment.date.desc(), Appointment.time.desc()).all()
    return render_template('doctor/patient_history.html', appointments=apps)

@doctor_bp.route('/appointments/<int:id>/status', methods=['POST'])
def set_status(id):
    appt = Appointment.query.get_or_404(id)
    status = request.form.get('status')
    if status in ['Completed', 'Cancelled']:
        appt.status = status
        db.session.commit()
        flash('Status updated', 'success')
    return redirect(url_for('doctor.dashboard'))

@doctor_bp.route('/appointments/<int:id>/treatment', methods=['GET','POST'])
def treatment(id):
    appt = Appointment.query.get_or_404(id)
    if request.method == 'POST':
        diag = request.form.get('diagnosis')
        pres = request.form.get('prescription')
        notes = request.form.get('notes')
        if not appt.treatment:
            tr = Treatment(appointment_id=appt.id, diagnosis=diag, prescription=pres, notes=notes)
            db.session.add(tr)
        else:
            appt.treatment.diagnosis = diag
            appt.treatment.prescription = pres
            appt.treatment.notes = notes
        db.session.commit()
        flash('Treatment saved', 'success')
        return redirect(url_for('doctor.dashboard'))
    return render_template('doctor/treatment.html', appointment=appt)

@doctor_bp.route('/availability', methods=['GET','POST'])
def availability():
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    if request.method == 'POST':
        day = datetime.strptime(request.form['day'], '%Y-%m-%d').date()
        start_t = datetime.strptime(request.form['start_time'], '%H:%M').time()
        end_t = datetime.strptime(request.form['end_time'], '%H:%M').time()
        av = Availability(doctor_id=doctor.id, day=day, start_time=start_t, end_time=end_t)
        db.session.add(av)
        db.session.commit()
        flash('Availability added', 'success')
        return redirect(url_for('doctor.availability'))
    slots = Availability.query.filter_by(doctor_id=doctor.id).order_by(Availability.day).all()
    return render_template('doctor/availability.html', slots=slots)
