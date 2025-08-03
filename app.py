from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os
from datetime import datetime
from config import config

app = Flask(__name__)

# Load configuration
config_name = os.environ.get('FLASK_CONFIG') or 'default'
app.config.from_object(config[config_name])

# Database initialization
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            full_name TEXT,
            phone TEXT,
            bio TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS saved_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            category TEXT NOT NULL,
            title TEXT NOT NULL,
            username_email TEXT,
            password TEXT,
            website_url TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    conn.commit()
    conn.close()

# Helper function to get database connection
def get_db_connection():
    conn = sqlite3.connect('users.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        # Validation
        if not email or not password or not confirm_password:
            flash('جميع الحقول مطلوبة', 'error')
            return redirect(url_for('register'))
        
        if password != confirm_password:
            flash('كلمات المرور غير متطابقة', 'error')
            return redirect(url_for('register'))
        
        # Hash password
        hashed_password = generate_password_hash(password)
        
        # Check if user already exists
        conn = get_db_connection()
        existing_user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        
        if existing_user:
            flash('البريد الإلكتروني مستخدم بالفعل', 'error')
            conn.close()
            return redirect(url_for('register'))
        
        # Insert new user
        try:
            conn.execute('INSERT INTO users (email, password) VALUES (?, ?)',
                        (email, hashed_password))
            conn.commit()
            conn.close()
            flash('تم إنشاء الحساب بنجاح', 'success')
            return redirect(url_for('login'))
        except:
            flash('حدث خطأ أثناء إنشاء الحساب', 'error')
            conn.close()
            return redirect(url_for('register'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        if not email or not password:
            flash('جميع الحقول مطلوبة', 'error')
            return redirect(url_for('login'))
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['user_email'] = user['email']
            flash('تم تسجيل الدخول بنجاح', 'success')
            return redirect(url_for('home'))
        else:
            flash('البريد الإلكتروني أو كلمة المرور غير صحيحة', 'error')
    
    return render_template('login.html')

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session:
        flash('يجب تسجيل الدخول أولاً', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    
    if request.method == 'POST':
        full_name = request.form['full_name']
        phone = request.form['phone']
        bio = request.form['bio']
        
        conn.execute('UPDATE users SET full_name = ?, phone = ?, bio = ? WHERE id = ?',
                    (full_name, phone, bio, session['user_id']))
        conn.commit()
        flash('تم تحديث الملف الشخصي بنجاح', 'success')
        user = conn.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    
    conn.close()
    return render_template('profile.html', user=user)

@app.route('/saved-data')
def saved_data():
    if 'user_id' not in session:
        flash('يجب تسجيل الدخول أولاً', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    saved_items = conn.execute(
        'SELECT * FROM saved_data WHERE user_id = ? ORDER BY updated_at DESC',
        (session['user_id'],)
    ).fetchall()
    conn.close()
    
    return render_template('saved_data.html', saved_items=saved_items)

@app.route('/add-data', methods=['GET', 'POST'])
def add_data():
    if 'user_id' not in session:
        flash('يجب تسجيل الدخول أولاً', 'error')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        category = request.form['category']
        title = request.form['title']
        username_email = request.form['username_email']
        password = request.form['password']
        website_url = request.form['website_url']
        notes = request.form['notes']
        
        if not category or not title:
            flash('الفئة والعنوان مطلوبان', 'error')
            return redirect(url_for('add_data'))
        
        # Encrypt password before saving (optional)
        encrypted_password = generate_password_hash(password) if password else None
        
        conn = get_db_connection()
        conn.execute('''
            INSERT INTO saved_data (user_id, category, title, username_email, password, website_url, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (session['user_id'], category, title, username_email, encrypted_password, website_url, notes))
        conn.commit()
        conn.close()
        
        flash('تم حفظ البيانات بنجاح', 'success')
        return redirect(url_for('saved_data'))
    
    return render_template('add_data.html')

@app.route('/edit-data/<int:data_id>', methods=['GET', 'POST'])
def edit_data(data_id):
    if 'user_id' not in session:
        flash('يجب تسجيل الدخول أولاً', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    data_item = conn.execute(
        'SELECT * FROM saved_data WHERE id = ? AND user_id = ?',
        (data_id, session['user_id'])
    ).fetchone()
    
    if not data_item:
        flash('البيانات غير موجودة', 'error')
        conn.close()
        return redirect(url_for('saved_data'))
    
    if request.method == 'POST':
        category = request.form['category']
        title = request.form['title']
        username_email = request.form['username_email']
        password = request.form['password']
        website_url = request.form['website_url']
        notes = request.form['notes']
        
        # Update password only if new one is provided
        if password:
            encrypted_password = generate_password_hash(password)
            conn.execute('''
                UPDATE saved_data 
                SET category=?, title=?, username_email=?, password=?, website_url=?, notes=?, updated_at=CURRENT_TIMESTAMP
                WHERE id=? AND user_id=?
            ''', (category, title, username_email, encrypted_password, website_url, notes, data_id, session['user_id']))
        else:
            conn.execute('''
                UPDATE saved_data 
                SET category=?, title=?, username_email=?, website_url=?, notes=?, updated_at=CURRENT_TIMESTAMP
                WHERE id=? AND user_id=?
            ''', (category, title, username_email, website_url, notes, data_id, session['user_id']))
        
        conn.commit()
        conn.close()
        flash('تم تحديث البيانات بنجاح', 'success')
        return redirect(url_for('saved_data'))
    
    conn.close()
    return render_template('edit_data.html', data_item=data_item)

@app.route('/delete-data/<int:data_id>', methods=['POST'])
def delete_data(data_id):
    if 'user_id' not in session:
        flash('يجب تسجيل الدخول أولاً', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    conn.execute('DELETE FROM saved_data WHERE id = ? AND user_id = ?', (data_id, session['user_id']))
    conn.commit()
    conn.close()
    
@app.route('/logout')
def logout():
    session.clear()
    flash('تم تسجيل الخروج بنجاح', 'info')
    return redirect(url_for('home'))

if __name__ == '__main__':
    init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))