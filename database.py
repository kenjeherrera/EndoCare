
from pathlib import Path
import sqlite3


def get_connection():
    database_path = Path(__file__).resolve().parent / "EndoCare.db"

    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    connection = get_connection()

    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('doctor', 'staff')),
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS patients (
                patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                date_of_birth TEXT,
                sex TEXT,
                contact_number TEXT,
                address TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS consultations (
                consultation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                doctor_id INTEGER NOT NULL,
                consultation_date TEXT NOT NULL,
                chief_complaint TEXT,
                clinical_notes TEXT,
                assessment_plan TEXT,
                follow_up_date TEXT,

                FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
                FOREIGN KEY (doctor_id) REFERENCES users(user_id)
            );

            CREATE TABLE IF NOT EXISTS laboratory_results (
                result_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                recorded_by INTEGER NOT NULL,
                test_name TEXT NOT NULL,
                result_value REAL NOT NULL,
                unit TEXT,
                reference_range TEXT,
                collection_date TEXT NOT NULL,
                notes TEXT,

                FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
                FOREIGN KEY (recorded_by) REFERENCES users(user_id)
            );

            CREATE TABLE IF NOT EXISTS appointments (
                appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                created_by INTEGER NOT NULL,
                appointment_date TEXT NOT NULL,
                reason TEXT,
                status TEXT NOT NULL DEFAULT 'scheduled'
                    CHECK (status IN ('scheduled', 'completed', 'cancelled')),

                FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
                FOREIGN KEY (created_by) REFERENCES users(user_id)
            );
        """)

        connection.commit()
        print("EndoCare database initialized successfully!")

    except sqlite3.Error as error:
        connection.rollback()
        print("Database initialization failed:", error)
        raise

    finally:
        connection.close()
