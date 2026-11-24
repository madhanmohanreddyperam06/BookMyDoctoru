from flask import Blueprint, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User, Admin, Doctor, Patient, Speciality, Shift, Slot, Appointment, Prescription, Medicine
from datetime import datetime, date, timedelta, time, timezone

api = Blueprint('api', __name__, url_prefix='/api')

# Helper to serialize user
def serialize_user(user):
    if not user or not user.is_authenticated:
        return None
    data = {
        'id': user.id,
        'email': user.email,
        'role': user.role,
        'is_active': user.is_active
    }
    if user.is_admin() and user.admin:
        data.update({
            'first_name': user.admin.first_name,
            'last_name': user.admin.last_name,
            'full_name': user.admin.full_name,
            'phone': user.admin.phone,
            'profile_id': user.admin.id
        })
    elif user.is_doctor() and user.doctor:
        data.update({
            'first_name': user.doctor.first_name,
            'last_name': user.doctor.last_name,
            'full_name': user.doctor.full_name,
            'phone': user.doctor.phone,
            'speciality': user.doctor.speciality.name if user.doctor.speciality else '',
            'speciality_id': user.doctor.speciality_id,
            'consultation_mode': user.doctor.consultation_mode,
            'consultation_fee': user.doctor.consultation_fee,
            'experience_years': user.doctor.experience_years,
            'qualifications': user.doctor.qualifications,
            'profile_id': user.doctor.id
        })
    elif user.is_patient() and user.patient:
        data.update({
            'first_name': user.patient.first_name,
            'last_name': user.patient.last_name,
            'full_name': user.patient.full_name,
            'phone': user.patient.phone,
            'gender': user.patient.gender,
            'date_of_birth': user.patient.date_of_birth.strftime('%Y-%m-%d') if user.patient.date_of_birth else '',
            'blood_group': user.patient.blood_group,
            'profile_id': user.patient.id
        })
    return data

# ================= AUTH ENDPOINTS =================

@api.route('/auth/me', methods=['GET'])
def get_current_user():
    """Get authenticated user info"""
    if current_user.is_authenticated:
        return jsonify({
            'authenticated': True,
            'user': serialize_user(current_user)
        })
    return jsonify({
        'authenticated': False,
        'user': None
    })

@api.route('/auth/login', methods=['POST'])
def login():
    """Login with JSON or form payload"""
    data = request.get_json(silent=True) or request.form
    email = data.get('email', '').strip()
    password = data.get('password', '')
    remember = bool(data.get('remember', False))

    user = User.query.filter_by(email=email).first()
    if user and user.check_password(password) and user.is_active:
        login_user(user, remember=remember)
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'user': serialize_user(user)
        })
    return jsonify({
        'success': False,
        'message': 'Invalid email or password'
    }), 401

