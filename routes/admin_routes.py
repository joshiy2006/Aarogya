from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from datetime import datetime, time, date
from models import db
from models.doctor import Doctor
from models.patient import Patient
from models.department import Department
from models.treatment import Treatment
from models.appointment import Appointment
from helpers.password_utils import hash_password
from helpers.uid_utils import generate_patient_uid, generate_doctor_uid

admin_bp = Blueprint("admin", __name__, url_prefix="/admin_dashboard")

    
@admin_bp.route('/admin_dashboard', methods=['GET','POST'])
def admin_dashboard():
    if request.method=='GET':
        total_doctors=Doctor.query.count()
        total_patients=Patient.query.count()
        total_appointments=Appointment.query.filter(Appointment.status=='Booked').count()
        return render_template('admin_dashboard.html', total_doctors=total_doctors, total_patients=total_patients, total_appointments=total_appointments)
    
# admin doctors - search and display doctors
@admin_bp.route('/admin_dashboard/admin_doctors', methods=['GET', 'POST'])
def admin_doctors():
    query = request.args.get('admin_input', '').strip()

    if query:
        doctors = (Doctor.query.join(Doctor.departments).filter((Doctor.name.ilike(f'%{query}%')) | (Department.dept_name.ilike(f'%{query}%'))).distinct().all())
    else:
        doctors = Doctor.query.all()

    return render_template('admin_doctors.html', doctors=doctors)

# add a doctor
@admin_bp.route('/admin_dashboard/add_doctor', methods=['GET','POST'])
def add_doctor():
    departments = Department.query.order_by(Department.dept_name).all() 
    if request.method=='GET':
        return render_template('add_doctor.html', departments=departments)
    elif request.method=='POST':
        uid=generate_doctor_uid()
        name=request.form.get('name','').strip()
        phone=request.form.get('phone','').strip()
        email=request.form.get('email','').strip()
        dummy_password=hash_password('doctor123')

        selected_dept_ids = request.form.getlist('departments')  
        new_department_name = request.form.get('new_department', '').strip()

        user=None
        user=Doctor.query.filter((Doctor.doctor_uid==uid) | (Doctor.email==email)).first()
        if user:
            flash('A doctor with the same email already exists.','error')
            return redirect(url_for('admin.add_doctor'))
        new_doctor=Doctor(doctor_uid=uid, name=name, phone=phone, email=email, password=dummy_password)

        for dept_id in selected_dept_ids:
            department = Department.query.get(int(dept_id))
            if department:
                new_doctor.departments.append(department)
                department.doctors_registered = (department.doctors_registered or 0) + 1

        if new_department_name:
            existing = Department.query.filter(db.func.lower(Department.dept_name) == new_department_name.lower()).first()
            if not existing:
                new_dept = Department(dept_name=new_department_name.title(), doctors_registered=1)
                db.session.add(new_dept)
                new_doctor.departments.append(new_dept)
            else:
                new_doctor.departments.append(existing)
                existing.doctors_registered = (existing.doctors_registered or 0) + 1


        db.session.add(new_doctor)
        db.session.commit()
        flash('Doctor added successfully!','success')
        return render_template('add_doctor.html', departments=departments)
    
# view doctor profile
@admin_bp.route('/admin_dashboard/view_doctor/<int:doctor_id>', methods=['GET','POST'])
def view_doctor(doctor_id):
    doctor=Doctor.query.get_or_404(doctor_id)
    return render_template('view_doctor.html',doctor=doctor)

