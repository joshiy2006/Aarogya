from . import db

class Patient(db.Model):
     __tablename__='Patient'
     patient_id=db.Column(db.Integer, primary_key=True)
     patient_uid=db.Column(db.String(20), unique=True, nullable=False)
     name = db.Column(db.String(100), nullable=False)
     age =db.Column(db.Integer)
     gender=db.Column(db.String(15))
     phone = db.Column(db.String(15))
     email = db.Column(db.String(100), unique=True)
     address=db.Column(db.String(500))
     password= db.Column(db.String(200), nullable=False)
     appointments = db.relationship('Appointment', back_populates='patient', cascade="all, delete-orphan")