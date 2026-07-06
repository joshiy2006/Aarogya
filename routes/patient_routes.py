from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from datetime import datetime, date, timedelta, time
from models import db
from models import Appointment, Doctor, Patient, Treatment, Availability, Department
from sqlalchemy.orm import joinedload
from helpers.password_utils import hash_password, validate_password
from helpers.availability_utils import _slot_start_end, _slots_from_value

patient_bp = Blueprint("patient", __name__, url_prefix="/patient")

@patient_bp.route('/patient_dashboard/<int:patient_id>')
def patient_dashboard(patient_id):
    today = date.today()
    week_later = today + timedelta(days=7)

    todays_appointments = Appointment.query.filter(Appointment.patient_id == patient_id,Appointment.appointment_date == today,Appointment.status == 'Booked' ).count()

    weekly_appointments = Appointment.query.filter(Appointment.patient_id == patient_id,Appointment.appointment_date >= today,Appointment.appointment_date <= week_later,Appointment.status == 'Booked').count()

    return render_template('patient_dashboard.html',todays_appointments=todays_appointments,weekly_appointments=weekly_appointments,patient_id=patient_id)

@patient_bp.route('/patient_dashboard/patient_doctors', methods=['GET', 'POST'])
def patient_doctors():
    query = request.args.get('patient_input', '').strip()

    if query:
        doctors = (Doctor.query.join(Doctor.departments).filter((Doctor.name.ilike(f'%{query}%')) | (Department.dept_name.ilike(f'%{query}%'))).distinct().all())
    else:
        doctors = Doctor.query.all()

    return render_template('patient_doctors.html', doctors=doctors)

@patient_bp.route('/patient_dashboard/patient_view_doctor/<int:doctor_id>', methods=['GET','POST'])
def patient_view_doctor(doctor_id):
    doctor=Doctor.query.get_or_404(doctor_id)
    return render_template('patient_view_doctor.html',doctor=doctor)


    
@patient_bp.route("/patient_dashboard/patient_view_doctor/<int:doctor_id>/check_availability/<int:patient_id>", methods=["GET", "POST"])
def check_availability(doctor_id, patient_id):
    today = date.today()
    now = datetime.now()
    now_time=datetime.now().time()
    old_appt_id = request.args.get("old_appt_id", None)

    next_week = [today + timedelta(days=i) for i in range(7)]

    availability_rows = Availability.query.filter_by(doctor_id=doctor_id).all()

    av_dict = {}
    for a in availability_rows:
        if isinstance(a.date, str):
            d = datetime.strptime(a.date, "%Y-%m-%d").date()
        else:
            d = a.date

        av_dict[d] = {
            "morning": _slots_from_value(a.morning_slots),
            "evening": _slots_from_value(a.evening_slots)
        }

    
    booked = Appointment.query.filter(Appointment.doctor_id == doctor_id,Appointment.appointment_date.in_(next_week),Appointment.status.in_(["Booked", "Scheduled"])).all()

    booked_dict = {(appt.appointment_date, appt.time): True for appt in booked}

    weekly_data = []
    for d in next_week:
        m_slots = av_dict.get(d, {}).get("morning", [])
        e_slots = av_dict.get(d, {}).get("evening", [])

        day_slots = []

        for slot in m_slots + e_slots:
            is_past = False

    
            if d == today:
                start_t, end_t = _slot_start_end(slot)
                if now_time >= end_t:
                    is_past = True

    
            is_full = booked_dict.get((d, slot), False)

            day_slots.append({
                "slot": slot,
                "is_available": (not is_past) and (not is_full),
                "is_past": is_past,
                "is_full": is_full
            })

        weekly_data.append({
            "date": d,
            "slots": day_slots
        })

    if request.method == "POST":
        date_str = request.form.get("date")
        slot = request.form.get("slot")
        appointment_date = datetime.strptime(date_str, "%Y-%m-%d").date()

        if old_appt_id:
            appt = Appointment.query.get(old_appt_id)

            appt.appointment_date = appointment_date
            appt.time = slot
            appt.status = "Booked"
            db.session.commit()

            flash("Appointment rescheduled successfully", "success")
            return redirect(url_for("patient.patient_appointments", patient_id=patient_id))

    
        if booked_dict.get((appointment_date, slot), False):
            flash("This slot is already booked.", "error")
            return redirect(request.url)

    
        if appointment_date == today:
            start_h, end_h = _slot_start_end(slot)
            if now_time >= end_h:
                flash("This slot has already passed.", "error")
                return redirect(request.url)


        appt = Appointment(doctor_id=doctor_id,patient_id=patient_id,appointment_date=appointment_date,time=slot,status="Booked")
        db.session.add(appt)
        db.session.commit()

        flash("Appointment booked successfully!", "success")
        return redirect(request.url)

    return render_template("check_availability.html",doctor_id=doctor_id,patient_id=patient_id,weekly_data=weekly_data)



