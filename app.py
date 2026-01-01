import os
import bcrypt
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import mysql.connector
from db_config import get_db_connection
from encryption import encrypt_password, decrypt_password
from password_generator import generate_strong_password
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "supersecretkey")

# --- Routes ---

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash("Passwords do not match!", "error")
            return redirect(url_for('register'))

        # Hash password
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        conn = get_db_connection()
        if not conn:
            flash("Database connection failed. Please check if MySQL is running.", "error")
            return render_template('register.html')
            
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)", 
                           (username, email, password_hash))
            conn.commit()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for('login'))
        except mysql.connector.IntegrityError:
            flash("Username or Email already exists.", "error")
        except Exception as e:
            flash(f"An error occurred: {e}", "error")
        finally:
            cursor.close()
            conn.close()

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username_or_email = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        if not conn:
             flash("Database connection failed.", "error")
             return render_template('login.html')

        cursor = conn.cursor(dictionary=True)
        # Allow login by username or email
        cursor.execute("SELECT * FROM users WHERE username = %s OR email = %s", (username_or_email, username_or_email))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user and bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid credentials. Please try again.", "error")

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully.", "success")
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    if not conn:
        flash("Database connection error.", "error")
        passwords = []
    else:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM passwords WHERE user_id = %s", (session['user_id'],))
        passwords = cursor.fetchall()
        cursor.close()
        conn.close()

    return render_template('dashboard.html', passwords=passwords, user=session.get('username'))

@app.route('/add_password', methods=['POST'])
def add_password():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    website = request.form['website']
    username = request.form['username']
    password = request.form['password']

    encrypted_password = encrypt_password(password)

    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO passwords (user_id, website, username, encrypted_password) VALUES (%s, %s, %s, %s)",
                       (session['user_id'], website, username, encrypted_password))
        conn.commit()
        cursor.close()
        conn.close()
        flash("Password added successfully!", "success")
    else:
        flash("Database error.", "error")

    return redirect(url_for('dashboard'))

@app.route('/edit_password/<int:id>', methods=['POST'])
def edit_password(id):
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    website = request.form['website']
    username = request.form['username']
    password = request.form['password'] # This might be empty if user doesn't want to change it? Assuming always provided for now or handled in frontend

    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        if password:
            enc_password = encrypt_password(password)
            cursor.execute("UPDATE passwords SET website=%s, username=%s, encrypted_password=%s WHERE id=%s AND user_id=%s",
                           (website, username, enc_password, id, session['user_id']))
        else:
             cursor.execute("UPDATE passwords SET website=%s, username=%s WHERE id=%s AND user_id=%s",
                           (website, username, id, session['user_id']))
        conn.commit()
        cursor.close()
        conn.close()
        flash("Password updated!", "success")
    return redirect(url_for('dashboard'))


@app.route('/delete_password/<int:id>', methods=['POST'])
def delete_password(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM passwords WHERE id = %s AND user_id = %s", (id, session['user_id']))
        conn.commit()
        cursor.close()
        conn.close()
        flash("Password deleted.", "success")
    return redirect(url_for('dashboard'))

@app.route('/get_password/<int:id>', methods=['GET'])
def get_password(id):
    """API to get decrypted password"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    conn = get_db_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT encrypted_password FROM passwords WHERE id = %s AND user_id = %s", (id, session['user_id']))
        result = cursor.fetchone()
        cursor.close()
        conn.close()

        if result:
            decrypted = decrypt_password(result['encrypted_password'])
            if decrypted:
                return jsonify({'password': decrypted})
            else:
                return jsonify({'error': 'Decryption failed'}), 500
        else:
            return jsonify({'error': 'Not found'}), 404
    return jsonify({'error': 'Database error'}), 500

@app.route('/generate_password', methods=['GET'])
def generate_password_api():
    length = int(request.args.get('length', 12))
    include_upper = request.args.get('upper') == 'true'
    include_numbers = request.args.get('numbers') == 'true'
    include_symbols = request.args.get('symbols') == 'true'
    
    pwd = generate_strong_password(length, include_upper, include_numbers, include_symbols)
    return jsonify({'password': pwd})

if __name__ == '__main__':
    app.run(debug=True)
