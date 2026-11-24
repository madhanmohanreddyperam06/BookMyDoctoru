from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Patient, Doctor, Speciality, Shift, Slot, Appointment, Prescription
from datetime import datetime, date, timedelta

patient = Blueprint('patient', __name__)

# Patient access decorator
def patient_required(f):
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_patient():
            return jsonify({'error': 'Patient access required'}), 403
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function
