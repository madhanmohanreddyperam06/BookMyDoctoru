from flask import Blueprint, jsonify
from flask_login import login_required, current_user
from app import db
from sqlalchemy import text

main = Blueprint('main', __name__)

@main.route('/')
def index():
    """Home page - API only"""
    return jsonify({
        'message': 'Doctor Appointment System API',
        'version': '1.0.0',
        'endpoints': {
            'auth': '/api/auth/*',
            'admin': '/admin/*',
            'doctor': '/doctor/*',
            'patient': '/patient/*',
            'video': '/video/*'
        }
    })

@main.route('/health')
def health_check():
    """Health check endpoint for monitoring"""
    try:
        db.session.execute(text('SELECT 1'))
        return jsonify({
            'status': 'healthy',
            'database': 'connected'
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'database': 'disconnected',
            'error': str(e)
        }), 503