@api.route('/auth/register', methods=['POST'])
def register():
    """Register a new patient"""
    data = request.get_json(silent=True) or request.form
    email = data.get('email', '').strip()
    password = data.get('password', '')
    first_name = data.get('first_name', '').strip()
    last_name = data.get('last_name', '').strip()
    phone = data.get('phone', '').strip()
    country_code = data.get('country_code', '+91').strip()
    dob_str = data.get('date_of_birth')
    gender = data.get('gender', '')
    blood_group = data.get('blood_group', '')

    if not email or not password or not first_name or not last_name:
        return jsonify({'success': False, 'message': 'All required fields must be filled'}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({'success': False, 'message': 'Email already registered'}), 400

    try:
        user = User(email=email, password=password, role='patient')
        db.session.add(user)
        db.session.flush()

        dob = datetime.strptime(dob_str, '%Y-%m-%d').date() if dob_str else None
        formatted_phone = phone if phone.startswith('+') else f"{country_code} {phone}"

        patient = Patient(
            user_id=user.id,
            first_name=first_name,
            last_name=last_name,
            phone=formatted_phone,
            date_of_birth=dob,
            gender=gender,
            blood_group=blood_group
        )
        db.session.add(patient)
        db.session.commit()

        login_user(user)
        return jsonify({
            'success': True,
            'message': 'Registration successful',
            'user': serialize_user(user)
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Registration failed: {str(e)}'}), 500

@api.route('/auth/logout', methods=['POST', 'GET'])
def logout():
    """Logout current user"""
    if current_user.is_authenticated:
        logout_user()
    return jsonify({'success': True, 'message': 'Logged out successfully'})

@api.route('/auth/profile', methods=['GET', 'PUT'])
@login_required
def profile():
    """Get or update current user profile"""
    if request.method == 'PUT':
        data = request.get_json(silent=True) or {}
        first_name = data.get('first_name')
        last_name = data.get('last_name')
        phone = data.get('phone')

        if current_user.is_patient() and current_user.patient:
            if first_name: current_user.patient.first_name = first_name
            if last_name: current_user.patient.last_name = last_name
            if phone: current_user.patient.phone = phone
            if data.get('blood_group'): current_user.patient.blood_group = data.get('blood_group')
            if data.get('gender'): current_user.patient.gender = data.get('gender')
        elif current_user.is_doctor() and current_user.doctor:
            if first_name: current_user.doctor.first_name = first_name
            if last_name: current_user.doctor.last_name = last_name
            if phone: current_user.doctor.phone = phone
            if data.get('qualifications'): current_user.doctor.qualifications = data.get('qualifications')
            if data.get('consultation_fee'): current_user.doctor.consultation_fee = float(data.get('consultation_fee'))
        elif current_user.is_admin() and current_user.admin:
            if first_name: current_user.admin.first_name = first_name
            if last_name: current_user.admin.last_name = last_name
            if phone: current_user.admin.phone = phone

        db.session.commit()
        return jsonify({'success': True, 'user': serialize_user(current_user)})

    return jsonify({'success': True, 'user': serialize_user(current_user)})

# ================= PUBLIC ENDPOINTS =================

@api.route('/public/stats', methods=['GET'])
def get_public_stats():
    """Public platform statistics for landing page"""
    total_doctors = Doctor.query.filter_by(is_active=True).count()
    total_patients = Patient.query.count()
    total_appointments = Appointment.query.count()
    specialities_count = Speciality.query.filter_by(is_active=True).count()
    return jsonify({
        'total_doctors': max(total_doctors, 5),
        'total_patients': max(total_patients, 120),
        'total_appointments': max(total_appointments, 350),
        'specialities_count': max(specialities_count, 5),
        'satisfaction_rate': '99.4%'
    })

@api.route('/public/specialities', methods=['GET'])
def get_public_specialities():
    """List active specialities with doctor counts"""
    specialities = Speciality.query.filter_by(is_active=True).order_by(Speciality.name).all()
    data = []
    for s in specialities:
        data.append({
            'id': s.id,
            'name': s.name,
            'description': s.description,
            'active_doctors_count': s.get_active_doctors_count()
        })
    return jsonify({'specialities': data})

@api.route('/public/featured-doctors', methods=['GET'])
def get_public_doctors():
    """List featured active doctors"""
    doctors = Doctor.query.filter_by(is_active=True).limit(6).all()
    data = []
    for d in doctors:
        data.append({
            'id': d.id,
            'first_name': d.first_name,
            'last_name': d.last_name,
            'full_name': d.full_name,
            'speciality': d.speciality.name if d.speciality else '',
            'consultation_mode': d.consultation_mode,
            'consultation_fee': d.consultation_fee,
            'experience_years': d.experience_years or 5,
            'qualifications': d.qualifications or 'MBBS, MD',
            'rating': 4.9
        })
    return jsonify({'doctors': data})

# ================= PATIENT ENDPOINTS =================

@api.route('/patient/dashboard', methods=['GET'])
@login_required
def patient_dashboard():
    """Patient dashboard summary data"""
    if not current_user.is_patient():
        return jsonify({'error': 'Patient access required'}), 403

    p = current_user.patient
    upcoming = p.get_upcoming_appointments(limit=5)
    past = p.get_past_appointments(limit=5)

    def serialize_appointment(app):
        return {
            'id': app.id,
            'date': app.date.strftime('%Y-%m-%d'),
            'date_display': app.date.strftime('%d %b %Y'),
            'start_time': app.start_time.strftime('%H:%M'),
            'end_time': app.end_time.strftime('%H:%M'),
            'time_display': f"{app.start_time.strftime('%I:%M %p')} - {app.end_time.strftime('%I:%M %p')}",
            'consultation_mode': app.consultation_mode,
            'consultation_fee': app.consultation_fee,
            'status': app.status,
            'payment_status': app.payment_status,
            'video_link': app.video_link,
            'token_number': app.slot.token_number if app.slot else 1,
            'doctor': {
                'id': app.doctor.id,
                'full_name': app.doctor.full_name,
                'speciality': app.doctor.speciality.name if app.doctor.speciality else '',
                'phone': app.doctor.phone
            }
        }

    return jsonify({
        'patient': {
            'id': p.id,
            'full_name': p.full_name,
            'blood_group': p.blood_group,
            'gender': p.gender
        },
        'upcoming_appointments': [serialize_appointment(a) for a in upcoming],
        'past_appointments': [serialize_appointment(a) for a in past],
        'total_appointments': Appointment.query.filter_by(patient_id=p.id).count(),
        'prescriptions_count': Prescription.query.filter_by(patient_id=p.id).count()
    })

@api.route('/patient/doctors', methods=['GET'])
def list_doctors():
    """Browse and filter doctors"""
    mode = request.args.get('mode', 'all')
    speciality_id = request.args.get('speciality_id')
    query_str = request.args.get('search', '').strip()

    query = Doctor.query.filter_by(is_active=True)
    if mode in ['online', 'offline']:
        query = query.filter(Doctor.consultation_mode == mode)
    if speciality_id:
        query = query.filter(Doctor.speciality_id == int(speciality_id))
    if query_str:
        query = query.filter(
            (Doctor.first_name.ilike(f'%{query_str}%')) |
            (Doctor.last_name.ilike(f'%{query_str}%')) |
            (Doctor.qualifications.ilike(f'%{query_str}%'))
        )

    doctors = query.order_by(Doctor.first_name).all()
    data = []
    for d in doctors:
        data.append({
            'id': d.id,
            'first_name': d.first_name,
            'last_name': d.last_name,
            'full_name': d.full_name,
            'speciality': d.speciality.name if d.speciality else '',
            'speciality_id': d.speciality_id,
            'consultation_mode': d.consultation_mode,
            'consultation_fee': d.consultation_fee,
            'experience_years': d.experience_years or 5,
            'qualifications': d.qualifications or 'MBBS, MD',
            'phone': d.phone,
            'rating': 4.9
        })
    return jsonify({'doctors': data})

@api.route('/patient/doctors/<int:doctor_id>', methods=['GET'])
def get_doctor_details(doctor_id):
    """Doctor details + next 7 days shifts"""
    doctor = Doctor.query.filter_by(id=doctor_id, is_active=True).first_or_404()
    start_date = date.today()
    end_date = start_date + timedelta(days=7)

    shifts = Shift.query.filter(
        Shift.doctor_id == doctor.id,
        Shift.date >= start_date,
        Shift.date <= end_date,
        Shift.is_active == True
    ).order_by(Shift.date, Shift.start_time).all()

    shifts_data = []
    for s in shifts:
        available_slots_count = Slot.query.filter_by(shift_id=s.id, is_booked=False, is_locked=False).count()
        total_slots_count = Slot.query.filter_by(shift_id=s.id).count()
        shifts_data.append({
            'id': s.id,
            'date': s.date.strftime('%Y-%m-%d'),
            'date_display': s.date.strftime('%A, %d %b'),
            'start_time': s.start_time.strftime('%H:%M'),
            'end_time': s.end_time.strftime('%H:%M'),
            'time_display': f"{s.start_time.strftime('%I:%M %p')} - {s.end_time.strftime('%I:%M %p')}",
            'shift_type': s.shift_type,
            'consultation_mode': s.consultation_mode,
            'available_slots': available_slots_count,
            'total_slots': total_slots_count
        })

    return jsonify({
        'doctor': {
            'id': doctor.id,
            'first_name': doctor.first_name,
            'last_name': doctor.last_name,
            'full_name': doctor.full_name,
            'speciality': doctor.speciality.name if doctor.speciality else '',
            'consultation_mode': doctor.consultation_mode,
            'consultation_fee': doctor.consultation_fee,
            'experience_years': doctor.experience_years or 5,
            'qualifications': doctor.qualifications,
            'phone': doctor.phone
        },
        'shifts': shifts_data
    })

@api.route('/patient/shifts/<int:shift_id>/slots', methods=['GET'])
def get_shift_slots(shift_id):
    """Get all slots for a shift with live booking status"""
    shift = Shift.query.filter_by(id=shift_id).first_or_404()
    slots = Slot.query.filter_by(shift_id=shift.id).order_by(Slot.token_number).all()

    slots_data = []
    for slot in slots:
        slots_data.append({
            'id': slot.id,
            'token_number': slot.token_number,
            'token_display': f"Token #{slot.token_number:02d}",
            'start_time': slot.start_time.strftime('%H:%M'),
            'end_time': slot.end_time.strftime('%H:%M'),
            'time_display': f"{slot.start_time.strftime('%I:%M %p')} - {slot.end_time.strftime('%I:%M %p')}",
            'is_available': slot.is_available(),
            'is_booked': slot.is_booked,
            'is_locked': slot.is_locked
        })
    return jsonify({
        'shift_id': shift.id,
        'date': shift.date.strftime('%Y-%m-%d'),
        'shift_type': shift.shift_type,
        'slots': slots_data
    })

@api.route('/patient/book', methods=['POST'])
@login_required
def book_appointment_api():
    """Book an appointment for the current patient"""
    if not current_user.is_patient():
        return jsonify({'success': False, 'message': 'Patient access required'}), 403

    data = request.get_json(silent=True) or request.form
    doctor_id = data.get('doctor_id')
    shift_id = data.get('shift_id')
    slot_id = data.get('slot_id')

    if not doctor_id or not shift_id or not slot_id:
        return jsonify({'success': False, 'message': 'Doctor, shift, and slot must be specified'}), 400

    doctor = Doctor.query.filter_by(id=int(doctor_id), is_active=True).first_or_404()
    shift = Shift.query.filter_by(id=int(shift_id), doctor_id=doctor.id).first_or_404()
    slot = Slot.query.filter_by(id=int(slot_id), shift_id=shift.id).first_or_404()

    if not slot.is_available():
        return jsonify({'success': False, 'message': 'This slot is no longer available. Please select another slot.'}), 400

    patient_profile = current_user.patient
    try:
        slot.book_slot()
        appointment = Appointment(
            slot_id=slot.id,
            doctor_id=doctor.id,
            patient_id=patient_profile.id,
            date=shift.date,
            start_time=slot.start_time,
            end_time=slot.end_time,
            consultation_mode=doctor.consultation_mode,
            consultation_fee=doctor.consultation_fee,
            status='confirmed',
            payment_status='paid'
        )
        db.session.add(appointment)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': f'Appointment booked successfully! Token #{slot.token_number:02d}',
            'appointment_id': appointment.id,
            'token': slot.token_number,
            'date': shift.date.strftime('%Y-%m-%d'),
            'time': f"{slot.start_time.strftime('%I:%M %p')} - {slot.end_time.strftime('%I:%M %p')}"
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Booking failed: {str(e)}'}), 500

@api.route('/patient/appointments', methods=['GET'])
@login_required
def get_patient_appointments():
    """List all appointments for current patient"""
    if not current_user.is_patient():
        return jsonify({'error': 'Patient access required'}), 403

    status_filter = request.args.get('status')
    query = Appointment.query.filter_by(patient_id=current_user.patient.id)
    if status_filter and status_filter != 'all':
        query = query.filter_by(status=status_filter)

    appointments = query.order_by(Appointment.date.desc(), Appointment.start_time.desc()).all()
    data = []
    for app in appointments:
        data.append({
            'id': app.id,
            'date': app.date.strftime('%Y-%m-%d'),
            'date_display': app.date.strftime('%d %b %Y'),
            'start_time': app.start_time.strftime('%H:%M'),
            'end_time': app.end_time.strftime('%H:%M'),
            'time_display': f"{app.start_time.strftime('%I:%M %p')} - {app.end_time.strftime('%I:%M %p')}",
            'consultation_mode': app.consultation_mode,
            'consultation_fee': app.consultation_fee,
            'status': app.status,
            'payment_status': app.payment_status,
            'video_link': app.video_link,
            'token_number': app.slot.token_number if app.slot else 1,
            'has_prescription': app.prescription is not None,
            'prescription_id': app.prescription.id if app.prescription else None,
            'doctor': {
                'id': app.doctor.id,
                'full_name': app.doctor.full_name,
                'speciality': app.doctor.speciality.name if app.doctor.speciality else '',
                'phone': app.doctor.phone
            }
        })
    return jsonify({'appointments': data})

@api.route('/patient/appointments/<int:appointment_id>', methods=['GET'])
@login_required
def get_patient_appointment_detail(appointment_id):
    """Get single appointment details"""
    if not current_user.is_patient():
        return jsonify({'error': 'Patient access required'}), 403

    app = Appointment.query.filter_by(id=appointment_id, patient_id=current_user.patient.id).first_or_404()
    return jsonify({
        'appointment': {
            'id': app.id,
            'date': app.date.strftime('%Y-%m-%d'),
            'date_display': app.date.strftime('%A, %d %B %Y'),
            'start_time': app.start_time.strftime('%H:%M'),
            'end_time': app.end_time.strftime('%H:%M'),
            'time_display': f"{app.start_time.strftime('%I:%M %p')} - {app.end_time.strftime('%I:%M %p')}",
            'consultation_mode': app.consultation_mode,
            'consultation_fee': app.consultation_fee,
            'status': app.status,
            'payment_status': app.payment_status,
            'video_link': app.video_link,
            'token_number': app.slot.token_number if app.slot else 1,
            'doctor': {
                'id': app.doctor.id,
                'full_name': app.doctor.full_name,
                'speciality': app.doctor.speciality.name if app.doctor.speciality else '',
                'phone': app.doctor.phone,
                'qualifications': app.doctor.qualifications
            },
            'prescription': {
                'id': app.prescription.id,
                'diagnosis': app.prescription.diagnosis,
                'symptoms': app.prescription.symptoms,
                'notes': app.prescription.notes,
                'follow_up_instructions': app.prescription.follow_up_instructions,
                'follow_up_date': app.prescription.follow_up_date.strftime('%Y-%m-%d') if app.prescription.follow_up_date else ''
            } if app.prescription else None
        }
    })

@api.route('/patient/appointments/<int:appointment_id>/cancel', methods=['POST'])
@login_required
def cancel_patient_appointment(appointment_id):
    """Cancel patient appointment"""
    if not current_user.is_patient():
        return jsonify({'success': False, 'message': 'Patient access required'}), 403

    app = Appointment.query.filter_by(id=appointment_id, patient_id=current_user.patient.id).first_or_404()
    if app.cancel_appointment():
        return jsonify({'success': True, 'message': 'Appointment cancelled successfully'})
    return jsonify({'success': False, 'message': 'Unable to cancel this appointment'}), 400

@api.route('/patient/medical-history', methods=['GET'])
@login_required
def get_medical_history():
    """Get patient medical history & prescriptions"""
    if not current_user.is_patient():
        return jsonify({'error': 'Patient access required'}), 403

    prescriptions = Prescription.query.filter_by(patient_id=current_user.patient.id).order_by(Prescription.created_at.desc()).all()
    data = []
    for p in prescriptions:
        data.append({
            'id': p.id,
            'appointment_id': p.appointment_id,
            'date': p.created_at.strftime('%d %b %Y'),
            'diagnosis': p.diagnosis,
            'symptoms': p.symptoms,
            'notes': p.notes,
            'follow_up_instructions': p.follow_up_instructions,
            'follow_up_date': p.follow_up_date.strftime('%d %b %Y') if p.follow_up_date else 'None',
            'doctor': {
                'id': p.doctor.id,
                'full_name': p.doctor.full_name,
                'speciality': p.doctor.speciality.name if p.doctor.speciality else ''
            }
        })
    return jsonify({'prescriptions': data})

@api.route('/patient/prescriptions/<int:prescription_id>', methods=['GET'])
@login_required
def get_prescription_detail(prescription_id):
    """Get full prescription receipt details"""
    p = Prescription.query.get_or_404(prescription_id)
    if current_user.is_patient() and p.patient_id != current_user.patient.id:
        return jsonify({'error': 'Access denied'}), 403
    elif current_user.is_doctor() and p.doctor_id != current_user.doctor.id:
        return jsonify({'error': 'Access denied'}), 403

    return jsonify({
        'prescription': {
            'id': p.id,
            'appointment_id': p.appointment_id,
            'date': p.created_at.strftime('%d %B %Y'),
            'diagnosis': p.diagnosis,
            'symptoms': p.symptoms,
            'notes': p.notes,
            'follow_up_instructions': p.follow_up_instructions,
            'follow_up_date': p.follow_up_date.strftime('%d %B %Y') if p.follow_up_date else 'Not scheduled',
            'doctor': {
                'full_name': p.doctor.full_name,
                'speciality': p.doctor.speciality.name if p.doctor.speciality else '',
                'qualifications': p.doctor.qualifications,
                'phone': p.doctor.phone
            },
            'patient': {
                'full_name': p.patient.full_name,
                'phone': p.patient.phone,
                'gender': p.patient.gender,
                'blood_group': p.patient.blood_group,
                'date_of_birth': p.patient.date_of_birth.strftime('%Y-%m-%d') if p.patient.date_of_birth else ''
            }
        }
    })

# ================= DOCTOR ENDPOINTS =================

@api.route('/doctor/dashboard', methods=['GET'])
@login_required
def doctor_dashboard():
    """Doctor dashboard summary data"""
    if not current_user.is_doctor():
        return jsonify({'error': 'Doctor access required'}), 403

    doc = current_user.doctor
    today_apps = doc.get_today_appointments()
    upcoming_apps = doc.get_upcoming_appointments(limit=5)

    start_of_week = date.today() - timedelta(days=date.today().weekday())
    end_of_week = start_of_week + timedelta(days=6)
    week_shifts = Shift.query.filter(
        Shift.doctor_id == doc.id,
        Shift.date >= start_of_week,
        Shift.date <= end_of_week,
        Shift.is_active == True
    ).order_by(Shift.date, Shift.start_time).all()

    def serialize_doc_app(app):
        return {
            'id': app.id,
            'date': app.date.strftime('%Y-%m-%d'),
            'date_display': app.date.strftime('%d %b %Y'),
            'start_time': app.start_time.strftime('%H:%M'),
            'end_time': app.end_time.strftime('%H:%M'),
            'time_display': f"{app.start_time.strftime('%I:%M %p')} - {app.end_time.strftime('%I:%M %p')}",
            'consultation_mode': app.consultation_mode,
            'status': app.status,
            'token_number': app.slot.token_number if app.slot else 1,
            'video_link': app.video_link,
            'has_prescription': app.prescription is not None,
            'patient': {
                'id': app.patient.id,
                'full_name': app.patient.full_name,
                'phone': app.patient.phone,
                'gender': app.patient.gender,
                'blood_group': app.patient.blood_group
            }
        }

    return jsonify({
        'doctor': {
            'id': doc.id,
            'full_name': doc.full_name,
            'speciality': doc.speciality.name if doc.speciality else '',
            'mode': doc.consultation_mode
        },
        'today_appointments': [serialize_doc_app(a) for a in today_apps],
        'upcoming_appointments': [serialize_doc_app(a) for a in upcoming_apps],
        'shifts_this_week_count': len(week_shifts),
        'total_appointments_count': Appointment.query.filter_by(doctor_id=doc.id).count()
    })

@api.route('/doctor/schedule', methods=['GET'])
@login_required
def doctor_schedule():
    """Weekly schedule view for doctor"""
    if not current_user.is_doctor():
        return jsonify({'error': 'Doctor access required'}), 403

    doc = current_user.doctor
    start_date_str = request.args.get('start_date')
    start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date() if start_date_str else date.today()
    end_date = start_date + timedelta(days=6)

    shifts = Shift.query.filter(
        Shift.doctor_id == doc.id,
        Shift.date >= start_date,
        Shift.date <= end_date,
        Shift.is_active == True
    ).order_by(Shift.date, Shift.start_time).all()

    data = []
    for s in shifts:
        slots = Slot.query.filter_by(shift_id=s.id).order_by(Slot.token_number).all()
        slots_data = []
        for slot in slots:
            app = Appointment.query.filter_by(slot_id=slot.id).first()
            slots_data.append({
                'id': slot.id,
                'token': slot.token_number,
                'time': f"{slot.start_time.strftime('%I:%M %p')} - {slot.end_time.strftime('%I:%M %p')}",
                'is_booked': slot.is_booked,
                'patient_name': app.patient.full_name if app else None,
                'status': app.status if app else ('Booked' if slot.is_booked else 'Available')
            })
        data.append({
            'id': s.id,
            'date': s.date.strftime('%Y-%m-%d'),
            'date_display': s.date.strftime('%A, %d %b'),
            'shift_type': s.shift_type,
            'time_display': f"{s.start_time.strftime('%I:%M %p')} - {s.end_time.strftime('%I:%M %p')}",
            'mode': s.consultation_mode,
            'slots': slots_data
        })
    return jsonify({'schedule': data})

@api.route('/doctor/appointments', methods=['GET'])
@login_required
def doctor_appointments():
    """List doctor appointments with filters"""
    if not current_user.is_doctor():
        return jsonify({'error': 'Doctor access required'}), 403

    doc = current_user.doctor
    status = request.args.get('status')
    query = Appointment.query.filter_by(doctor_id=doc.id)
    if status and status != 'all':
        query = query.filter_by(status=status)

    apps = query.order_by(Appointment.date.desc(), Appointment.start_time.desc()).all()
    data = []
    for a in apps:
        data.append({
            'id': a.id,
            'date': a.date.strftime('%Y-%m-%d'),
            'date_display': a.date.strftime('%d %b %Y'),
            'start_time': a.start_time.strftime('%H:%M'),
            'end_time': a.end_time.strftime('%H:%M'),
            'time_display': f"{a.start_time.strftime('%I:%M %p')} - {a.end_time.strftime('%I:%M %p')}",
            'consultation_mode': a.consultation_mode,
            'status': a.status,
            'payment_status': a.payment_status,
            'video_link': a.video_link,
            'token_number': a.slot.token_number if a.slot else 1,
            'has_prescription': a.prescription is not None,
            'patient': {
                'id': a.patient.id,
                'full_name': a.patient.full_name,
                'phone': a.patient.phone,
                'gender': a.patient.gender,
                'blood_group': a.patient.blood_group
            }
        })
    return jsonify({'appointments': data})

@api.route('/doctor/appointments/<int:appointment_id>/status', methods=['POST'])
@login_required
def update_appointment_status_api(appointment_id):
    """Doctor updates status of an appointment"""
    if not current_user.is_doctor():
        return jsonify({'success': False, 'message': 'Doctor access required'}), 403

    app = Appointment.query.filter_by(id=appointment_id, doctor_id=current_user.doctor.id).first_or_404()
    data = request.get_json(silent=True) or request.form
    new_status = data.get('status')

    if new_status in ['confirmed', 'completed', 'cancelled', 'no_show']:
        if new_status == 'completed':
            app.complete_appointment()
        elif new_status == 'cancelled':
            app.cancel_appointment()
        elif new_status == 'no_show':
            app.mark_no_show()
        else:
            app.status = new_status
            db.session.commit()
        return jsonify({'success': True, 'message': f'Status updated to {new_status}'})
    return jsonify({'success': False, 'message': 'Invalid status'}), 400

@api.route('/doctor/appointments/<int:appointment_id>/prescription', methods=['GET', 'POST'])
@login_required
def manage_prescription_api(appointment_id):
    """Get or save prescription for appointment"""
    if not current_user.is_doctor():
        return jsonify({'error': 'Doctor access required'}), 403

    app = Appointment.query.filter_by(id=appointment_id, doctor_id=current_user.doctor.id).first_or_404()

    if request.method == 'POST':
        data = request.get_json(silent=True) or request.form
        diagnosis = data.get('diagnosis', '')
        symptoms = data.get('symptoms', '')
        notes = data.get('notes', '')
        follow_up_instructions = data.get('follow_up_instructions', '')
        follow_up_date_str = data.get('follow_up_date')
        follow_up_date = datetime.strptime(follow_up_date_str, '%Y-%m-%d').date() if follow_up_date_str else None

        if app.prescription:
            p = app.prescription
            p.diagnosis = diagnosis
            p.symptoms = symptoms
            p.notes = notes
            p.follow_up_instructions = follow_up_instructions
            p.follow_up_date = follow_up_date
        else:
            p = Prescription(
                appointment_id=app.id,
                doctor_id=current_user.doctor.id,
                patient_id=app.patient_id,
                diagnosis=diagnosis,
                symptoms=symptoms,
                notes=notes,
                follow_up_instructions=follow_up_instructions,
                follow_up_date=follow_up_date
            )
            db.session.add(p)

        # Also complete appointment when prescription is written
        if app.status != 'completed':
            app.status = 'completed'

        db.session.commit()
        return jsonify({'success': True, 'message': 'Prescription saved successfully!'})

    # GET
    p = app.prescription
    return jsonify({
        'prescription': {
            'diagnosis': p.diagnosis if p else '',
            'symptoms': p.symptoms if p else '',
            'notes': p.notes if p else '',
            'follow_up_instructions': p.follow_up_instructions if p else '',
            'follow_up_date': p.follow_up_date.strftime('%Y-%m-%d') if p and p.follow_up_date else ''
        } if p else None,
        'patient': {
            'full_name': app.patient.full_name,
            'phone': app.patient.phone,
            'blood_group': app.patient.blood_group
        }
    })

@api.route('/doctor/appointments/<int:appointment_id>/video-link', methods=['POST'])
@login_required
def update_video_link(appointment_id):
    """Doctor adds custom video link"""
    if not current_user.is_doctor():
        return jsonify({'success': False, 'message': 'Doctor access required'}), 403

    app = Appointment.query.filter_by(id=appointment_id, doctor_id=current_user.doctor.id).first_or_404()
    data = request.get_json(silent=True) or request.form
    video_link = data.get('video_link', '')
    if app.add_video_link(video_link):
        return jsonify({'success': True, 'message': 'Video link updated'})
    return jsonify({'success': False, 'message': 'Cannot add video link to offline appointment'}), 400

# ================= ADMIN ENDPOINTS =================

@api.route('/admin/dashboard', methods=['GET'])
@login_required
def admin_dashboard():
    """Admin dashboard stats"""
    if not current_user.is_admin():
        return jsonify({'error': 'Admin access required'}), 403

    today = date.today()
    start_of_week = today - timedelta(days=today.weekday())
    start_of_month = today.replace(day=1)

    total_appointments_today = Appointment.query.filter_by(date=today).count()
    total_appointments_week = Appointment.query.filter(Appointment.date >= start_of_week, Appointment.date <= today).count()
    total_appointments_month = Appointment.query.filter(Appointment.date >= start_of_month, Appointment.date <= today).count()

    total_doctors = Doctor.query.filter_by(is_active=True).count()
    total_patients = Patient.query.count()

    revenue_today = db.session.query(db.func.sum(Appointment.consultation_fee)).filter(
        Appointment.date == today,
        Appointment.payment_status == 'paid'
    ).scalar() or 0

    revenue_month = db.session.query(db.func.sum(Appointment.consultation_fee)).filter(
        Appointment.date >= start_of_month,
        Appointment.date <= today,
        Appointment.payment_status == 'paid'
    ).scalar() or 0

    recent_apps = Appointment.query.order_by(Appointment.created_at.desc()).limit(6).all()
    recent_data = []
    for a in recent_apps:
        recent_data.append({
            'id': a.id,
            'date': a.date.strftime('%d %b %Y'),
            'time': f"{a.start_time.strftime('%I:%M %p')}",
            'patient_name': a.patient.full_name,
            'doctor_name': a.doctor.full_name,
            'status': a.status,
            'fee': a.consultation_fee
        })

    return jsonify({
        'stats': {
            'total_appointments_today': total_appointments_today,
            'total_appointments_week': total_appointments_week,
            'total_appointments_month': total_appointments_month,
            'total_doctors': total_doctors,
            'total_patients': total_patients,
            'revenue_today': float(revenue_today),
            'revenue_month': float(revenue_month)
        },
        'recent_appointments': recent_data
    })

@api.route('/admin/doctors', methods=['GET'])
@login_required
def admin_doctors():
    """List all doctors with full administrative details"""
    if not current_user.is_admin():
        return jsonify({'error': 'Admin access required'}), 403

    doctors = Doctor.query.order_by(Doctor.first_name).all()
    data = []
    for d in doctors:
        data.append({
            'id': d.id,
            'user_id': d.user_id,
            'email': d.user.email if d.user else '',
            'first_name': d.first_name,
            'last_name': d.last_name,
            'full_name': d.full_name,
            'phone': d.phone,
            'speciality': d.speciality.name if d.speciality else '',
            'speciality_id': d.speciality_id,
            'consultation_mode': d.consultation_mode,
            'consultation_fee': d.consultation_fee,
            'experience_years': d.experience_years,
            'qualifications': d.qualifications,
            'is_active': d.is_active
        })
    return jsonify({'doctors': data})

@api.route('/admin/doctors/add', methods=['POST'])
@login_required
def admin_add_doctor():
    """Add a new doctor user and profile"""
    if not current_user.is_admin():
        return jsonify({'success': False, 'message': 'Admin access required'}), 403

    data = request.get_json(silent=True) or request.form
    email = data.get('email', '').strip()
    password = data.get('password', '')
    first_name = data.get('first_name', '').strip()
    last_name = data.get('last_name', '').strip()
    phone = data.get('phone', '').strip()
    speciality_id = data.get('speciality_id')
    consultation_mode = data.get('consultation_mode', 'online')
    consultation_fee = float(data.get('consultation_fee', 500))
    experience_years = int(data.get('experience_years', 5)) if data.get('experience_years') else None
    qualifications = data.get('qualifications', 'MBBS, MD')

    if User.query.filter_by(email=email).first():
        return jsonify({'success': False, 'message': 'Email already exists'}), 400

    try:
        user = User(email=email, password=password, role='doctor')
        db.session.add(user)
        db.session.flush()

        doc = Doctor(
            user_id=user.id,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            speciality_id=int(speciality_id) if speciality_id else None,
            consultation_mode=consultation_mode,
            consultation_fee=consultation_fee,
            experience_years=experience_years,
            qualifications=qualifications
        )
        db.session.add(doc)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Doctor added successfully!'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Failed to add doctor: {str(e)}'}), 500

@api.route('/admin/doctors/<int:doctor_id>/toggle', methods=['POST'])
@login_required
def admin_toggle_doctor(doctor_id):
    """Toggle doctor active/inactive"""
    if not current_user.is_admin():
        return jsonify({'success': False, 'message': 'Admin access required'}), 403

    doc = Doctor.query.get_or_404(doctor_id)
    doc.is_active = not doc.is_active
    db.session.commit()
    return jsonify({'success': True, 'is_active': doc.is_active})

@api.route('/admin/specialities', methods=['GET'])
@login_required
def admin_specialities():
    """List specialities for management"""
    if not current_user.is_admin():
        return jsonify({'error': 'Admin access required'}), 403

    specs = Speciality.query.order_by(Speciality.name).all()
    data = []
    for s in specs:
        data.append({
            'id': s.id,
            'name': s.name,
            'description': s.description,
            'is_active': s.is_active,
            'doctor_count': s.get_active_doctors_count()
        })
    return jsonify({'specialities': data})

@api.route('/admin/specialities/add', methods=['POST'])
@login_required
def admin_add_speciality():
    """Create a new speciality"""
    if not current_user.is_admin():
        return jsonify({'success': False, 'message': 'Admin access required'}), 403

    data = request.get_json(silent=True) or request.form
    name = data.get('name', '').strip()
    description = data.get('description', '').strip()

    if Speciality.query.filter_by(name=name).first():
        return jsonify({'success': False, 'message': 'Speciality already exists'}), 400

    try:
        spec = Speciality(name=name, description=description)
        db.session.add(spec)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Speciality created successfully!'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Failed: {str(e)}'}), 500

