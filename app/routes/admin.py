from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import User, Admin, Doctor, Patient, Speciality, Shift, Slot, Appointment
from datetime import datetime, date, timedelta

admin = Blueprint('admin', __name__)

# Admin access decorator
def admin_required(f):
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@admin.route('/doctors/<int:doctor_id>/activate', methods=['POST'])
@login_required
@admin_required
def activate_doctor(doctor_id):
    """Activate a doctor"""
    doctor = Doctor.query.get_or_404(doctor_id)
    doctor.is_active = True
    db.session.commit()
    return jsonify({'success': True})

@admin.route('/doctors/<int:doctor_id>/deactivate', methods=['POST'])
@login_required
@admin_required
def deactivate_doctor(doctor_id):
    """Deactivate a doctor"""
    doctor = Doctor.query.get_or_404(doctor_id)
    doctor.is_active = False
    db.session.commit()
    return jsonify({'success': True})

@admin.route('/specialities/<int:speciality_id>/activate', methods=['POST'])
@login_required
@admin_required
def activate_speciality(speciality_id):
    """Activate a speciality"""
    speciality = Speciality.query.get_or_404(speciality_id)
    speciality.is_active = True
    db.session.commit()
    return jsonify({'success': True})

@admin.route('/specialities/<int:speciality_id>/deactivate', methods=['POST'])
@login_required
@admin_required
def deactivate_speciality(speciality_id):
    """Deactivate a speciality"""
    speciality = Speciality.query.get_or_404(speciality_id)
    speciality.is_active = False
    db.session.commit()
    return jsonify({'success': True})

@admin.route('/shifts/<int:shift_id>/cancel', methods=['POST'])
@login_required
@admin_required
def cancel_shift(shift_id):
    """Cancel a shift"""
    shift = Shift.query.get_or_404(shift_id)
    shift.is_active = False
    db.session.commit()
    return jsonify({'success': True})
