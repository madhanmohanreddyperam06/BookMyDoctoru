import os
from app import create_app, socketio
from app.models import User

app = create_app(os.getenv('FLASK_CONFIG') or 'default')

if __name__ == '__main__':
    # Use environment variable to control debug mode
    debug_mode = os.getenv('FLASK_DEBUG', 'False').lower() in ['true', '1', 'yes']
    socketio.run(app, debug=debug_mode, host='0.0.0.0', port=5000)
