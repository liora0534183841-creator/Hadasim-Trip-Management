from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Teacher(db.Model):
    id = db.Column(db.String(9), primary_key=True)
    first_name = db.Column(db.String(20), nullable=False)
    last_name = db.Column(db.String(20), nullable=False)
    
    # Optional: handles general supervisors or unassigned staff members
    classroom = db.Column(db.String(10), nullable=True)

    # Stored in Decimal Degrees for mapping engine compatibility
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)

class Student(db.Model):
    id = db.Column(db.String(9), primary_key=True)
    first_name = db.Column(db.String(20), nullable=False)
    last_name = db.Column(db.String(20), nullable=False)
    
    # Mandatory for geofencing and group tracking
    classroom = db.Column(db.String(10), nullable=False)

    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)