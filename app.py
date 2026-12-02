import os
import uuid
import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory, session, redirect, url_for, flash
from werkzeug.utils import secure_filename
from config import Config
from database import (
    init_db, save_prediction, get_history, get_stats, clear_all_history,
    create_user, authenticate_user, get_all_users, get_user_by_id
)
from predictor import predict_leaf
from disease_info import get_guidance

app = Flask(__name__)
app.config.from_object(Config)

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['SAMPLE_FOLDER'], exist_ok=True)

# Initialize SQLite database
init_db()

@app.context_processor
def inject_current_user():
    """Makes current_user available in all Jinja templates."""
    if 'user_id' in session:
        return {
            'current_user': {
                'id': session['user_id'],
                'name': session.get('user_name', 'Farmer'),
                'email': session.get('user_email', '')
            }
        }
    return {'current_user': None}

# --------------------------------------------------------------------------
# Authentication Guard (Login Wall)
# --------------------------------------------------------------------------
@app.before_request
def require_login():
    """Forces all visitors to login first before accessing any part of AgroVision AI."""
    public_endpoints = {'login', 'register', 'static', 'serve_upload', 'serve_sample'}
    
    # Allow static assets and public auth endpoints
    if request.endpoint in public_endpoints or request.path.startswith('/static/'):
        return None
        
    # If user is not authenticated, strictly redirect to the Login page
    if 'user_id' not in session:
        return redirect(url_for('login'))

ADMIN_SECRET_KEY = os.environ.get('AGRO_ADMIN_KEY', 'agroadmin2026')

@app.route('/')
def index():
    stats = get_stats()
    return render_template('index.html', stats=stats)

# --------------------------------------------------------------------------
# Authentication & User Management Routes
# --------------------------------------------------------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        
        if not email or not password:
            flash("Please enter both your email and password.", "error")
            return render_template('login.html', email=email)
            
        user, msg = authenticate_user(email, password)
        if not user:
            flash(msg, "error")
            return render_template('login.html', email=email)
            
        # Set session
        session['user_id'] = user['id']
        session['user_name'] = user['full_name']
        session['user_email'] = user['email']
        session.permanent = True
        
        flash(f"Welcome back, {user['full_name']}! 👋", "success")
        next_url = request.args.get('next')
        return redirect(next_url or url_for('index'))
        
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        if not full_name:
            flash("Please enter your full name.", "error")
            return render_template('register.html', full_name=full_name, email=email)
            
        if not email or '@' not in email or '.' not in email:
            flash("Please provide a valid email address.", "error")
            return render_template('register.html', full_name=full_name, email=email)
            
        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "error")
            return render_template('register.html', full_name=full_name, email=email)
            
        if password != confirm_password:
            flash("Passwords do not match. Please verify and retype.", "error")
            return render_template('register.html', full_name=full_name, email=email)
            
        success, res = create_user(full_name, email, password)
        if not success:
            flash(res, "error")
            return render_template('register.html', full_name=full_name, email=email)
            
        # Automatically log in the user upon registration
        session['user_id'] = res
        session['user_name'] = full_name
        session['user_email'] = email.lower()
        session.permanent = True
        
        flash(f"Account registered successfully! Welcome to AgroVision AI, {full_name} 🌱", "success")
        return redirect(url_for('index'))
        
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been signed out safely. Come back soon!", "info")
    return redirect(url_for('login'))

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@app.route('/admin/users')
def users_list():
    """Protected admin dashboard - requires developer secret key."""
    key = request.args.get('key')
    if key != ADMIN_SECRET_KEY:
        flash("Restricted Area: User records are private and accessible only by the developer.", "error")
        return redirect(url_for('index'))
        
    all_users = get_all_users()
    stats = get_stats()
    return render_template('users.html', users=all_users, total_users=len(all_users), stats=stats)

@app.route('/api/users')
def api_users():
    """Protected API - requires developer secret key."""
    key = request.args.get('key')
    if key != ADMIN_SECRET_KEY:
        return jsonify({'success': False, 'error': 'Unauthorized: Developer secret key required.'}), 403
        
    users = get_all_users()
    return jsonify({
        'success': True,
        'count': len(users),
        'users': users
    })