@api.route('/admin/specialities/<int:speciality_id>/toggle', methods=['POST'])
@login_required
def admin_toggle_speciality(speciality_id):
    """Toggle speciality active/inactive"""
    if not current_user.is_admin():
        return jsonify({'success': False, 'message': 'Admin access required'}), 403

    spec = Speciality.query.get_or_404(speciality_id)
    spec.is_active = not spec.is_active
    db.session.commit()
    return jsonify({'success': True, 'is_active': spec.is_active})

@api.route('/admin/shifts', methods=['GET'])
@login_required
def admin_shifts():
    """List doctor shifts"""
    if not current_user.is_admin():
        return jsonify({'error': 'Admin access required'}), 403

    shifts = Shift.query.join(Doctor).order_by(Shift.date.desc(), Shift.start_time).limit(50).all()
    data = []
    for s in shifts:
        slots_count = Slot.query.filter_by(shift_id=s.id).count()
        booked_count = Slot.query.filter_by(shift_id=s.id, is_booked=True).count()
        data.append({
            'id': s.id,
            'date': s.date.strftime('%Y-%m-%d'),
            'date_display': s.date.strftime('%d %b %Y'),
            'start_time': s.start_time.strftime('%H:%M'),
            'end_time': s.end_time.strftime('%H:%M'),
            'time_display': f"{s.start_time.strftime('%I:%M %p')} - {s.end_time.strftime('%I:%M %p')}",
            'shift_type': s.shift_type,
            'consultation_mode': s.consultation_mode,
            'max_patients': s.max_patients,
            'is_active': s.is_active,
            'slots_count': slots_count,
            'booked_count': booked_count,
            'doctor': {
                'id': s.doctor.id,
                'full_name': s.doctor.full_name,
                'speciality': s.doctor.speciality.name if s.doctor.speciality else ''
            }
        })
    return jsonify({'shifts': data})

