
from datetime import timedelta
import secrets

class Config:

    
    SECRET_KEY = secrets.token_hex(32)

    
    SQLALCHEMY_DATABASE_URI = "sqlite:///tma-v2.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    
    JWT_SECRET_KEY = secrets.token_hex(32)
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=30)
