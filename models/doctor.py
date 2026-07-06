from . import db

class Doctor(db.Model):
     __tablename__='Doctor'
     doctor_id=db.Column(db.Integer, primary_key=True)
     doctor_uid=db.Column(db.String(20), unique=True, nullable=False)
     name=db.Column(db.String(150), nullable=False)
     phone=db.Column(db.String(15))
     email=db.Column(db.String(100), unique=True)
     password=db.Column(db.String(200), nullable=False)
     appointments = db.relationship('Appointment', back_populates='doctor', cascade="all, delete-orphan")
     
     departments = db.relationship('Department',secondary='Doctor_Department',back_populates='doctors')