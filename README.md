# Aarogya - A Hospital Management System

A full-stack Flask-based hospital management system that supports Admin, Doctor, and Patient workflows including appointments, treatments, statistics dashboards, and secure authentication.

📌 Features
1. Admin
   - Manage Doctors, Patients, Departments
   - Add and update doctor profiles.
   - View all appointments (upcoming and past)
   - Search patients by name, ID, or contact.
   - Search doctors by name or specialization.
   - Blacklist/remove doctors or patients from the system.

2. Doctor
   - View upcoming appointments
   - Update appointment status (Complete / Cancel)
   - Add treatment details

3. Patient
   - Book appointments
   - View treatment history timeline
   - Dashboard with treatment distribution graph

4. Authentication
   - Password hashing using bcrypt
   - Unique UID generation
   - Session-based login for Admin, Doctor, and Patient


## 🛠️ Installation Guide
1️. Clone the Repository
   - git clone https://github.com/24f3001150/hospital-management-system/
   - cd 24f3001150-hospital-management-system

## 🔧 Installing Dependencies

You can install all required libraries using:
pip install -r requirements.txt

You do NOT need a virtual environment, but it is recommended.
If you want to create one:
  `python -m venv venv`
   ` venv\Scripts\activate`
   ` pip install -r requirements.txt `

# Running the Application

## Run:
python app.py

The app will start at:
http://127.0.0.1:5000/

## Database

The project uses Flask SQLAlchemy.


📡 API Endpoints (Brief)
1. GET /api/doctors
   ->Retrieve all doctors.

2. POST /api/doctors
  -> Create a new doctor.

3. GET /api/patients
  -> Retrieve all patients.

4.  POST /api/patients
  -> Create a new patient.

5. GET /api/appointments
  -> List all appointments.

6. POST /api/appointments
  -> Create an appointment.

Full documentation available in api.yaml.
