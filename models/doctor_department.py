from . import db


doctor_department = db.Table(
    'Doctor_Department',
    db.Column('id', db.Integer, primary_key=True, autoincrement=True),
    db.Column('doctor_id', db.Integer, db.ForeignKey('Doctor.doctor_id'), nullable=False),
    db.Column('department_id', db.Integer, db.ForeignKey('Department.dept_id'), nullable=False),
    db.UniqueConstraint('doctor_id', 'department_id', name='unique_doctor_department')
)

