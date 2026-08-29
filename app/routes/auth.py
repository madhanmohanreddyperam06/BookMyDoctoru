from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User, Admin, Doctor, Patient, Speciality
from werkzeug.security import check_password_hash

auth = Blueprint('auth', __name__)

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        remember = bool(request.form.get('remember'))
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password) and user.is_active:
            login_user(user, remember=remember)
            flash('Login successful!', 'success')
            
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            
            # Redirect based on user role
            if user.is_admin():
                return redirect(url_for('admin.dashboard'))
            elif user.is_doctor():
                return redirect(url_for('doctor.dashboard'))
            elif user.is_patient():
                return redirect(url_for('patient.dashboard'))
        else:
            flash('Invalid email or password', 'danger')
    
    return render_template('auth/login.html')

@auth.route('/register/patient', methods=['GET', 'POST'])
def register_patient():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        country_code = request.form.get('country_code', '+91')
        phone = request.form.get('phone')
        date_of_birth = request.form.get('date_of_birth')
        gender = request.form.get('gender')
        blood_group = request.form.get('blood_group')
        
        # Validation
        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return render_template('auth/register_patient.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already exists', 'danger')
            return render_template('auth/register_patient.html')
        
        try:
            # Create user
            user = User(email=email, password=password, role='patient')
            db.session.add(user)
            db.session.flush()  # Get user ID without committing
            
            # Create patient profile
            from datetime import datetime
            patient = Patient(
                user_id=user.id,
                first_name=first_name,
                last_name=last_name,
                phone=f"{country_code}{phone}",
                date_of_birth=datetime.strptime(date_of_birth, '%Y-%m-%d').date(),
                gender=gender,
                blood_group=blood_group
            )
            db.session.add(patient)
            db.session.commit()
            
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('auth.login'))
            
        except Exception as e:
            db.session.rollback()
            flash('Registration failed. Please try again.', 'danger')
            return render_template('auth/register_patient.html')
    
    return render_template('auth/register_patient.html')

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))

@auth.route('/landing')
def landing():
    """Landing page for non-authenticated users"""
    return render_template('auth/landing.html')

@auth.route('/profile')
@login_required
def profile():
    """User profile page"""
    user_profile = current_user.get_profile()

    return render_template('auth/profile.html',
                         user=current_user,
                         profile=user_profile)
