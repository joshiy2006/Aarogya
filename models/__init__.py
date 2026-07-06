from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .doctor import Doctor
from .patient import Patient
from .admin import Admin
from .department import Department
from .appointment import Appointment
from .treatment import Treatment
from .availability import Availability
from .doctor_department import doctor_department
