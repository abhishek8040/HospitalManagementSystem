from werkzeug.security import generate_password_hash
from .models import db, User, Department, Doctor, Patient

def seed_admin_and_defaults():
    # Seed admin
    admin_email = 'admin@hms.local'
    existing = User.query.filter_by(email=admin_email).first()
    if not existing:
        admin = User(
            email=admin_email,
            password=generate_password_hash('admin123'),
            role='admin',
            name='Admin',
            active=True,
        )
        db.session.add(admin)
    # Seed some departments
    defaults = [
        ('Cardiology', 'Heart and cardiovascular treatments'),
        ('Orthopedics', 'Bones and musculoskeletal treatments'),
        ('Dermatology', 'Skin related treatments'),
        ('Pediatrics', 'Child health services'),
        ('General Medicine', 'Primary care services'),
    ]
    for name, desc in defaults:
        if not Department.query.filter_by(name=name).first():
            db.session.add(Department(name=name, description=desc))
    db.session.commit()

    # Seed some sample doctors with details
    if not User.query.filter_by(email='dr.cardiology@hms.local').first():
        u = User(email='dr.cardiology@hms.local', password=generate_password_hash('doctor123'), role='doctor', name='Dr. Asha Mehra', active=True, phone='999-111-0001')
        db.session.add(u)
        db.session.flush()
        dept = Department.query.filter_by(name='Cardiology').first()
        db.session.add(Doctor(user_id=u.id, department_id=dept.id if dept else None, specialization='Interventional Cardiology', age=45, experience_years=18, photo_url='https://images.unsplash.com/photo-1537368910025-700350fe46c7?q=80&w=400', bio='Expert in coronary interventions and cardiac care.'))

    if not User.query.filter_by(email='dr.derma@hms.local').first():
        u = User(email='dr.derma@hms.local', password=generate_password_hash('doctor123'), role='doctor', name='Dr. Neeraj Kapoor', active=True, phone='999-111-0002')
        db.session.add(u)
        db.session.flush()
        dept = Department.query.filter_by(name='Dermatology').first()
        db.session.add(Doctor(user_id=u.id, department_id=dept.id if dept else None, specialization='Cosmetic Dermatology', age=39, experience_years=12, photo_url='https://images.unsplash.com/photo-1612349317150-e413f6a5b16d?q=80&w=400', bio='Specializes in skin rejuvenation and acne treatment.'))

    if not User.query.filter_by(email='dr.ortho@hms.local').first():
        u = User(email='dr.ortho@hms.local', password=generate_password_hash('doctor123'), role='doctor', name='Dr. Vikram Rao', active=True, phone='999-111-0003')
        db.session.add(u)
        db.session.flush()
        dept = Department.query.filter_by(name='Orthopedics').first()
        db.session.add(Doctor(user_id=u.id, department_id=dept.id if dept else None, specialization='Sports Orthopedics', age=42, experience_years=15, photo_url='https://images.unsplash.com/photo-1587613865763-4b8b0c88f3a1?q=80&w=400', bio='Knee and shoulder injury management for athletes.'))

    if not User.query.filter_by(email='dr.peds@hms.local').first():
        u = User(email='dr.peds@hms.local', password=generate_password_hash('doctor123'), role='doctor', name='Dr. Rhea Menon', active=True, phone='999-111-0004')
        db.session.add(u)
        db.session.flush()
        dept = Department.query.filter_by(name='Pediatrics').first()
        db.session.add(Doctor(user_id=u.id, department_id=dept.id if dept else None, specialization='Neonatology', age=36, experience_years=10, photo_url='https://images.unsplash.com/photo-1507537297725-24a1c029d3ca?q=80&w=400', bio='Compassionate care for newborns and infants.'))

    db.session.commit()

    # Seed some sample patients
    def ensure_patient(email, name, phone, address=None):
        if not User.query.filter_by(email=email).first():
            u = User(email=email, password=generate_password_hash('patient123'), role='patient', name=name, active=True, phone=phone)
            db.session.add(u)
            db.session.flush()
            p = Patient(user_id=u.id, address=address)
            db.session.add(p)

    ensure_patient('pat.arjun@hms.local', 'Arjun Singh', '888-222-1001', 'B-12, Green Park, Delhi')
    ensure_patient('pat.meera@hms.local', 'Meera Joshi', '888-222-1002', 'A-45, Koregaon Park, Pune')
    ensure_patient('pat.ravi@hms.local', 'Ravi Kumar', '888-222-1003', 'Sector 21, Noida')
    ensure_patient('pat.sana@hms.local', 'Sana Khan', '888-222-1004', 'Andheri West, Mumbai')

    db.session.commit()
