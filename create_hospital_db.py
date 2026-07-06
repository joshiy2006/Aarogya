import sqlite3
import datetime
import bcrypt
import os
print("DB being created at:", os.path.abspath("hospital.sqlite3"))


conn = sqlite3.connect("hospital.sqlite3")
cursor = conn.cursor()

cursor.execute("PRAGMA foreign_keys = ON")

plain_admin_password = "admin123"
hashed_admin_password = bcrypt.hashpw(plain_admin_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


cursor.executescript("""
CREATE TABLE IF NOT EXISTS Admin (
    admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
    admin_uid TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS Department (
    dept_id INTEGER PRIMARY KEY AUTOINCREMENT,
    dept_name TEXT NOT NULL UNIQUE,
    description TEXT,
    doctors_registered INTEGER
);

CREATE TABLE IF NOT EXISTS Doctor (
    doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,
    doctor_uid TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    phone TEXT,
    email TEXT UNIQUE,
    password TEXT NOT NULL
);

-- Junction table for Many-to-Many Doctor <-> Department
CREATE TABLE IF NOT EXISTS Doctor_Department (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    doctor_id INTEGER NOT NULL,
    department_id INTEGER NOT NULL,
    FOREIGN KEY (doctor_id) REFERENCES Doctor(doctor_id),
    FOREIGN KEY (department_id) REFERENCES Department(dept_id),
    UNIQUE (doctor_id, department_id)
);

CREATE TABLE IF NOT EXISTS Patient (
    patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_uid TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    age INTEGER,
    gender TEXT,
    phone TEXT,
    email TEXT UNIQUE,
    address TEXT,
    password TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS Appointment (
    appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    doctor_id INTEGER NOT NULL,
    patient_id INTEGER NOT NULL,
    appointment_date TEXT NOT NULL,
    time TIME NOT NULL,
    notes TEXT,
    status TEXT NOT NULL,
    FOREIGN KEY (doctor_id) REFERENCES Doctor(doctor_id),
    FOREIGN KEY (patient_id) REFERENCES Patient(patient_id)
);

CREATE TABLE IF NOT EXISTS Treatment (
    treatment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    appointment_id INTEGER NOT NULL,
    diagnosis TEXT NOT NULL,
    prescription TEXT,
    notes TEXT,
    FOREIGN KEY (appointment_id) REFERENCES Appointment(appointment_id)
);
                     
CREATE TABLE IF NOT EXISTS Availability (
    availability_id INTEGER PRIMARY KEY AUTOINCREMENT,
    doctor_id INTEGER NOT NULL,
    date TEXT NOT NULL,
    morning_slots TEXT,
    evening_slots TEXT,
    FOREIGN KEY (doctor_id) REFERENCES Doctor(doctor_id)
);
""")


cursor.execute("""
INSERT OR IGNORE INTO Admin (admin_uid, password)
VALUES (?, ?);
""", ('admin001', hashed_admin_password))

departments = [
    ("Cardiology",),
    ("Neurology",),
    ("Orthopedics",),
    ("Pediatrics",),
    ("Endocrinology",),
    ("Gastroenterology",),
    ("Oncology",),
    ("Pulmonology",),
    ("Dermatology",),
    ("Psychiatry",),
    ("Ophthalmology",),
    ("General Surgery",),
    ("Obstetrics and Gynecology (OB/GYN)",)
]
cursor.executemany("INSERT OR IGNORE INTO Department (dept_name) VALUES (?)", departments)

conn.commit()
conn.close()

print("✅ Database created successfully!")