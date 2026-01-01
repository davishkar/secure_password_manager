import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

# Connect to MySQL Server (no database selected yet) to create DB
try:
    mydb = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "")
    )
    cursor = mydb.cursor()

    db_name = os.getenv("DB_NAME", "secure_password_manager")
    
    # Create Database
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
    print(f"Database '{db_name}' check/creation successful.")
    
    # Select Database
    cursor.execute(f"USE {db_name}")

    # Create Users Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(50) UNIQUE NOT NULL,
        email VARCHAR(100) UNIQUE NOT NULL,
        password_hash VARCHAR(255) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    print("Table 'users' check/creation successful.")

    # Create Passwords Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS passwords (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        website VARCHAR(100) NOT NULL,
        username VARCHAR(100) NOT NULL,
        encrypted_password TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)
    print("Table 'passwords' check/creation successful.")

    cursor.close()
    mydb.close()
    print("Database initialization completed.")

except mysql.connector.Error as err:
    print(f"Database Error: {err}")
