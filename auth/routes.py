
from flask import Blueprint, request, jsonify
from models import db, User, Staff_Profile , Trek , Booking
from werkzeug.security import generate_password_hash
from werkzeug.security import check_password_hash
from flask_jwt_extended import create_access_token
from auth.permissions import role_required
from flask_jwt_extended import get_jwt_identity, jwt_required
from datetime import datetime
from flask import current_app

auth_bp = Blueprint("auth", __name__)

def clear_trek_cache():
    from flask import current_app
    cache = next(iter(current_app.extensions["cache"].values()))
    cache.delete("open_treks")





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
    
    
    
    
    
    
@auth_bp.route("/admin/dashboard-stats", methods=["GET"])
@role_required("Admin")
def dashboard_stats():
    total_treks = Trek.query.count()
    total_users = User.query.filter_by(role="Trekker").count()
    total_staff = User.query.filter_by(role="Trek Staff").count()
    total_bookings = Booking.query.count()

    return jsonify({
        "total_treks": total_treks,
        "total_users": total_users,
        "total_staff": total_staff,
        "total_bookings": total_bookings
    }), 200







@auth_bp.route("/admin/treks", methods=["POST"])
@role_required("Admin")
def create_trek():

    data = request.get_json()

    trek_name = data.get("trek_name")
    location = data.get("location")
    difficulty = data.get("difficulty")
    description = data.get("trek_description")

    if not trek_name or not location or not difficulty or not description:
        return jsonify({"message": "Please fill all required fields"}), 400

    try:
        duration = int(data.get("duration"))
        slots = int(data.get("available_slots"))
        start_date = datetime.fromisoformat(data.get("start_date"))
        end_date = datetime.fromisoformat(data.get("end_date"))
    except (TypeError, ValueError):
        return jsonify({"message": "Invalid duration, slots or date"}), 400

    if duration <= 0 or slots <= 0 or start_date >= end_date:
        return jsonify({"message": "Please enter valid trek details"}), 400

    new_trek = Trek(
        trek_name=trek_name,
        location=location,
        difficulty=difficulty,
        duration=duration,
        available_slots=slots,
        trek_description=description,
        start_date=start_date,
        end_date=end_date
    )

    db.session.add(new_trek)
    db.session.commit()

    return jsonify({
        "message": "Trek created successfully",
        "trek_id": new_trek.trek_id
    }), 201







@auth_bp.route("/admin/treks/<int:trek_id>", methods=["PUT"])
@role_required("Admin")
def update_trek(trek_id):

    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({"message": "Trek not found"}), 404
    data = request.get_json()

    if "trek_name" in data:
        trek.trek_name = data["trek_name"]
    if "location" in data:
        trek.location = data["location"]
    if "difficulty" in data:
        trek.difficulty = data["difficulty"]
    if "duration" in data:
        trek.duration = int(data["duration"])
    if "available_slots" in data:
        trek.available_slots = int(data["available_slots"])
    if "trek_description" in data:
        trek.trek_description = data["trek_description"]
    if "start_date" in data:
        trek.start_date = datetime.fromisoformat(data["start_date"])
    if "end_date" in data:
        trek.end_date = datetime.fromisoformat(data["end_date"])
    
    if "status" in data:
        status = data["status"]

        if status not in ["Pending", "Approved", "Open", "Closed", "Completed"]:
            return jsonify({"message": "Invalid trek status"}), 400

        trek.status = status

        if status == "Completed":
            Booking.query.filter_by(
                trek_id=trek_id,
                booking_status="Booked"
            ).update(
                {"booking_status": "Completed"},
                synchronize_session=False
            )

    db.session.commit()
    clear_trek_cache()
    return jsonify({"message": "Trek updated successfully"}), 200







@auth_bp.route("/admin/treks/<int:trek_id>", methods=["DELETE"])
@role_required("Admin")
def delete_trek(trek_id):

    trek = Trek.query.get(trek_id)

    if not trek:
        return jsonify({"message": "Trek not found"}), 404

    if trek.bookings:
        trek.status = "Closed"
        db.session.commit()

        return jsonify({
            "message": "Trek has bookings, so it was closed instead of deleted"
        }), 200

    db.session.delete(trek)
    db.session.commit()
    clear_trek_cache()

    return jsonify({"message": "Trek deleted successfully"}), 200






