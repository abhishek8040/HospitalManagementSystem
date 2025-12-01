import os
from flask import Flask, render_template
from flask_login import LoginManager, current_user
from .models import db, User

login_manager = LoginManager()
login_manager.login_view = 'auth.login'

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def create_app():
    app = Flask(__name__, template_folder='../templates', static_folder='../static')
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret')
    # Use instance folder for SQLite to avoid path confusion and stale files
    os.makedirs(app.instance_path, exist_ok=True)
    default_db = 'sqlite:///' + os.path.join(app.instance_path, 'hms.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', default_db)
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    login_manager.init_app(app)

    with app.app_context():
        from .seed import seed_admin_and_defaults
        db.create_all()
        seed_admin_and_defaults()

    from .views.auth import auth_bp
    from .views.admin import admin_bp
    from .views.doctor import doctor_bp
    from .views.patient import patient_bp
    from .views.api import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(doctor_bp, url_prefix='/doctor')
    app.register_blueprint(patient_bp, url_prefix='/patient')
    app.register_blueprint(api_bp, url_prefix='/api')

    @app.route('/')
    def index():
        # Public landing page if not authenticated, otherwise role dashboard
        if current_user.is_authenticated:
            from flask import redirect, url_for
            if current_user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
            if current_user.role == 'doctor':
                return redirect(url_for('doctor.dashboard'))
            return redirect(url_for('patient.dashboard'))
        # Basic stats for marketing splash
        from .models import Doctor, Patient, Appointment, Department
        stats = {
            'doctors': Doctor.query.count(),
            'patients': Patient.query.count(),
            'appointments': Appointment.query.count(),
            'departments': Department.query.count(),
        }
        return render_template('home.html', stats=stats)

    return app
