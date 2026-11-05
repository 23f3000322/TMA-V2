from flask import Flask
from models import db , User , Staff_Profile, Trek ,Booking

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tma-v2.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config["SECRET_KEY"] = "trek-secret-key"

db.init_app(app)

with app.app_context():
    db.create_all()
    
    existing_admin = User.query.filter_by(role="Admin").first()

    if existing_admin is None:
        new_admin = User(
            username="admin",
            user_email="admin@gmail.com",
            user_password="password",
            user_name="System_Admin",
            user_phone="0123456789",
            role = "Admin",
            status="active"
        )
        db.session.add(new_admin)
        db.session.commit()