@auth_bp.route("/admin/treks", methods=["GET"])
@role_required("Admin")
def get_all_treks():

    treks = Trek.query.all()

    trek_list = []

    for trek in treks:
        trek_list.append({
            "trek_id": trek.trek_id,
            "trek_name": trek.trek_name,
            "trek_description": trek.trek_description,
            "location": trek.location,
            "difficulty": trek.difficulty,
            "duration": trek.duration,
            "available_slots": trek.available_slots,
            "staff_id": trek.staff_id,
            "status": trek.status,
            "start_date": trek.start_date.isoformat(),
            "end_date": trek.end_date.isoformat()
        })

    return jsonify(trek_list), 200







@auth_bp.route("/admin/assign-staff/<int:trek_id>", methods=["PUT"])
@role_required("Admin")
def assign_staff(trek_id):

    trek = Trek.query.get(trek_id)

    if not trek:
        return jsonify({"message": "Trek not found"}), 404

    data = request.get_json()
    staff_id = data.get("staff_id")

    staff = User.query.filter_by(
        user_id=staff_id,
        role="Trek Staff",
        status="active"
    ).first()

    if not staff:
        return jsonify({"message": "Invalid staff ID"}), 404

    trek.staff_id = staff.user_id
    db.session.commit()

    return jsonify({
        "message": "Staff assigned successfully"
    }), 200







@auth_bp.route("/admin/staff", methods=["GET"])
@role_required("Admin")
def get_all_staff():

    staff = User.query.filter_by(
        role="Trek Staff"
    ).all()

    staff_list = []

    for member in staff:
        staff_list.append({
            "user_id": member.user_id,
            "username": member.username,
            "name": member.user_name,
            "email": member.user_email,
            "phone": member.user_phone,
            "status": member.status
        })

    return jsonify(staff_list), 200






@auth_bp.route("/admin/users", methods=["GET"])
@role_required("Admin")
def get_all_users():

    users = User.query.filter(User.role != "Admin").all()

    user_list = []

    for user in users:
        user_list.append({
            "user_id": user.user_id,
            "username": user.username,
            "name": user.user_name,
            "email": user.user_email,
            "phone": user.user_phone,
            "role": user.role,
            "status": user.status
        })

    return jsonify(user_list), 200







@auth_bp.route("/admin/users/<int:user_id>/status", methods=["PUT"])
@role_required("Admin")
def update_user_status(user_id):

    user = User.query.get(user_id)

    if not user or user.role == "Admin":
        return jsonify({"message": "User not found"}), 404

    data = request.get_json()
    status = data.get("status")

    if status not in ["active", "inactive", "blacklisted"]:
        return jsonify({"message": "Invalid status"}), 400

    user.status = status
    db.session.commit()

    return jsonify({
        "message": "User status updated successfully"
    }), 200







@auth_bp.route("/admin/bookings", methods=["GET"])
@role_required("Admin")
def get_all_bookings():

    bookings = Booking.query.all()

    booking_list = []

    for booking in bookings:
        booking_list.append({
            "booking_id": booking.booking_id,
            "user_id": booking.user_id,
            "trek_id": booking.trek_id,
            "username": booking.user.username,
            "trek_name": booking.trek.trek_name,
            "booking_date": booking.booking_date.isoformat(),
            "booking_status": booking.booking_status,
            "payment_status": booking.payment_status
        })

    return jsonify(booking_list), 200








@auth_bp.route("/admin/search", methods=["GET"])
@role_required("Admin")
def admin_search():

    query = request.args.get("q", "").strip()

    if not query:
        return jsonify({"message": "Enter a search value"}), 400

    treks = Trek.query.filter(
        Trek.trek_name.ilike(f"%{query}%")
    ).all()

    users = User.query.filter(
        User.role == "Trekker",
        User.user_name.ilike(f"%{query}%")
    ).all()

    staff = User.query.filter(
        User.role == "Trek Staff",
        User.user_name.ilike(f"%{query}%")
    ).all()

    if query.isdigit():
        trek_by_id = Trek.query.get(int(query))
        user_by_id = User.query.get(int(query))

        if trek_by_id and trek_by_id not in treks:
            treks.append(trek_by_id)

        if user_by_id:
            if user_by_id.role == "Trekker" and user_by_id not in users:
                users.append(user_by_id)

            if user_by_id.role == "Trek Staff" and user_by_id not in staff:
                staff.append(user_by_id)

    return jsonify({
        "treks": [
            {"trek_id": t.trek_id, "trek_name": t.trek_name}
            for t in treks
        ],
        "users": [
            {"user_id": u.user_id, "name": u.user_name}
            for u in users
        ],
        "staff": [
            {"user_id": s.user_id, "name": s.user_name}
            for s in staff
        ]
    }), 200