# --------------------------------------------------------------------------
# Leaf Diagnosis & Analytics Routes
# --------------------------------------------------------------------------
@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Check if user selected one of the verified sample images
        sample_name = request.form.get('sample_name')
        saved_filename = None
        target_path = None

        if sample_name:
            # Verified safe sample image
            safe_sample = os.path.basename(sample_name)
            sample_source_path = os.path.join(app.config['SAMPLE_FOLDER'], safe_sample)
            if not os.path.exists(sample_source_path):
                return jsonify({'success': False, 'error': f'Sample image {safe_sample} not found.'}), 404
            
            # Copy sample into uploads with unique timestamp for history tracking
            ext = safe_sample.rsplit('.', 1)[1].lower()
            unique_name = f"sample_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}.{ext}"
            target_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
            
            with open(sample_source_path, 'rb') as src, open(target_path, 'wb') as dst:
                dst.write(src.read())
            saved_filename = unique_name
        else:
            # User uploaded a file
            if 'image' not in request.files:
                return jsonify({'success': False, 'error': 'No image file provided in request.'}), 400
            
            file = request.files['image']
            if file.filename == '':
                return jsonify({'success': False, 'error': 'No image selected.'}), 400
            
            if not allowed_file(file.filename):
                return jsonify({
                    'success': False,
                    'error': f'Invalid file format. Allowed formats: {", ".join(Config.ALLOWED_EXTENSIONS)}'
                }), 400

            # Secure unique filename
            clean_name = secure_filename(file.filename)
            ext = clean_name.rsplit('.', 1)[1].lower()
            saved_filename = f"leaf_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}.{ext}"
            target_path = os.path.join(app.config['UPLOAD_FOLDER'], saved_filename)
            file.save(target_path)

        # Run Real AI Model Prediction & Leaf Validation Gatekeeper
        prediction_result = predict_leaf(target_path)
        
        # Check if the judgment rejected the image as a wrong / non-leaf photo
        if not prediction_result.get('is_valid_leaf', False):
            return jsonify({
                'success': False,
                'is_valid_leaf': False,
                'error': prediction_result.get('error', 'Please upload a valid tomato leaf photo.'),
                'details': prediction_result.get('details', 'The uploaded image does not appear to contain plant leaf characteristics.')
            }), 400

        condition = prediction_result['condition']
        confidence = prediction_result['confidence']
        probabilities = prediction_result['probabilities']

        # Fetch General Agronomic Care Guidance
        guidance = get_guidance(condition)
        status_type = guidance.get('status_type', 'unknown')
        guidance_summary = guidance.get('prevention_summary', '')

        # Grab logged-in user details if available
        user_id = session.get('user_id')
        user_email = session.get('user_email')

        # Save to SQLite Database
        record_id = save_prediction(
            filename=saved_filename,
            predicted_class=condition,
            confidence=confidence,
            status_type=status_type,
            guidance_summary=guidance_summary,
            user_id=user_id,
            user_email=user_email
        )

        return jsonify({
            'success': True,
            'is_valid_leaf': True,
            'record_id': record_id,
            'image_url': f'/uploads/{saved_filename}',
            'filename': saved_filename,
            'condition': condition,
            'confidence': confidence,
            'probabilities': probabilities,
            'guidance': guidance,
            'timestamp': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'user': {
                'id': user_id,
                'email': user_email
            } if user_id else None
        })

    except Exception as e:
        app.logger.error(f"Error during leaf analysis: {e}")
        return jsonify({
            'success': False,
            'error': f"Prediction failed: {str(e)}"
        }), 500

@app.route('/history')
def history():
    records = get_history(limit=100)
    stats = get_stats()
    return render_template('history.html', records=records, stats=stats)

@app.route('/api/history')
def api_history():
    records = get_history(limit=100)
    return jsonify({'success': True, 'history': records})

@app.route('/api/history/clear', methods=['POST'])
def api_clear_history():
    clear_all_history()
    return jsonify({'success': True, 'message': 'Analysis history cleared successfully.'})

@app.route('/uploads/<path:filename>')
def serve_upload(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/sample_images/<path:filename>')
def serve_sample(filename):
    return send_from_directory(app.config['SAMPLE_FOLDER'], filename)

if __name__ == '__main__':
    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', 5000))
    print("=" * 60)
    print(" AgroVision AI — Tomato Leaf Disease Specialist")
    print(f" Server starting on: http://{host}:{port}")
    print("=" * 60)
    app.run(host=host, port=port, debug=False)