@patient_bp.route("/patient_dashboard/patient_appointments/<int:patient_id>")
def patient_appointments(patient_id):
    today = datetime.today().strftime("%Y-%m-%d")

    appointments = Appointment.query.filter(Appointment.patient_id == patient_id,Appointment.appointment_date >= today,(Appointment.status == "Booked") | (Appointment.status=='Pending-Reschedule')).order_by(Appointment.appointment_date.asc()).all()

    return render_template("patient_appointments.html",appointments=appointments,patient_id=patient_id)

@patient_bp.route("/patient_dashboard/patient_appointments/<int:patient_id>/appointment/<int:appointment_id>/cancel")
def cancel_appointment(patient_id, appointment_id):
    appt = Appointment.query.get_or_404(appointment_id)

    appt.status = "Cancelled"
    db.session.commit()

    flash("Appointment cancelled successfully.", "success")
    return redirect(url_for("patient.patient_appointments", patient_id=patient_id))

@patient_bp.route("/patient/<int:patient_id>/appointment/<int:appointment_id>/reschedule")
def reschedule_appointment(patient_id, appointment_id):
    appt = Appointment.query.get_or_404(appointment_id)

    appt.status = "Cancelled"
    db.session.commit()

    return redirect(url_for("patient.check_availability",doctor_id=appt.doctor_id,patient_id=patient_id,old_appt_id=appointment_id))


@patient_bp.route('/patient_dashboard/statistics')
def patient_statistics():
    patient_id = session.get("patient_id") 

    
    appointments = Appointment.query.filter_by(patient_id=patient_id).all()
    appointment_ids = [appt.appointment_id for appt in appointments]

   
    treatments = Treatment.query.filter(
        Treatment.appointment_id.in_(appointment_ids)
    ).all()

   
    diagnosis_counts = {}
    for t in treatments:
        diag = t.diagnosis.strip().title()
        diagnosis_counts[diag] = diagnosis_counts.get(diag, 0) + 1

   
    labels = list(diagnosis_counts.keys())
    values = list(diagnosis_counts.values())

    return render_template(
        "patient_statistics.html",
        labels=labels,
        values=values
    )




@patient_bp.route('/patient/<int:patient_id>/profile', methods=['GET', 'POST'])
def patient_profile(patient_id):
    patient = Patient.query.get_or_404(patient_id)

    if request.method == 'POST':
        new_email = request.form.get('email')
        new_phone = request.form.get('phone')
        new_password = request.form.get('password')
        new_age=request.form.get('age')
        new_add=request.form.get('address')

        if new_password:
            if not validate_password(new_password):
                flash('Password should contain at least 8 characters, with one uppercase and one lowercase character, and one digit.', 'error')
                return redirect(url_for('patient.patient_profile', patient_id=patient_id))
            else:
                patient.password = hash_password(new_password)

        if new_email:
            patient.email = new_email
        if new_phone:
            patient.phone = new_phone
        if new_password:
            patient.password = hash_password(new_password)  
        if new_age:
            try:
                age_int=int(new_age)
                if age_int<0:
                    flash('Age cannot be negative.','error')
                    return redirect(url_for('patient.patient_profile', patient_id=patient_id))
                else:
                    patient.age=age_int
            except ValueError:
                flash('Age must be a valid number','error')
                return redirect(url_for('patient.patient_profile', patient_id=patient_id))
        if new_add:
            patient.address=new_add

        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('patient.patient_profile', patient_id=patient_id))

    return render_template('patient_profile.html', patient=patient)


@patient_bp.route('/patient/<int:patient_id>/history')
def patient_history(patient_id):
    patient = Patient.query.get_or_404(patient_id)

    
    appointments = (Appointment.query.options(joinedload(Appointment.doctor)).filter_by(patient_id=patient_id).order_by(Appointment.appointment_date.desc(), Appointment.appointment_id.desc()).all())

    history = []
    for appt in appointments:
        
        treatments = Treatment.query.filter_by(appointment_id=appt.appointment_id).order_by(Treatment.treatment_id.asc()).all()

        treatment_list = []
        for t in treatments:
            
            ts = None
            if hasattr(t, 'updated_at') and t.updated_at:
                ts = t.updated_at if isinstance(t.updated_at, datetime) else None
            elif hasattr(t, 'created_at') and t.created_at:
                ts = t.created_at if isinstance(t.created_at, datetime) else None

            treatment_list.append({"diagnosis": getattr(t, "diagnosis", None),"prescription": getattr(t, "prescription", None),"notes": getattr(t, "notes", None),"timestamp": ts})

       
        history.append({"appointment_id": appt.appointment_id,"appointment_date": appt.appointment_date, "time": getattr(appt, "time", None),"status": getattr(appt, "status", None),"doctor_name": appt.doctor.name if appt.doctor else "Unknown","treatments": treatment_list})

    return render_template("patient_history.html",patient=patient,history=history)
