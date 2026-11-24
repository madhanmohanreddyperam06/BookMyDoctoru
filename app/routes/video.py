from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Appointment
from datetime import datetime, timedelta, timezone

video = Blueprint('video', __name__)

@video.route('/consultation/<int:appointment_id>/start', methods=['POST'])
@login_required
def start_consultation(appointment_id):
    """Start video consultation (API endpoint)"""
    appointment = Appointment.query.get_or_404(appointment_id)

    # Verify access
    if current_user.is_doctor() and appointment.doctor_id != current_user.doctor.id:
        return jsonify({'success': False, 'message': 'Access denied'}), 403
    elif current_user.is_patient() and appointment.patient_id != current_user.patient.id:
        return jsonify({'success': False, 'message': 'Access denied'}), 403

    # Check if appointment is valid for video consultation
    now = datetime.now(timezone.utc)
    appointment_datetime = datetime.combine(appointment.date, appointment.start_time, tzinfo=timezone.utc)
    
    if appointment.status != 'confirmed' or now < appointment_datetime - timedelta(minutes=30):
        return jsonify({'success': False, 'message': 'Video consultation is not available at this time'}), 400
    
    if now > appointment_datetime + timedelta(hours=2):
        return jsonify({'success': False, 'message': 'Video consultation period has ended'}), 400
    
    if appointment.consultation_mode != 'online':
        return jsonify({'success': False, 'message': 'This is not an online consultation'}), 400

    room_id = f"room_{appointment.id}_{int(datetime.now(timezone.utc).timestamp())}"

    participant_name = ""
    if current_user.is_doctor() and current_user.doctor:
        participant_name = current_user.doctor.full_name
    elif current_user.is_patient() and current_user.patient:
        participant_name = current_user.patient.full_name
    else:
        participant_name = current_user.email

    return jsonify({
        'success': True,
        'room_id': room_id,
        'appointment_id': appointment.id,
        'participant_name': participant_name
    })

@video.route('/consultation/<int:appointment_id>/end', methods=['POST'])
@login_required
def end_consultation(appointment_id):
    """End video consultation (API endpoint)"""
    appointment = Appointment.query.get_or_404(appointment_id)

    # Verify access (only doctor can end consultation)
    if not current_user.is_doctor() or appointment.doctor_id != current_user.doctor.id:
        return jsonify({'success': False, 'message': 'Access denied'}), 403

    # Mark appointment as completed
    if appointment.status == 'confirmed':
        appointment.status = 'completed'
        appointment.payment_status = 'paid'
        db.session.commit()

    return jsonify({
        'success': True,
        'message': 'Consultation ended successfully'
    })
