from flask import Flask
from models import db , User , Staff_Profile, Trek ,Booking
from config import Config
from flask_jwt_extended import JWTManager
from werkzeug.security import generate_password_hash
from auth.routes import auth_bp
from flask_mail import Mail
from flask_caching import Cache

from flask_cors import CORS

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "http://localhost:5174"}})
app.config.from_object(Config)

app.config["CACHE_TYPE"] = "RedisCache"
app.config["CACHE_REDIS_HOST"] = "localhost"
app.config["CACHE_REDIS_PORT"] = 6379
app.config["CACHE_REDIS_DB"] = 2
app.config["CACHE_DEFAULT_TIMEOUT"] = 60

cache = Cache(app)

mail = Mail(app)

jwt = JWTManager(app)


db.init_app(app)
app.register_blueprint(auth_bp, url_prefix="/api")

with app.app_context():
    db.create_all()
    
    existing_admin = User.query.filter_by(role="Admin").first()

    if existing_admin is None:
        new_admin = User(
            username = "ADMIN",
            user_email = "sonawanepratik120@gmail.com",
            user_password=generate_password_hash("P@ssw0rd"),
            user_name = "System Admin",
            user_phone = "9876543210",
            role = "Admin",
            status = "active"
        )
        db.session.add(new_admin)
        db.session.commit()
        
if __name__ == "__main__":
    app.run(debug=True)