@api.route('/admin/shifts/add', methods=['POST'])
@login_required
def admin_add_shift():
    """Add shift with automatic 15-minute slot generation"""
    if not current_user.is_admin():
        return jsonify({'success': False, 'message': 'Admin access required'}), 403

    data = request.get_json(silent=True) or request.form
    doctor_id = data.get('doctor_id')
    shift_date_str = data.get('date')
    start_time_str = data.get('start_time')
    end_time_str = data.get('end_time')
    shift_type = data.get('shift_type', 'morning')
    consultation_mode = data.get('consultation_mode', 'online')
    max_patients = int(data.get('max_patients', 12))

    try:
        shift_date = datetime.strptime(shift_date_str, '%Y-%m-%d').date()
        start_t = datetime.strptime(start_time_str, '%H:%M').time()
        end_t = datetime.strptime(end_time_str, '%H:%M').time()

        shift = Shift(
            doctor_id=int(doctor_id),
            date=shift_date,
            start_time=start_t,
            end_time=end_t,
            shift_type=shift_type,
            consultation_mode=consultation_mode,
            max_patients=max_patients
        )
        db.session.add(shift)
        db.session.flush()

        slots = Slot.generate_slots_for_shift(shift, slot_duration_minutes=15)
        db.session.add_all(slots)
        db.session.commit()

        return jsonify({'success': True, 'message': f'Shift and {len(slots)} slots created successfully!'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Failed to create shift: {str(e)}'}), 500

@api.route('/admin/shifts/<int:shift_id>/cancel', methods=['POST'])
@login_required
def admin_cancel_shift(shift_id):
    """Cancel a shift"""
    if not current_user.is_admin():
        return jsonify({'success': False, 'message': 'Admin access required'}), 403

    s = Shift.query.get_or_404(shift_id)
    s.is_active = False
    db.session.commit()
    return jsonify({'success': True, 'message': 'Shift cancelled'})

# ================= VIDEO CONSULTATION ENDPOINTS =================

@api.route('/video/consultation/<int:appointment_id>', methods=['GET'])
@login_required
def get_video_consultation(appointment_id):
    """Validate and get consultation data for video room"""
    app = Appointment.query.get_or_404(appointment_id)

    # Permission check
    if current_user.is_doctor():
        if app.doctor_id != current_user.doctor.id:
            return jsonify({'success': False, 'message': 'Access denied'}), 403
    elif current_user.is_patient():
        if app.patient_id != current_user.patient.id:
            return jsonify({'success': False, 'message': 'Access denied'}), 403
    elif not current_user.is_admin():
        return jsonify({'success': False, 'message': 'Access denied'}), 403

    return jsonify({
        'success': True,
        'appointment': {
            'id': app.id,
            'date': app.date.strftime('%d %b %Y'),
            'time': f"{app.start_time.strftime('%I:%M %p')} - {app.end_time.strftime('%I:%M %p')}",
            'status': app.status,
            'doctor': {
                'id': app.doctor.id,
                'full_name': app.doctor.full_name,
                'speciality': app.doctor.speciality.name if app.doctor.speciality else ''
            },
            'patient': {
                'id': app.patient.id,
                'full_name': app.patient.full_name,
                'blood_group': app.patient.blood_group
            }
        },
        'user_role': current_user.role,
        'participant_name': current_user.doctor.full_name if current_user.is_doctor() else (current_user.patient.full_name if current_user.is_patient() else 'Admin')
    })

@api.route('/video/consultation/<int:appointment_id>/start', methods=['POST'])
@login_required
def start_video_consultation(appointment_id):
    """Initialize room ID for consultation"""
    app = Appointment.query.get_or_404(appointment_id)
    room_id = f"telemed_room_{app.id}_{int(datetime.now(timezone.utc).timestamp())}"
    return jsonify({
        'success': True,
        'room_id': room_id,
        'appointment_id': app.id
    })

@api.route('/video/consultation/<int:appointment_id>/end', methods=['POST'])
@login_required
def end_video_consultation(appointment_id):
    """End video consultation"""
    app = Appointment.query.get_or_404(appointment_id)
    if not current_user.is_doctor() or app.doctor_id != current_user.doctor.id:
        return jsonify({'success': False, 'message': 'Only doctor can end consultation'}), 403

    if app.status == 'confirmed':
        app.status = 'completed'
        app.payment_status = 'paid'
        db.session.commit()

    return jsonify({'success': True, 'message': 'Consultation ended successfully'})