# staff dshbord

@auth_bp.route("/staff/treks", methods=["GET"])
@role_required("Trek Staff")
def get_assigned_treks():

    staff_id = int(get_jwt_identity())

    treks = Trek.query.filter_by(staff_id=staff_id).all()

    trek_list = []

    for trek in treks:

        registered_trekkers = Booking.query.filter_by(
            trek_id=trek.trek_id,
            booking_status="Booked"
        ).count()

        trek_list.append({
            "trek_id": trek.trek_id,
            "trek_name": trek.trek_name,
            "location": trek.location,
            "difficulty": trek.difficulty,
            "duration": trek.duration,
            "available_slots": trek.available_slots,
            "status": trek.status,
            "start_date": trek.start_date.isoformat(),
            "end_date": trek.end_date.isoformat(),
            "registered_trekkers": registered_trekkers,
            "progress_status": trek.progress_status,
        })

    return jsonify(trek_list), 200




@auth_bp.route("/staff/treks/<int:trek_id>/slots", methods=["PUT"])
@role_required("Trek Staff")
def update_trek_slots(trek_id):

    staff_id = int(get_jwt_identity())

    trek = Trek.query.filter_by(
        trek_id=trek_id,
        staff_id=staff_id
    ).first()

    if not trek:
        return jsonify({"message": "Trek not found or not assigned to you"}), 404

    data = request.get_json()

    try:
        slots = int(data.get("available_slots"))
    except (TypeError, ValueError):
        return jsonify({"message": "Enter a valid number of slots"}), 400

    if slots < 0:
        return jsonify({"message": "Slots cannot be negative"}), 400

    trek.available_slots = slots
    db.session.commit()
    clear_trek_cache()

    return jsonify({
        "message": "Available slots updated successfully",
        "available_slots": trek.available_slots
    }), 200



@auth_bp.route("/staff/treks/<int:trek_id>/status", methods=["PUT"])
@role_required("Trek Staff")
def update_trek_status(trek_id):

    staff_id = int(get_jwt_identity())

    trek = Trek.query.filter_by(
        trek_id=trek_id,
        staff_id=staff_id
    ).first()

    if not trek:
        return jsonify({"message": "Trek not found or not assigned to you"}), 404

    data = request.get_json()
    status = data.get("status")

    if status not in ["Open", "Closed"]:
        return jsonify({"message": "Status must be Open or Closed"}), 400

    trek.status = status
    db.session.commit()
    clear_trek_cache()

    return jsonify({
        "message": "Trek status updated successfully",
        "status": trek.status
    }), 200



@auth_bp.route("/staff/treks/<int:trek_id>/participants", methods=["GET"])
@role_required("Trek Staff")
def get_trek_participants(trek_id):

    staff_id = int(get_jwt_identity())

    trek = Trek.query.filter_by(
        trek_id=trek_id,
        staff_id=staff_id
    ).first()

    if not trek:
        return jsonify({"message": "Trek not found or not assigned to you"}), 404

    bookings = Booking.query.filter_by(
        trek_id=trek_id,
        booking_status="Booked"
    ).all()

    participant_list = []

    for booking in bookings:
        participant_list.append({
            "user_id": booking.user.user_id,
            "name": booking.user.user_name,
            "email": booking.user.user_email,
            "booking_date": booking.booking_date.isoformat(),
            "booking_status": booking.booking_status
        })

    return jsonify(participant_list), 200




@auth_bp.route("/staff/treks/<int:trek_id>/progress", methods=["PUT"])
@role_required("Trek Staff")
def update_trek_progress(trek_id):

    staff_id = int(get_jwt_identity())

    trek = Trek.query.filter_by(
        trek_id=trek_id,
        staff_id=staff_id
    ).first()

    if not trek:
        return jsonify({"message": "Trek not found or not assigned to you"}), 404

    data = request.get_json()
    progress = data.get("progress_status")

    if progress not in ["Not Started", "Started", "Ongoing", "Completed"]:
        return jsonify({"message": "Invalid trek progress status"}), 400

    if trek.status == "Completed" and progress != "Completed":
        return jsonify({"message": "Completed trek cannot be reopened"}), 400

    trek.progress_status = progress
    completed_bookings = 0

    if progress == "Completed":
        trek.status = "Completed"

        completed_bookings = Booking.query.filter_by(
            trek_id=trek_id,
            booking_status="Booked"
        ).update(
            {"booking_status": "Completed"},
            synchronize_session=False
        )

    db.session.commit()
    clear_trek_cache()

    return jsonify({
        "message": "Trek progress updated successfully",
        "progress_status": trek.progress_status,
        "trek_status": trek.status,
        "completed_bookings": completed_bookings
    }), 200





