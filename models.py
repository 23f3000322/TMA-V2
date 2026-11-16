
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()



class User(db.Model):
    __tablename__ = 'users'
    user_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=True)
    user_name = db.Column(db.String(100), nullable=False)
    user_email = db.Column(db.String(100), unique=True, nullable=False)
    user_password = db.Column(db.String(255), nullable=False)
    user_phone = db.Column(db.String(100), unique=True, nullable=False)
    age = db.Column(db.Integer, nullable=True)
    gender = db.Column(db.String(50), nullable=True)
    role = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(100), nullable=False, default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    staff_profile = db.relationship('Staff_Profile', backref='user',uselist=False)



class Staff_Profile(db.Model):

    __tablename__ = 'staff_profile'

    staff_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer,db.ForeignKey('users.user_id'),unique=True,nullable=False)
    is_approved = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)



class Trek(db.Model):

    __tablename__ = 'trek_details'

    trek_id = db.Column(db.Integer, primary_key=True)
    trek_name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    difficulty = db.Column(db.String(100), nullable=False)
    duration = db.Column(db.Integer, nullable=False)
    available_slots = db.Column(db.Integer, nullable=False)
    trek_description = db.Column(db.String(150), nullable=False)
    start_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(100), nullable=False, default='Pending')
    progress_status = db.Column(db.String(100), nullable=False, default='Not Started')
    staff_id = db.Column(db.Integer,db.ForeignKey('users.user_id'))
    staff = db.relationship('User',backref='assigned_treks',foreign_keys=[staff_id])
    created_at = db.Column(db.DateTime, default=datetime.utcnow)



class Booking(db.Model):

    __tablename__ = 'booking'

    booking_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer,db.ForeignKey('users.user_id'),nullable=False)
    trek_id = db.Column(db.Integer,db.ForeignKey('trek_details.trek_id'),nullable=False)
    booking_date = db.Column(db.DateTime,nullable=False,default=datetime.utcnow)
    booking_status = db.Column(db.String(50),nullable=False,default='Booked')
    payment_status = db.Column(db.String(50), nullable=True)
    user = db.relationship('User', backref='bookings')
    trek = db.relationship('Trek', backref='bookings')
