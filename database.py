import sqlite3
import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config

def get_connection():
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # 1. Analysis History Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS analysis_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            predicted_class TEXT NOT NULL,
            confidence REAL NOT NULL,
            status_type TEXT NOT NULL,
            guidance_summary TEXT,
            timestamp DATETIME NOT NULL
        )
    ''')
    
    # Check if user columns exist in analysis_history, add if missing
    cursor.execute("PRAGMA table_info(analysis_history)")
    columns = [col[1] for col in cursor.fetchall()]
    if 'user_id' not in columns:
        cursor.execute("ALTER TABLE analysis_history ADD COLUMN user_id INTEGER DEFAULT NULL")
    if 'user_email' not in columns:
        cursor.execute("ALTER TABLE analysis_history ADD COLUMN user_email TEXT DEFAULT NULL")

    # 2. Users Table for Authentication & Session Tracking
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at DATETIME NOT NULL,
            last_login DATETIME
        )
    ''')

    conn.commit()
    conn.close()

# --------------------------------------------------------------------------
# User Authentication & Management
# --------------------------------------------------------------------------
def create_user(full_name, email, password):
    """Registers a new user with encrypted password hash."""
    conn = get_connection()
    cursor = conn.cursor()
    
    clean_email = email.strip().lower()
    clean_name = full_name.strip()
    
    # Check if email is already taken
    cursor.execute('SELECT id FROM users WHERE LOWER(email) = ?', (clean_email,))
    if cursor.fetchone():
        conn.close()
        return False, "An account with this email address already exists. Please login instead."
    
    hashed = generate_password_hash(password)
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    cursor.execute('''
        INSERT INTO users (full_name, email, password_hash, created_at, last_login)
        VALUES (?, ?, ?, ?, ?)
    ''', (clean_name, clean_email, hashed, now, now))
    
    user_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return True, user_id

def authenticate_user(email, password):
    """Verifies user credentials and updates last login timestamp."""
    conn = get_connection()
    cursor = conn.cursor()
    
    clean_email = email.strip().lower()
    cursor.execute('SELECT * FROM users WHERE LOWER(email) = ?', (clean_email,))
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        return None, "No account found with this email address. Please register first."
        
    user = dict(row)
    if not check_password_hash(user['password_hash'], password):
        conn.close()
        return None, "Incorrect password. Please verify and try again."
        
    # Update last login timestamp
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    cursor.execute('UPDATE users SET last_login = ? WHERE id = ?', (now, user['id']))
    conn.commit()
    conn.close()
    return user, "Login successful."

def get_all_users():
    """Fetches all registered users for admin review."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, full_name, email, created_at, last_login 
        FROM users 
        ORDER BY id DESC
    ''')
    rows = cursor.fetchall()
    users = [dict(r) for r in rows]
    conn.close()
    return users

def get_user_by_id(user_id):
    """Retrieves single user profile by primary key ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, full_name, email, created_at, last_login FROM users WHERE id = ?', (user_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

# --------------------------------------------------------------------------
# Leaf Diagnosis & Analytics Persistence
# --------------------------------------------------------------------------
def save_prediction(filename, predicted_class, confidence, status_type, guidance_summary='', user_id=None, user_email=None):
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    cursor.execute('''
        INSERT INTO analysis_history (filename, predicted_class, confidence, status_type, guidance_summary, timestamp, user_id, user_email)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (filename, predicted_class, confidence, status_type, guidance_summary, now, user_id, user_email))
    record_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return record_id

def get_history(limit=50, user_id=None):
    conn = get_connection()
    cursor = conn.cursor()
    if user_id:
        cursor.execute('''
            SELECT id, filename, predicted_class, confidence, status_type, guidance_summary, timestamp, user_id, user_email
            FROM analysis_history
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
        ''', (user_id, limit))
    else:
        cursor.execute('''
            SELECT id, filename, predicted_class, confidence, status_type, guidance_summary, timestamp, user_id, user_email
            FROM analysis_history
            ORDER BY id DESC
            LIMIT ?
        ''', (limit,))
    rows = cursor.fetchall()
    history = [dict(row) for row in rows]
    conn.close()
    return history

def get_stats(user_id=None):
    conn = get_connection()
    cursor = conn.cursor()
    where_clause = " WHERE user_id = ?" if user_id else ""
    params = (user_id,) if user_id else ()
    
    cursor.execute(f'''
        SELECT 
            COUNT(*) as total,
            SUM(CASE WHEN predicted_class = 'Healthy' THEN 1 ELSE 0 END) as healthy,
            SUM(CASE WHEN predicted_class = 'Bacterial Spot' THEN 1 ELSE 0 END) as bacterial_spot,
            SUM(CASE WHEN predicted_class = 'Early Blight' THEN 1 ELSE 0 END) as early_blight,
            SUM(CASE WHEN predicted_class = 'Late Blight' THEN 1 ELSE 0 END) as late_blight,
            SUM(CASE WHEN predicted_class = 'Septoria Leaf Spot' THEN 1 ELSE 0 END) as septoria_leaf_spot,
            SUM(CASE WHEN predicted_class = 'Yellow Leaf Curl Virus' THEN 1 ELSE 0 END) as yellow_leaf_curl_virus
        FROM analysis_history{where_clause}
    ''', params)
    row = cursor.fetchone()
    conn.close()
    
    total = row['total'] if row and row['total'] is not None else 0
    healthy = row['healthy'] if row and row['healthy'] is not None else 0
    bacterial = row['bacterial_spot'] if row and row['bacterial_spot'] is not None else 0
    early = row['early_blight'] if row and row['early_blight'] is not None else 0
    late = row['late_blight'] if row and row['late_blight'] is not None else 0
    septoria = row['septoria_leaf_spot'] if row and row['septoria_leaf_spot'] is not None else 0
    ylcv = row['yellow_leaf_curl_virus'] if row and row['yellow_leaf_curl_virus'] is not None else 0
    
    return {
        'total': total,
        'healthy': healthy,
        'bacterial_spot': bacterial,
        'early_blight': early,
        'late_blight': late,
        'septoria_leaf_spot': septoria,
        'yellow_leaf_curl_virus': ylcv
    }

def clear_all_history():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM analysis_history')
    conn.commit()
    conn.close()
