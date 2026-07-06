import datetime
from datetime import datetime
from models.patient import Patient
from models.doctor import Doctor

def generate_patient_uid():
    """Generates a unique patient UID like PAT250001"""
    year = datetime.now().year % 100  
    last = Patient.query.order_by(Patient.patient_id.desc()).first()
    next_id = (last.patient_id + 1) if last else 1
    return f"PAT{year:02d}{next_id:04d}"

def generate_doctor_uid():
    """Generates a unique doctor UID like DOC250001"""
    year = datetime.now().year % 100
    last = Doctor.query.order_by(Doctor.doctor_id.desc()).first()
    next_id = (last.doctor_id + 1) if last else 1
    return f"DOC{year:02d}{next_id:04d}"
