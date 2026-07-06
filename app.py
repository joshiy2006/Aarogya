from flask import Flask
import os

from models import db

curr_dir=os.path.abspath(os.path.dirname(__file__))

app=Flask(__name__)
app.secret_key='24f3001150'

app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///'+os.path.join(curr_dir,'hospital.sqlite3')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS']=False

db.init_app(app)


from routes.admin_routes import admin_bp
from routes.auth_routes import auth_bp
from routes.doctor_routes import doctor_bp
from routes.patient_routes import patient_bp
from routes.api_routes import api_bp

app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(doctor_bp)
app.register_blueprint(patient_bp)
app.register_blueprint(api_bp)

        
if __name__=='__main__':
     app.run()