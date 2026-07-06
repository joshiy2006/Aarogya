from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from datetime import datetime, date

from models.admin import Admin
from models.patient import Patient
from models.doctor import Doctor
from models import db

from helpers.password_utils import check_password, hash_password, validate_password
from helpers.uid_utils import generate_patient_uid

auth_bp = Blueprint("auth_bp", __name__)

@auth_bp.route("/", methods=["GET","POST"])
def base():
    return render_template("base.html")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method=="GET":
        return render_template("login.html")
    elif request.method=="POST":
        user_input=request.form.get('id').strip()
        password=request.form.get('password')
        role=request.form.get('role')

        user=None

        if role=='doctor':
            user=Doctor.query.filter((Doctor.doctor_uid==user_input) | (Doctor.email==user_input)).first()
            if not user:
                flash('You are not a registered doctor. Please contact admin.', 'error')
                return render_template('login.html')

        elif role=='patient':
            user=Patient.query.filter((Patient.patient_uid==user_input) | (Patient.email==user_input)).first()
            if not user:
                flash('You are not a registered patient. Kindly register yourself first.', 'error')
                return render_template('login.html')
        elif role=='admin':
            user=Admin.query.filter(Admin.admin_uid==user_input).first()
            if not user:
                flash('You are not a registered admin.', 'error')
                return render_template('login.html')
        
        if role in ['doctor', 'patient']:
            if check_password(password, user.password):
                session['user']=user.name
                session['role']=role
                
                if role == 'doctor':
                    session['doctor_id'] = user.doctor_id
                    return redirect(url_for('doctor.doctor_dashboard', doctor_id=user.doctor_id))
                elif role == 'patient':
                    session['patient_id'] = user.patient_id
                    return redirect(url_for('patient.patient_dashboard', patient_id=user.patient_id))
                
            else:
                flash('Incorrect password')
                return render_template('login.html')
            
        
        if role=='admin':
            if check_password(password, user.password):
                session['user']='Admin'
                session['role']='admin'
                flash('Login successful', 'success')
                return redirect(url_for('admin.admin_dashboard'))
            
            else:
                flash('Incorrect password', 'error')
                return render_template('login.html')
            
    else:
        return render_template('error.html')
    

@auth_bp.route("/register",methods=["GET","POST"])
def register():
    if request.method=="GET":
        return render_template("register.html")
    elif request.method=='POST':
        first_name=request.form.get('fname').strip()
        last_name=request.form.get('lname').strip()
        gender=(request.form.get('gender') or '')

        dob=request.form.get('dob','')
        dob = datetime.strptime(dob, "%Y-%m-%d").date()
        today = date.today()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

        phone = request.form.get('phone', '').strip()
        
        email=request.form.get('email', '').strip()
        existing = Patient.query.filter_by(email=email).first()
        if existing:
            flash("This email is already registered. Please log in.", "error")
            return redirect(url_for('auth_bp.login'))

        street=request.form.get('street','').strip()
        area=request.form.get('area','').strip()
        city=request.form.get('city','').strip()
        state=request.form.get('state','').strip()
        pin=request.form.get('pin','').strip()
        address= f"{street}, {area}, {city}, {state} - {pin}"
        name=f"{first_name} {last_name}"

        password=request.form.get('password')
        if not validate_password(password):
            flash('Password must contain at least 8 characters, at least one uppercase and lowercase letter and at least one number.','error')
            return redirect(url_for('auth_bp.register'))
        hashed_password=hash_password(password)
        
        patient_uid=generate_patient_uid()
        new_patient=Patient(patient_uid=patient_uid,name=name, age=age, gender=gender, phone=phone, email=email, address=address, password=hashed_password)
        db.session.add(new_patient)
        db.session.commit()

        flash('Successfully registered. Please log in.', 'success')
        return redirect(url_for('auth_bp.login'))
    
@auth_bp.route('/logout')
def log_out():
    session.clear()
    flash("You have been logged out successfully", "success")
    return redirect(url_for('auth_bp.login'))

