from . import db

class Department(db.Model):
    __tablename__='Department'
    dept_id=db.Column(db.Integer, primary_key=True)
    dept_name=db.Column(db.String(100), unique=True, nullable=False)
    description=db.Column(db.String(200))
    doctors_registered=db.Column(db.Integer, default=0)

    doctors = db.relationship('Doctor',secondary='Doctor_Department',back_populates='departments')