# update details of a doctor
@admin_bp.route('/admin_dashboard/doctor/<int:doctor_id>/update_doctor', methods=['GET', 'POST'])
def update_doctor(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    departments = Department.query.all() 

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']

        user=None
        user = Doctor.query.filter((Doctor.email == email) & (Doctor.doctor_id != doctor_id)).first()

        if user:
            flash('A doctor with the same email already exists.','error')
            return redirect(url_for('admin.update_doctor', doctor_id=doctor_id, departments=departments))
        selected_department_ids = request.form.getlist('departments')
        doctor.departments = Department.query.filter(Department.dept_id.in_(selected_department_ids)).all()
        doctor.name=name
        doctor.email=email
        doctor.phone=phone

        db.session.commit()
        flash('Doctor details updated successfully!', 'success')
        return redirect(url_for('admin.view_doctor', doctor_id=doctor_id))

    return render_template('update_doctor.html', doctor=doctor, departments=departments)

# to delete a doctor
@admin_bp.route('/admin_dashboard/delete_doctor/<int:doctor_id>', methods=['GET','POST'])
def delete_doctor(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)

    try:
        db.session.delete(doctor)
        db.session.commit()
        flash(f"Doctor '{doctor.name}' deleted successfully.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error deleting doctor: {e}", "danger")

    return redirect(url_for('admin.admin_doctors'))


# routes for patients - search and display the list of patients
@admin_bp.route('/admin_dashboard/admin_patients', methods=['GET', 'POST'])
def admin_patients():
    query = request.args.get('admin_input', '').strip()

    if query:
        if len(query)==1:
            patients=Patient.query.filter((Patient.patient_id.ilike(f'%{query}%')))
        else:
            patients=Patient.query.filter((Patient.name.ilike(f'%{query}%')) | (Patient.phone.ilike(f'%{query}%')) | (Patient.patient_uid.ilike(f'%{query}%')))
    else:
        patients = Patient.query.all()

    return render_template('admin_patients.html', patients=patients)

# add a new patient
@admin_bp.route('/admin_dashboard/add_patient', methods=['GET','POST'])
def add_patient(): 
    if request.method=='GET':
        return render_template('add_patient.html')
    elif request.method=='POST':
        uid=generate_patient_uid()
        name=request.form.get('name','').strip()
        age=request.form.get('age','').strip()
        gender=request.form.get('gender','').strip()
        phone=request.form.get('phone','').strip()
        email=request.form.get('email','').strip()
        address=request.form.get('address','').strip()
        dummy_password=hash_password('patient123')

       
        user=None
        user=Patient.query.filter((Patient.patient_uid==uid) | (Patient.email==email)).first()
        if user:
            flash('A patient with the same email already exists.','error')
            return redirect(url_for('admin.add_patient'))
        new_patient=Patient(patient_uid=uid, name=name, age=age, gender=gender,phone=phone, email=email, address=address, password=dummy_password)

        db.session.add(new_patient)
        db.session.commit()
        flash('Patient added successfully!','success')
        return render_template('add_patient.html')
    else:
        return render_template('error.html')
    
# view the patient profile
@admin_bp.route('/admin_dashboard/view_patient/<int:patient_id>', methods=['GET','POST'])
def view_patient(patient_id):
    patient=Patient.query.get_or_404(patient_id)
    return render_template('view_patient.html',patient=patient)

# view treatment records for a patient
@admin_bp.route('/admin_dashboard/view_treatment/<int:patient_id>', methods=['GET','POST'])
def view_treatment(patient_id):
    patient=Patient.query.get_or_404(patient_id)
    treatment_history = (Treatment.query.join(Appointment).filter(Appointment.patient_id == patient_id).order_by(Appointment.appointment_date.desc(), Treatment.treatment_id.desc()).all())

    return render_template(
        'view_treatment.html',
        patient=patient,
        treatment_history=treatment_history
    )

# upadte patient details
@admin_bp.route('/admin_dashboard/update_patient/<int:patient_id>', methods=['GET', 'POST'])
def update_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)

    if request.method == 'POST':
        phone=request.form['phone']
        email=request.form['email']
        patient.name = request.form['name']
        patient.age = request.form['age']
        patient.gender = request.form['gender']
        patient.address = request.form['address']

        user=None
        user = Patient.query.filter((Patient.email == email) & (Patient.patient_id != patient_id)).first()

        if user:
            flash('A patient with the same email already exists.','error')
            return redirect(url_for('admin.update_patient', patient_id=patient_id))
        
        patient.email=email
        patient.phone=phone

        db.session.commit()
        flash("Patient details updated successfully!", "success")
        return redirect(url_for('admin.view_patient',patient_id=patient_id))

    return render_template('update_patient.html', patient=patient)

# delete an existing patient
@admin_bp.route('/admin_dashboard/delete_patient/<int:patient_id>', methods=['GET','POST'])
def delete_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)

    try:
        db.session.delete(patient)
        db.session.commit()
        flash(f"Patient '{patient.name}' deleted successfully.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error deleting patient: {e}", "danger")

    return redirect(url_for('admin.admin_patients'))

# display all appointments 
@admin_bp.route('/admin_dashboard/appointments', methods=['GET'])
def admin_appointments():
   
    appointments = Appointment.query.join(Doctor).join(Patient).add_columns(Appointment.appointment_id,Appointment.appointment_date,Appointment.time,Appointment.status,Doctor.name.label("doctor_name"),Patient.name.label("patient_name")).order_by(Appointment.appointment_date.desc(), Appointment.time.desc()).all()

    current_time = datetime.now()
    upcoming = []
    past = []

    for appt in appointments:
        raw = appt.time.strip()

        if "-" in raw:
            start_hour = raw.split("-")[0]
            time_obj = time(int(start_hour), 0)
        else:
            time_obj = datetime.strptime(raw, "%H:%M").time()

        appt_datetime = datetime.combine(appt.appointment_date, time_obj)

        if appt_datetime >= current_time:
            upcoming.append(appt)
        else:
            past.append(appt)


    return render_template('admin_appointments.html',upcoming=upcoming,past=past)

# show stats, visuals
@admin_bp.route('/admin_dashboard/admin_statistics')
def admin_statistics():
    total_doctors = Doctor.query.count()
    total_patients = Patient.query.count()
    total_appointments = Appointment.query.count()

    
    active_doctors = (db.session.query(Doctor).join(Appointment).filter(Appointment.appointment_date >= datetime.now()).distinct().count())

    inactive_doctors = total_doctors - active_doctors

    
    active_patients = (db.session.query(Patient).join(Appointment).filter(Appointment.appointment_date >= datetime.now()).distinct().count())

    inactive_patients = total_patients - active_patients

   
    upcoming_appointments = Appointment.query.filter(Appointment.appointment_date >= datetime.now()).count()
    past_appointments = Appointment.query.filter(Appointment.appointment_date < datetime.now()).count()

    return render_template(
        'admin_statistics.html',
        total_doctors=total_doctors,
        total_patients=total_patients,
        total_appointments=total_appointments,
        upcoming_appointments=upcoming_appointments,
        past_appointments=past_appointments,
        active_doctors=active_doctors,
        inactive_doctors=inactive_doctors,
        active_patients=active_patients,
        inactive_patients=inactive_patients
    )