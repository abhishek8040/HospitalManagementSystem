from flask import Blueprint, jsonify, request
from flask_login import login_required
from ..models import db, Doctor, Department, Appointment, Treatment

api_bp = Blueprint('api', __name__)

@api_bp.get('/doctors')
def api_doctors():
    spec = request.args.get('specialization')
    dept = request.args.get('department')
    q = Doctor.query
    if spec:
        q = q.filter(Doctor.specialization.ilike(f"%{spec}%"))
    if dept:
        q = q.join(Department).filter(Department.name.ilike(f"%{dept}%"))
    data = [
        {
            'id': d.id,
            'name': d.user.name,
            'specialization': d.specialization,
            'department': d.department.name if d.department else None
        } for d in q.all()
    ]
    return jsonify(data)

@api_bp.get('/appointments')
@login_required
def api_appointments_list():
    apps = Appointment.query.all()
    return jsonify([
        {
            'id': a.id,
            'patient': a.patient.user.name,
            'doctor': a.doctor.user.name,
            'date': a.date.isoformat(),
            'time': a.time.strftime('%H:%M'),
            'status': a.status
        } for a in apps
    ])

@api_bp.post('/appointments')
@login_required
def api_appointments_create():
    payload = request.get_json() or {}
    from datetime import datetime
    date_v = datetime.strptime(payload['date'], '%Y-%m-%d').date()
    time_v = datetime.strptime(payload['time'], '%H:%M').time()
    # Prevent double booking
    exists = Appointment.query.filter_by(doctor_id=payload['doctor_id'], date=date_v, time=time_v).first()
    if exists:
        return jsonify({'error': 'Slot already booked'}), 409
    appt = Appointment(
        patient_id=payload['patient_id'],
        doctor_id=payload['doctor_id'],
        date=date_v,
        time=time_v,
        status=payload.get('status', 'Booked')
    )
    db.session.add(appt)
    db.session.commit()
    return jsonify({'id': appt.id}), 201

@api_bp.put('/appointments/<int:id>')
@login_required
def api_appointments_update(id):
    appt = Appointment.query.get_or_404(id)
    payload = request.get_json() or {}
    appt.status = payload.get('status', appt.status)
    db.session.commit()
    return jsonify({'ok': True})

@api_bp.delete('/appointments/<int:id>')
@login_required
def api_appointments_delete(id):
    appt = Appointment.query.get_or_404(id)
    db.session.delete(appt)
    db.session.commit()
    return jsonify({'ok': True})
