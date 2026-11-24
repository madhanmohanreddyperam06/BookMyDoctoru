from flask import Flask, request, jsonify, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_bcrypt import Bcrypt
from flask_talisman import Talisman
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_socketio import SocketIO
from flask_cors import CORS
from datetime import timedelta
from config import config

db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()
bcrypt = Bcrypt()
socketio = SocketIO(cors_allowed_origins="*")
talisman = None
limiter = Limiter(key_func=get_remote_address)

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    bcrypt.init_app(app)
    limiter.init_app(app)
    socketio.init_app(app, cors_allowed_origins="*")
    
    if config_name == 'production':
        talisman.init_app(app, force_https=True)
    
    login_manager.login_view = 'main.index'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'

    @login_manager.unauthorized_handler
    def unauthorized():
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Unauthorized', 'message': 'Please log in to continue'}), 401
        return redirect(url_for('main.index'))
    
    @login_manager.user_loader
    def load_user(user_id):
        from app.models.user import User
        return User.query.get(int(user_id))
    
    app.jinja_env.globals['timedelta'] = timedelta
    
    CORS(app, supports_credentials=True, origins=[
        "http://localhost:5173", "http://127.0.0.1:5173",
        "http://localhost:5000", "http://127.0.0.1:5000",
        "http://localhost:3000", "http://127.0.0.1:3000"
    ])
    
    from app.routes.api import api as api_blueprint
    app.register_blueprint(api_blueprint)
    
    from app.routes.admin import admin as admin_blueprint
    app.register_blueprint(admin_blueprint, url_prefix='/admin')
    
    from app.routes.doctor import doctor as doctor_blueprint
    app.register_blueprint(doctor_blueprint, url_prefix='/doctor')
    
    from app.routes.patient import patient as patient_blueprint
    app.register_blueprint(patient_blueprint, url_prefix='/patient')
    
    from app.routes.video import video as video_blueprint
    app.register_blueprint(video_blueprint, url_prefix='/video')
    
    from app.routes.main import main as main_blueprint
    app.register_blueprint(main_blueprint)
    
    with app.app_context():
        try:
            from app.seed import seed_database_if_empty
            seed_database_if_empty()
        except Exception as e:
            app.logger.warning(f"Database seed check: {e}")
    
    return app

