from . import db

class Treatment(db.Model):
    __tablename__ = 'Treatment'

    treatment_id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('Appointment.appointment_id'), nullable=False)

    diagnosis = db.Column(db.Text, nullable=False)
    prescription = db.Column(db.Text)
    notes = db.Column(db.Text)

    appointment = db.relationship('Appointment', back_populates='treatments')
