import os
import sqlite3
import pickle
import numpy as np
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'super_secret_neon_key_for_house_price_app'

DATABASE = 'database.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with app.app_context():
        db = get_db()
        db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        ''')
        db.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                area REAL,
                bedrooms INTEGER,
                bathrooms INTEGER,
                price REAL
            )
        ''')
        db.commit()

# Load model
model = None
if os.path.exists('model.pkl'):
    with open('model.pkl', 'rb') as f:
        model = pickle.load(f)

@app.route('/')
def home():
    if 'username' not in session:
        flash("Please log in to make predictions.", "error")
        return redirect(url_for('login'))
    return render_template('index.html', username=session['username'])

@app.route('/predict', methods=['POST'])
def predict():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    if model is None:
        flash("Model is not loaded. Please train the model first.", "error")
        return redirect(url_for('home'))

    try:
        area = float(request.form.get('area'))
        bedrooms = int(request.form.get('bedrooms'))
        bathrooms = int(request.form.get('bathrooms'))

        # Feature order must match training data: ['area', 'bedrooms', 'bathrooms']
        features = np.array([[area, bedrooms, bathrooms]])
        prediction = model.predict(features)[0]

        # Save to history
        db = get_db()
        cursor = db.execute(
            'INSERT INTO history (username, area, bedrooms, bathrooms, price) VALUES (?, ?, ?, ?, ?)',
            (session['username'], area, bedrooms, bathrooms, prediction)
        )
        db.commit()
        last_id = cursor.lastrowid

        # Generate some dummy data for the result
        confidence = round(np.random.uniform(85, 98), 1)
        trend = "+2.4%" if np.random.random() > 0.5 else "-1.2%"
        
        return render_template('index.html', 
                               username=session['username'],
                               predicted_price=round(prediction, 2),
                               confidence=confidence,
                               trend=trend,
                               area=area,
                               bedrooms=bedrooms,
                               bathrooms=bathrooms,
                               prediction_id=last_id)
    except Exception as e:
        flash(f"Error making prediction: {str(e)}", "error")
        return redirect(url_for('home'))

@app.route('/history')
def history():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    db = get_db()
    cursor = db.execute('SELECT * FROM history WHERE username = ? ORDER BY id DESC', (session['username'],))
    records = cursor.fetchall()
    
    return render_template('history.html', username=session['username'], records=records)

@app.route('/about')
def about():
    return render_template('about.html', username=session.get('username'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        db = get_db()
        try:
            hashed_pw = generate_password_hash(password)
            db.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hashed_pw))
            db.commit()
            flash('Account created successfully! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username already exists.', 'error')
    
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        
        if user and check_password_hash(user['password'], password):
            session['username'] = username
            return redirect(url_for('home'))
        else:
            flash('Invalid username or password.', 'error')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))

@app.route('/share/<int:id>')
def share(id):
    db = get_db()
    record = db.execute('SELECT * FROM history WHERE id = ?', (id,)).fetchone()
    if not record:
        flash("Shared prediction not found.", "error")
        return redirect(url_for('home'))
        
    return render_template('share.html', record=record)

# Initialize DB schema before running (this executes when imported by gunicorn)
with app.app_context():
    init_db()

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)
