from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Doctor, Shift, Slot, Appointment, Prescription
from datetime import datetime, date, timedelta

doctor = Blueprint('doctor', __name__)

# Doctor access decorator
def doctor_required(f):
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_doctor():
            return jsonify({'error': 'Doctor access required'}), 403
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function
