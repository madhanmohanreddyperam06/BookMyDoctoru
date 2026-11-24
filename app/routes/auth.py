from flask import Blueprint, jsonify
from flask_login import logout_user, login_required

auth = Blueprint('auth', __name__)

@auth.route('/logout')
@login_required
def logout():
    """Logout current user - API endpoint"""
    logout_user()
    return jsonify({'success': True, 'message': 'Logged out successfully'})