# user dshbrd

@auth_bp.route("/trekker/profile", methods=["GET"])
@role_required("Trekker")
def get_trekker_profile():

    user_id = int(get_jwt_identity())

    user = User.query.filter_by(
        user_id=user_id,
        role="Trekker"
    ).first()

    if not user:
        return jsonify({"message": "Trekker not found"}), 404

    return jsonify({
        "user_id": user.user_id,
        "username": user.username,
        "name": user.user_name,
        "email": user.user_email,
        "phone": user.user_phone,
        "age": user.age,
        "gender": user.gender,
        "role": user.role
    }), 200




@auth_bp.route("/trekker/profile", methods=["PUT"])
@role_required("Trekker")
def update_trekker_profile():

    user_id = int(get_jwt_identity())

    user = User.query.filter_by(
        user_id=user_id,
        role="Trekker"
    ).first()

    if not user:
        return jsonify({"message": "Trekker not found"}), 404

    data = request.get_json()

    if not data:
        return jsonify({"message": "Enter profile details"}), 400

    name = data.get("name")
    email = data.get("email")
    phone = data.get("phone")
    age = data.get("age")
    gender = data.get("gender")

    if name is not None:
        if not name.strip():
            return jsonify({"message": "Name cannot be empty"}), 400
        user.user_name = name.strip()

    if email is not None:
        if not email.strip():
            return jsonify({"message": "Email cannot be empty"}), 400

        existing_email = User.query.filter(
            User.user_email == email.strip(),
            User.user_id != user_id
        ).first()

        if existing_email:
            return jsonify({"message": "Email already exists"}), 409

        user.user_email = email.strip()

    if phone is not None:
        if not phone.strip():
            return jsonify({"message": "Phone cannot be empty"}), 400

        existing_phone = User.query.filter(
            User.user_phone == phone.strip(),
            User.user_id != user_id
        ).first()

        if existing_phone:
            return jsonify({"message": "Phone already exists"}), 409

        user.user_phone = phone.strip()

    if age is not None:
        try:
            age = int(age)
        except (TypeError, ValueError):
            return jsonify({"message": "Enter a valid age"}), 400

        if age <= 0:
            return jsonify({"message": "Age must be positive"}), 400

        user.age = age

    if gender is not None:
        user.gender = gender

    db.session.commit()

    return jsonify({
        "message": "Profile updated successfully",
        "user_id": user.user_id,
        "username": user.username,
        "name": user.user_name,
        "email": user.user_email,
        "phone": user.user_phone,
        "age": user.age,
        "gender": user.gender,
        "role": user.role
    }), 200




@auth_bp.route("/trekker/treks", methods=["GET"])
@role_required("Trekker")
def get_available_treks():

    cache = next(iter(current_app.extensions["cache"].values()))

    trek_list = cache.get("open_treks")

    if trek_list is None:

        treks = Trek.query.filter_by(status="Open").all()

        trek_list = []

        for trek in treks:
            trek_list.append({
                "trek_id": trek.trek_id,
                "trek_name": trek.trek_name,
                "location": trek.location,
                "difficulty": trek.difficulty,
                "duration": trek.duration,
                "available_slots": trek.available_slots,
                "trek_description": trek.trek_description,
                "start_date": trek.start_date.isoformat(),
                "end_date": trek.end_date.isoformat(),
                "progress_status": trek.progress_status
            })

        cache.set("open_treks", trek_list, timeout=60)

    return jsonify(trek_list), 200





