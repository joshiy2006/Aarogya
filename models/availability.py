from . import db

class Availability(db.Model):
    __tablename__ = 'Availability'
    availability_id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('Doctor.doctor_id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    morning_slots = db.Column(db.JSON, nullable=False, default=list)
    evening_slots = db.Column(db.JSON, nullable=False, default=list)

    doctor = db.relationship('Doctor', backref='availabilities')
