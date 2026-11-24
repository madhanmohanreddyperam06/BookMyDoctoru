from datetime import datetime, date, timedelta, time
from app import db
from app.models import User, Admin, Doctor, Patient, Speciality, Shift, Slot, Appointment, Medicine, Prescription, PrescriptionItem

def seed_database_if_empty():
    """Ensure database tables exist and are seeded with demo data if empty"""
    try:
        db.create_all()
    except Exception as e:
        print(f"[SEED] Error creating tables: {e}")
        return

    print("[SEED] Verifying and seeding database...")

    # 1. Specialities
    if Speciality.query.count() == 0:
        print("[SEED] Seeding specialities...")
        specialities_data = [
            {'name': 'General Medicine', 'description': 'Comprehensive adult primary healthcare, diagnosis, and preventative health treatment.'},
            {'name': 'Cardiology', 'description': 'Specialized heart care, ECG, hypertension management, and cardiovascular disease prevention.'},
            {'name': 'Pediatrics', 'description': 'Expert pediatric healthcare, newborn wellness, developmental checks, and childhood vaccinations.'},
            {'name': 'Orthopedics', 'description': 'Bone, joint, sports injury, arthritis treatment, and musculoskeletal surgical care.'},
            {'name': 'Dermatology', 'description': 'Skin, hair, allergy, aesthetic dermatology, and acute dermatological conditions.'}
        ]
        for item in specialities_data:
            db.session.add(Speciality(**item))
        db.session.commit()

    specialities_map = {s.name: s for s in Speciality.query.all()}

    # 2. Medicines
    if Medicine.query.count() == 0:
        print("[SEED] Seeding medicines...")
        medicines_data = [
            {'name': 'Paracetamol', 'generic_name': 'Acetaminophen', 'strength': '500mg', 'description': 'Pain reliever and fever reducer'},
            {'name': 'Ibuprofen', 'generic_name': 'Ibuprofen', 'strength': '400mg', 'description': 'Anti-inflammatory and pain reliever'},
            {'name': 'Amoxicillin', 'generic_name': 'Amoxicillin', 'strength': '500mg', 'description': 'Antibiotic for bacterial infections'},
            {'name': 'Omeprazole', 'generic_name': 'Omeprazole', 'strength': '20mg', 'description': 'Proton pump inhibitor for acid reflux'},
            {'name': 'Salbutamol', 'generic_name': 'Albuterol', 'strength': '100mcg', 'description': 'Bronchodilator for asthma'}
        ]
        for item in medicines_data:
            db.session.add(Medicine(**item))
        db.session.commit()

    # 3. Admin User
    admin_user = User.query.filter_by(email='admin@hospital.com').first()
    if not admin_user:
        print("[SEED] Seeding admin user...")
        admin_user = User(email='admin@hospital.com', password='admin123', role='admin')
        db.session.add(admin_user)
        db.session.flush()
        admin_profile = Admin(
            user_id=admin_user.id,
            first_name='System',
            last_name='Administrator',
            phone='+91 9110395993'
        )
        db.session.add(admin_profile)
        db.session.commit()

    # 4. Doctors
    if Doctor.query.count() == 0:
        print("[SEED] Seeding doctors...")
        doctors_info = [
            {
                'email': 'dr.smith@hospital.com',
                'password': 'doctor123',
                'first_name': 'John',
                'last_name': 'Smith',
                'speciality': 'General Medicine',
                'consultation_mode': 'online',
                'consultation_fee': 500.0,
                'experience_years': 10,
                'qualifications': 'MBBS, MD (General Medicine)',
                'phone': '+91 9876543210'
            },
            {
                'email': 'dr.johnson@hospital.com',
                'password': 'doctor123',
                'first_name': 'Sarah',
                'last_name': 'Johnson',
                'speciality': 'Cardiology',
                'consultation_mode': 'offline',
                'consultation_fee': 800.0,
                'experience_years': 12,
                'qualifications': 'MBBS, MD, DM (Cardiology)',
                'phone': '+91 9876543211'
            },
            {
                'email': 'dr.wilson@hospital.com',
                'password': 'doctor123',
                'first_name': 'Michael',
                'last_name': 'Wilson',
                'speciality': 'Pediatrics',
                'consultation_mode': 'online',
                'consultation_fee': 600.0,
                'experience_years': 8,
                'qualifications': 'MBBS, MD (Pediatrics)',
                'phone': '+91 9876543212'
            },
            {
                'email': 'dr.brown@hospital.com',
                'password': 'doctor123',
                'first_name': 'Emily',
                'last_name': 'Brown',
                'speciality': 'Orthopedics',
                'consultation_mode': 'offline',
                'consultation_fee': 700.0,
                'experience_years': 15,
                'qualifications': 'MBBS, MS (Orthopedics)',
                'phone': '+91 9876543213'
            },
            {
                'email': 'dr.davis@hospital.com',
                'password': 'doctor123',
                'first_name': 'Robert',
                'last_name': 'Davis',
                'speciality': 'Dermatology',
                'consultation_mode': 'online',
                'consultation_fee': 650.0,
                'experience_years': 7,
                'qualifications': 'MBBS, MD (Dermatology)',
                'phone': '+91 9876543214'
            }
        ]

        for d in doctors_info:
            user = User(email=d['email'], password=d['password'], role='doctor')
            db.session.add(user)
            db.session.flush()
            spec = specialities_map.get(d['speciality'])
            doctor = Doctor(
                user_id=user.id,
                first_name=d['first_name'],
                last_name=d['last_name'],
                speciality_id=spec.id if spec else None,
                consultation_mode=d['consultation_mode'],
                consultation_fee=d['consultation_fee'],
                experience_years=d['experience_years'],
                qualifications=d['qualifications'],
                phone=d['phone'],
                is_active=True
            )
            db.session.add(doctor)
        db.session.commit()

    doctor_objs = Doctor.query.all()

    # 5. Patients
    if Patient.query.count() == 0:
        print("[SEED] Seeding patients...")
        patients_info = [
            {
                'email': 'patient1@email.com',
                'password': 'patient123',
                'first_name': 'Alice',
                'last_name': 'Johnson',
                'phone': '+91 9876543201',
                'gender': 'female',
                'date_of_birth': date(1985, 5, 15),
                'blood_group': 'A+'
            },
            {
                'email': 'patient2@email.com',
                'password': 'patient123',
                'first_name': 'Bob',
                'last_name': 'Smith',
                'phone': '+91 9876543202',
                'gender': 'male',
                'date_of_birth': date(1990, 8, 22),
                'blood_group': 'B+'
            },
            {
                'email': 'patient3@email.com',
                'password': 'patient123',
                'first_name': 'Carol',
                'last_name': 'Williams',
                'phone': '+91 9876543203',
                'gender': 'female',
                'date_of_birth': date(1995, 12, 10),
                'blood_group': 'O+'
            }
        ]

        for pat in patients_info:
            user = User(email=pat['email'], password=pat['password'], role='patient')
            db.session.add(user)
            db.session.flush()
            patient = Patient(
                user_id=user.id,
                first_name=pat['first_name'],
                last_name=pat['last_name'],
                phone=pat['phone'],
                gender=pat['gender'],
                date_of_birth=pat['date_of_birth'],
                blood_group=pat['blood_group']
            )
            db.session.add(patient)
        db.session.commit()

    patient_objs = Patient.query.all()

    # 6. Shifts & Slots for each doctor for next 7 days
    if Shift.query.count() == 0 and doctor_objs:
        print("[SEED] Seeding shifts and slot tokens for all doctors...")
        today = date.today()
        for doc in doctor_objs:
            for day_offset in range(7):
                shift_date = today + timedelta(days=day_offset)
                # Morning shift: 09:00 - 12:00
                morning_shift = Shift(
                    doctor_id=doc.id,
                    date=shift_date,
                    start_time=time(9, 0),
                    end_time=time(12, 0),
                    shift_type='morning',
                    consultation_mode=doc.consultation_mode,
                    max_patients=12,
                    is_active=True
                )
                db.session.add(morning_shift)
                db.session.flush()

                # Generate slots (15 mins each)
                slots = Slot.generate_slots_for_shift(morning_shift, slot_duration_minutes=15)
                db.session.add_all(slots)

                # Evening shift: 15:00 - 18:00
                evening_shift = Shift(
                    doctor_id=doc.id,
                    date=shift_date,
                    start_time=time(15, 0),
                    end_time=time(18, 0),
                    shift_type='evening',
                    consultation_mode=doc.consultation_mode,
                    max_patients=12,
                    is_active=True
                )
                db.session.add(evening_shift)
                db.session.flush()

                slots_eve = Slot.generate_slots_for_shift(evening_shift, slot_duration_minutes=15)
                db.session.add_all(slots_eve)

        db.session.commit()

    # 7. Create sample appointments for demo
    if Appointment.query.count() == 0 and doctor_objs and patient_objs:
        print("[SEED] Seeding sample appointments and prescriptions...")
        today = date.today()
        dr_smith = doctor_objs[0]
        patient1 = patient_objs[0]
        patient2 = patient_objs[1] if len(patient_objs) > 1 else patient_objs[0]

        # Appointment 1: Today confirmed appointment
        today_shift = Shift.query.filter_by(doctor_id=dr_smith.id, date=today).first()
        if today_shift:
            slot1 = Slot.query.filter_by(shift_id=today_shift.id, is_booked=False).first()
            if slot1:
                slot1.book_slot()
                app1 = Appointment(
                    slot_id=slot1.id,
                    doctor_id=dr_smith.id,
                    patient_id=patient1.id,
                    date=today,
                    start_time=slot1.start_time,
                    end_time=slot1.end_time,
                    consultation_mode='online',
                    consultation_fee=dr_smith.consultation_fee,
                    status='confirmed',
                    payment_status='paid'
                )
                db.session.add(app1)

        # Appointment 2: Past completed appointment with prescription
        yesterday = today - timedelta(days=2)
        past_shift = Shift(
            doctor_id=dr_smith.id,
            date=yesterday,
            start_time=time(10, 0),
            end_time=time(11, 0),
            shift_type='morning',
            consultation_mode='online',
            max_patients=4,
            is_active=True
        )
        db.session.add(past_shift)
        db.session.flush()
        past_slot = Slot(
            shift_id=past_shift.id,
            start_time=time(10, 0),
            end_time=time(10, 15),
            token_number=1,
            is_booked=True
        )
        db.session.add(past_slot)
        db.session.flush()

        past_app = Appointment(
            slot_id=past_slot.id,
            doctor_id=dr_smith.id,
            patient_id=patient1.id,
            date=yesterday,
            start_time=past_slot.start_time,
            end_time=past_slot.end_time,
            consultation_mode='online',
            consultation_fee=dr_smith.consultation_fee,
            status='completed',
            payment_status='paid'
        )
        db.session.add(past_app)
        db.session.flush()

        # Prescription for past appointment
        presc = Prescription(
            appointment_id=past_app.id,
            patient_id=patient1.id,
            doctor_id=dr_smith.id,
            diagnosis='Upper Respiratory Tract Infection with Mild Fever',
            symptoms='Persistent sore throat, fever 100.4 F, dry cough for 3 days',
            notes='Drink warm fluids, steam inhalation twice daily, adequate bed rest. Follow up if fever exceeds 101 F.',
            follow_up_instructions='Rest and monitor temperature. Seek immediate care if difficulty breathing occurs.',
            follow_up_date=today + timedelta(days=5)
        )
        db.session.add(presc)
        db.session.commit()

        # Prescription items
        med_para = Medicine.query.filter_by(name='Paracetamol').first()
        med_amox = Medicine.query.filter_by(name='Amoxicillin').first()

        if med_para:
            pi1 = PrescriptionItem(
                prescription_id=presc.id,
                medicine_id=med_para.id,
                dosage='500mg',
                frequency='TDS (Three times daily)',
                duration='5 days',
                instructions='Take after meals'
            )
            db.session.add(pi1)

        if med_amox:
            pi2 = PrescriptionItem(
                prescription_id=presc.id,
                medicine_id=med_amox.id,
                dosage='500mg',
                frequency='BD (Twice daily)',
                duration='5 days',
                instructions='Complete full 5-day antibiotic course'
            )
            db.session.add(pi2)

        db.session.commit()

    print("[SEED] Database seeding complete and ready!")