@auth_bp.route("/trekker/search", methods=["GET"])
@role_required("Trekker")
def search_treks():

    query = request.args.get("q", "").strip()
    difficulty = request.args.get("difficulty", "").strip()
    location = request.args.get("location", "").strip()
    duration = request.args.get("duration", "").strip()

    treks = Trek.query.filter_by(status="Open")

    if query:
        treks = treks.filter(
            Trek.trek_name.ilike("%" + query + "%")
        )

    if difficulty:
        treks = treks.filter(
            Trek.difficulty.ilike(difficulty)
        )

    if location:
        treks = treks.filter(
            Trek.location.ilike("%" + location + "%")
        )

    if duration:
        try:
            duration = int(duration)
            if duration <= 0:
                return jsonify({"message": "Duration must be positive"}), 400
        except ValueError:
            return jsonify({"message": "Invalid duration"}), 400

        treks = treks.filter(Trek.duration == duration)

    trek_list = []

    for trek in treks.all():
        trek_list.append({
            "trek_id": trek.trek_id,
            "trek_name": trek.trek_name,
            "location": trek.location,
            "difficulty": trek.difficulty,
            "duration": trek.duration,
            "available_slots": trek.available_slots,
            "trek_description": trek.trek_description,
            "start_date": trek.start_date.isoformat(),
            "end_date": trek.end_date.isoformat(),
            "progress_status": trek.progress_status
        })

    return jsonify(trek_list), 200




@auth_bp.route("/trekker/book/<int:trek_id>", methods=["POST"])
@role_required("Trekker")
def book_trek(trek_id):

    user_id = int(get_jwt_identity())

    trek = Trek.query.get(trek_id)

    if not trek:
        return jsonify({"message": "Trek not found"}), 404

    if trek.status != "Open":
        return jsonify({"message": "This trek is not open for booking"}), 400

    existing_booking = Booking.query.filter_by(
        user_id=user_id,
        trek_id=trek_id,
        booking_status="Booked"
    ).first()

    if existing_booking:
        return jsonify({"message": "You have already booked this trek"}), 409

    updated = Trek.query.filter(
        Trek.trek_id == trek_id,
        Trek.status == "Open",
        Trek.available_slots > 0
    ).update(
        {Trek.available_slots: Trek.available_slots - 1},
        synchronize_session=False
    )

    if updated == 0:
        db.session.rollback()
        return jsonify({"message": "No available slots"}), 400

    new_booking = Booking(
        user_id=user_id,
        trek_id=trek_id,
        booking_status="Booked"
    )

    db.session.add(new_booking)
    db.session.commit()

    return jsonify({
        "message": "Trek booked successfully",
        "booking_id": new_booking.booking_id,
        "trek_id": trek_id,
        "trek_name": trek.trek_name,
        "booking_status": new_booking.booking_status,
        "available_slots": trek.available_slots - 1
    }), 201




@auth_bp.route("/trekker/bookings", methods=["GET"])
@role_required("Trekker")
def get_trekker_bookings():

    user_id = int(get_jwt_identity())

    bookings = Booking.query.filter_by(
        user_id=user_id
    ).order_by(Booking.booking_date.desc()).all()

    booking_list = []

    for booking in bookings:
        booking_list.append({
            "booking_id": booking.booking_id,
            "trek_id": booking.trek_id,
            "trek_name": booking.trek.trek_name,
            "location": booking.trek.location,
            "difficulty": booking.trek.difficulty,
            "duration": booking.trek.duration,
            "start_date": booking.trek.start_date.isoformat(),
            "end_date": booking.trek.end_date.isoformat(),
            "booking_date": booking.booking_date.isoformat(),
            "booking_status": booking.booking_status,
            "trek_status": booking.trek.status,
            "progress_status": booking.trek.progress_status
        })

    return jsonify(booking_list), 200



@auth_bp.route("/trekker/bookings/<int:booking_id>/cancel", methods=["PUT"])
@role_required("Trekker")
def cancel_trek_booking(booking_id):

    user_id = int(get_jwt_identity())

    booking = Booking.query.filter_by(
        booking_id=booking_id,
        user_id=user_id
    ).first()

    if not booking:
        return jsonify({"message": "Booking not found"}), 404

    if booking.booking_status != "Booked":
        return jsonify({"message": "Booking is already cancelled or completed"}), 400

    trek = Trek.query.get(booking.trek_id)

    if not trek:
        return jsonify({"message": "Trek not found"}), 404

    booking.booking_status = "Cancelled"
    trek.available_slots += 1

    db.session.commit()

    return jsonify({
        "message": "Booking cancelled successfully",
        "booking_id": booking.booking_id,
        "booking_status": booking.booking_status,
        "available_slots": trek.available_slots
    }), 200

## csv implememted here

@auth_bp.route("/trekker/export-history", methods=["POST"])
@role_required("Trekker")
def request_trekking_history_export():

    user_id = int(get_jwt_identity())

    from tasks import export_trekking_history

    task = export_trekking_history.delay(user_id)

    return jsonify({
        "message": "Your trekking history export has been submitted. You will receive an email when it is ready.",
        "task_id": task.id
    }), 202
