
from flask import Blueprint, request, jsonify
from models import db, User, Staff_Profile
from werkzeug.security import generate_password_hash
from werkzeug.security import check_password_hash
from flask_jwt_extended import create_access_token
from auth.permissions import role_required
from flask_jwt_extended import get_jwt_identity, jwt_required

auth_bp = Blueprint("auth", __name__)





@auth_bp.route("/register", methods=["POST"])
def register():

    data = request.get_json()


    username = data.get("username")
    name = data.get("user_name")
    email = data.get("user_email")
    password = data.get("password")
    phone = data.get("user_phone")
    age = data.get('age')
    gender = data.get('gender')


    if not username or not name or not email or not password:
        return jsonify({"message": "Please fill all required fields"}), 400


    user = User.query.filter_by(username=username).first()

    if user:
        return jsonify({"message": "Username already exists"}), 409


    user = User.query.filter_by(user_email=email).first()

    if user:
        return jsonify({"message": "Email already exists"}), 409


    new_user = User(
        username=username,
        user_name=name,
        user_email=email,
        user_password=generate_password_hash(password),
        user_phone=phone,
        age=age,
        gender=gender,
        role="Trekker"
    )


    db.session.add(new_user)
    db.session.commit()

    return jsonify({"message": "Registration successful"}), 201






@auth_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json()

    username = data.get("username")
    password = data.get("password")


    if not username or not password:
        return jsonify({"message": "Enter username and password"}), 400


    user = User.query.filter_by(username=username).first()


    if not user or not check_password_hash(user.user_password, password):
        return jsonify({"message": "Invalid username or password"}), 401


    if user.status != "active":
        return jsonify({"message": "Account is inactive"}), 403

    # Generate JWT token
    token = create_access_token(
        identity=str(user.user_id),
        additional_claims={"role": user.role}
    )

    return jsonify({
        "message": "Login successful",
        "access_token": token,
        "role": user.role
    }), 200







@auth_bp.route("/admin-test", methods=["GET"])
@role_required("Admin")
def admin_test():

    return jsonify({
        "message": "Welcome Admin! Access granted."
    }), 200
    
@auth_bp.route("/staff-test", methods=["GET"])
@role_required("Trek Staff")
def staff_test():
    return jsonify({
        "message": "Welcome Trek Staff! Access granted."
    }), 200
    
    
    
    
    
    
    
    
@auth_bp.route("/profile", methods=["GET"])
@jwt_required()
def profile():


    user_id = get_jwt_identity()


    user = User.query.get(user_id)

    if not user:
        return jsonify({"message": "User not found"}), 404


    return jsonify({
        "user_id": user.user_id,
        "username": user.username,
        "name": user.user_name,
        "email": user.user_email,
        "phone": user.user_phone,
        "role": user.role
    }), 200













@auth_bp.route("/create-staff", methods=["POST"])
@role_required("Admin")
def create_staff():

    data = request.get_json()

    username = data.get("username")
    name = data.get("user_name")
    email = data.get("user_email")
    password = data.get("password")
    phone = data.get("user_phone")
    age = data.get('age')
    gender = data.get('gender')


    if not username or not name or not email or not password:
        return jsonify({"message": "Fill all required fields"}), 400

   
    if User.query.filter_by(username=username).first():
        return jsonify({"message": "Username already exists"}), 409

 
    if User.query.filter_by(user_email=email).first():
        return jsonify({"message": "Email already exists"}), 409


    new_user = User(
        username=username,
        user_name=name,
        user_email=email,
        user_password=generate_password_hash(password),
        user_phone=phone,
        age=age,
        gender=gender,
        role="Trek Staff"
    )

    db.session.add(new_user)
    db.session.flush()


    new_staff = Staff_Profile(
        user_id=new_user.user_id,
        is_approved=True
    )

    db.session.add(new_staff)
    db.session.commit()

    return jsonify({
        "message": "Staff account created successfully"
    }), 201
