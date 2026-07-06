from flask import Blueprint, render_template, redirect, url_for, flash, request
from datetime import datetime, timedelta, date
from sqlalchemy import func
from models import db
from models.doctor import Doctor
from models.patient import Patient
from models.appointment import Appointment
from models.treatment import Treatment
from models.availability import Availability
from helpers.password_utils import hash_password
from helpers.password_utils import validate_password

doctor_bp = Blueprint("doctor", __name__, url_prefix="/doctor")

@doctor_bp.route('/doctor_dashboard/<int:doctor_id>')
def doctor_dashboard(doctor_id):
    today = date.today()
    week_later = today + timedelta(days=7)

    todays_appointments = Appointment.query.filter(Appointment.doctor_id == doctor_id,Appointment.appointment_date == today,Appointment.status == 'Booked').count()

    weekly_appointments = Appointment.query.filter(Appointment.doctor_id == doctor_id,Appointment.appointment_date >= today,Appointment.appointment_date <= week_later,Appointment.status == 'Booked').count()

    patients_assigned = db.session.query(func.count(func.distinct(Appointment.patient_id))).filter(Appointment.doctor_id == doctor_id).scalar()

    return render_template('doctor_dashboard.html',todays_appointments=todays_appointments,weekly_appointments=weekly_appointments,patients_assigned=patients_assigned)

