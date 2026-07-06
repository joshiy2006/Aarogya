from flask import Blueprint, jsonify, request 
from models import db, Doctor, Patient, Appointment
from datetime import datetime
from helpers.password_utils import hash_password

api_bp = Blueprint('api', __name__, url_prefix="/api")

# get all doctors
@api_bp.get('/doctors')
def get_doctors():
    doctors = Doctor.query.all()
    output = []

    for d in doctors:
        output.append({
            "doctor_id": d.doctor_id,
            "doctor_uid": d.doctor_uid,
            "name": d.name,
            "email": d.email,
            "phone": d.phone
        })

    return jsonify(output), 200


# add doctor
@api_bp.post('/doctors')
def add_doctor():
    data = request.get_json()
    password=data.get("password")
    hashed_pw=hash_password(password)

    doctor = Doctor(
        doctor_uid=data.get("doctor_uid"),
        name=data.get("name"),
        email=data.get("email"),
        phone=data.get("phone"),
        password=hashed_pw
    )

    db.session.add(doctor)
    db.session.commit()

    return jsonify({"message": "Doctor added successfully"}), 201

# get all patients
@api_bp.get('/patients')
def get_patients():
    patients = Patient.query.all()
    output = []

    for p in patients:
        output.append({
            "patient_id": p.patient_id,
            "patient_uid": p.patient_uid,
            "name": p.name,
            "email": p.email,
            "phone": p.phone,
            "gender": p.gender,
            "age":p.age
        })

    return jsonify(output), 200


# add patient
@api_bp.post('/patients')
def add_patient():
    data = request.get_json()
    password=data.get("password")
    hashed_pw=hash_password(password)

    patient = Patient(
        patient_uid=data.get("patient_uid"),
        name=data.get("name"),
        email=data.get("email"),
        phone=data.get("phone"),
        password=hashed_pw,
        gender=data.get("gender"),
        age=data.get("age"),
        address=data.get("address")
    )

    db.session.add(patient)
    db.session.commit()

    return jsonify({"message": "Patient added successfully"}), 201



# get all appointments
@api_bp.get('/appointments')
def get_appointments():
    appts = Appointment.query.all()
    output = []

    for a in appts:
        output.append({
            "appointment_id": a.appointment_id,
            "doctor_id": a.doctor_id,
            "patient_id": a.patient_id,
            "date": a.appointment_date,
            "slot": a.time,
            "status": a.status
        })

    return jsonify(output), 200

#create appointment
@api_bp.post('/appointments')
def add_appointment():
    data = request.get_json()

    try:
        appt_date = datetime.strptime(data.get("appointment_date"), "%Y-%m-%d").date()
    except:
        return {"error": "Invalid date format, use YYYY-MM-DD"}, 400

    appt = Appointment(
        doctor_id=data.get("doctor_id"),
        patient_id=data.get("patient_id"),
        appointment_date=appt_date,  
        time=data.get("slot"),
        status="Booked"
    )

    db.session.add(appt)
    db.session.commit()

    return {"message": "Appointment created"}, 201