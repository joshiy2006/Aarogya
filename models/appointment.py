from . import db


class Appointment(db.Model):
    __tablename__ = 'Appointment'

    appointment_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('Doctor.doctor_id'), nullable=False)
    patient_id = db.Column(db.Integer, db.ForeignKey('Patient.patient_id'), nullable=False)

    appointment_date = db.Column(db.Date, nullable=False)
    time = db.Column(db.String(10), nullable=False)
    notes = db.Column(db.Text)
    status = db.Column(db.String(50), nullable=False)

    doctor = db.relationship('Doctor', back_populates='appointments')
    patient = db.relationship('Patient', back_populates='appointments')

    treatments = db.relationship('Treatment', back_populates='appointment', cascade="all, delete-orphan")