@doctor_bp.route('/doctor_dashboard/appointments/<int:doctor_id>')
def doctor_appointments(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    today = date.today()
    week_end = today + timedelta(days=7)

    daily_appointments = Appointment.query.filter_by(doctor_id=doctor_id)\
        .filter(Appointment.appointment_date == today).all()
    
    weekly_appointments = Appointment.query.filter_by(doctor_id=doctor_id)\
        .filter(Appointment.appointment_date.between(today, week_end)).all()

    return render_template('doctor_appointments.html',daily_appointments=daily_appointments,weekly_appointments=weekly_appointments)


@doctor_bp.route('/update_appointment_status/<int:appointment_id>', methods=['POST'])
def update_appointment_status(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    new_status = request.form.get('status')


    if new_status not in ['Completed', 'Cancelled']:
        flash('Invalid status.', 'error')
        return redirect(request.referrer)

    appointment.status = new_status
    db.session.commit()

    if new_status == 'Completed':
        flash('Appointment marked as Completed. Please add treatment details.', 'info')
        return redirect(url_for('doctor.add_treatment', appointment_id=appointment_id))

    flash(f'Appointment marked as {new_status}.', 'success')
    return redirect(request.referrer)


@doctor_bp.route('/doctor_dashboard/<int:doctor_id>/doctor_patients')
def doctor_patients(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    
    patients = (db.session.query(Patient).join(Appointment).filter(Appointment.doctor_id == doctor_id).distinct().all())
    return render_template('doctor_patients.html', doctor_id=doctor_id, patients=patients)


@doctor_bp.route('/doctor_dashboard/<int:doctor_id>/update_treatment/<int:patient_id>', methods=['GET', 'POST'])
def update_treatment(doctor_id, patient_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    
    appointments = Appointment.query.filter_by(doctor_id=doctor_id, patient_id=patient_id, status='Completed').all()
    patient = Patient.query.get_or_404(patient_id)

    if request.method == 'POST':
        appointment_id = request.form['appointment_id']
        diagnosis = request.form['diagnosis']
        prescription = request.form['prescription']
        notes = request.form['notes']

        new_treatment = Treatment(appointment_id=appointment_id,diagnosis=diagnosis,prescription=prescription,notes=notes)
        db.session.add(new_treatment)
        db.session.commit()
        flash("Treatment record added successfully!", "success")
        return redirect(url_for('doctor.update_treatment', doctor_id=doctor_id, patient_id=patient_id))

    
    treatment_history = (Treatment.query.join(Appointment).filter(Appointment.doctor_id == doctor_id,Appointment.patient_id == patient_id).order_by(Appointment.appointment_date.desc(), Treatment.treatment_id.desc()).all())

    return render_template('update_treatment.html',doctor_id=doctor_id,patient=patient,appointments=appointments,treatment_history=treatment_history)

@doctor_bp.route('/add_treatment/<int:appointment_id>', methods=['GET', 'POST'])
def add_treatment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)

    if request.method == 'POST':
        diagnosis = request.form.get('diagnosis')
        prescription = request.form.get('prescription')
        notes = request.form.get('notes')
        appt_date=appointment.appointment_date

        new_treatment = Treatment(appointment_id=appointment_id,diagnosis=diagnosis,prescription=prescription,notes=notes)
        db.session.add(new_treatment)
        db.session.commit()
        flash('Treatment added successfully!', 'success')
        return redirect(url_for('doctor.doctor_dashboard', doctor_id=appointment.doctor_id))

    return render_template('add_treatment.html', appointment=appointment)

@doctor_bp.route('/doctor/<int:doctor_id>/profile', methods=['GET', 'POST'])
def doctor_profile(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)

    if request.method == 'POST':
        new_email = request.form.get('email')
        new_phone = request.form.get('phone')
        new_password = request.form.get('password')

        if new_password:
            if not validate_password(new_password):
                flash('Password should contain at least 8 characters, with one uppercase and one lowercase character, and one digit.', 'error')
                return redirect(url_for('doctor.doctor_profile', doctor_id=doctor_id))
            else:
                doctor.password = hash_password(new_password)


        if new_email:
            doctor.email = new_email
        if new_phone:
            doctor.phone = new_phone
        if new_password:
            doctor.password = hash_password(new_password)  

        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('doctor.doctor_profile', doctor_id=doctor_id))

    return render_template('doctor_profile.html', doctor=doctor)


@doctor_bp.route('/doctor_dashboard/update_availability/<int:doctor_id>', methods=['GET', 'POST'])
def update_availability(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    today = datetime.now().date()
    next_week = [today + timedelta(days=i) for i in range(7)]

    if request.method == 'POST':
        for date in next_week:

            morning_slots = []
            if request.form.get(f"slot_{date}_9_10"):
                morning_slots.append("9-10")
            if request.form.get(f"slot_{date}_11_12"):
                morning_slots.append("11-12")

            evening_slots = []
            if request.form.get(f"slot_{date}_4_5"):
                evening_slots.append("4-5")
            if request.form.get(f"slot_{date}_5_6"):
                evening_slots.append("5-6")
            if request.form.get(f"slot_{date}_6_7"):
                evening_slots.append("6-7")

            availability = Availability.query.filter_by(doctor_id=doctor_id, date=date).first()

            if availability:
                availability.morning_slots = morning_slots
                availability.evening_slots = evening_slots
            else:
                new_avail = Availability(
                doctor_id=doctor_id,
                date=date,
                morning_slots=morning_slots,
                evening_slots=evening_slots
            )
                db.session.add(new_avail)

        db.session.commit()
        flash("Availability updated successfully!", "success")
        return redirect(url_for('doctor.update_availability', doctor_id=doctor_id))
    
    
    availability_data = {avail.date: avail for avail in Availability.query.filter_by(doctor_id=doctor_id).all()}

    return render_template('update_availability.html',doctor=doctor,next_week=next_week,availability_data=availability_data)


@doctor_bp.route('/doctor_dashboard/doctor_statistics/<int:doctor_id>')
def doctor_statistics(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)

    
    appointments = Appointment.query.filter_by(doctor_id=doctor_id).all()

    appointment_counts = {}
    for appt in appointments:
        date_str = appt.appointment_date 
        appointment_counts[date_str] = appointment_counts.get(date_str, 0) + 1

    labels = sorted(appointment_counts.keys())
    values = [appointment_counts[day] for day in labels]

    return render_template('doctor_statistics.html',doctor=doctor,labels=labels,values=values)