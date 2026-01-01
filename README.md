# Secure Password Manager

A secure, web-based Password Manager built with Python Flask and MySQL.

## Features
- **User Registration & Login**: Secure authentication using bcrypt.
- **Password Management**: Store, view (decrypted), edit, and delete passwords.
- **Strong Encryption**: AES (Fernet) encryption ensures passwords are never stored in plain text.
- **Password Generator**: Built-in tool to generate strong, random passwords.
- **Premium UI**: Modern, responsive dashboard.

## Setup Instructions

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Database Setup**:
   - Create a MySQL database named `password_manager`.
   - Update `db_config.py` with your MySQL credentials.
   - Run `python init_db.py` to create tables.

3. **Run Application**:
Start MySQL: Ensure your local MySQL server is running.
Activate Virtual Environment:
cd secure_password_manager
.\venv\Scripts\activate
Run the App:
python app.py
Open Browser: Go to http://127.0.0.1:5000

   ```bash
   python app.py
   ```

## Technologies
- **Backend**: Python Flask
- **Database**: MySQL
- **Security**: Bcrypt (Hashing), PROPFernet (AES Encryption)
- **Frontend**: HTML5, CSS3, JavaScript
