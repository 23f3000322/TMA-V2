
from celery_app import celery
from datetime import datetime, timedelta
from flask_mail import Message
from app import app, mail
from models import User, Trek, Booking
import csv
import os

@celery.task
def test_celery_task():
    return "Celery worker is working successfully!"

@celery.task
def send_daily_reminders():

    with app.app_context():

        tomorrow = datetime.now().date() + timedelta(days=1)

        upcoming_treks = Trek.query.filter(
            Trek.start_date >= datetime.combine(tomorrow, datetime.min.time()),
            Trek.start_date < datetime.combine(tomorrow + timedelta(days=1), datetime.min.time()),
            Trek.status == "Open"
        ).all()

        for trek in upcoming_treks:

            bookings = Booking.query.filter_by(
                trek_id=trek.trek_id,
                booking_status="Booked"
            ).all()

            for booking in bookings:

                user = User.query.get(booking.user_id)

                if user:
                    msg = Message(
                        subject="Reminder: Your Trek is Tomorrow!",
                        recipients=[user.user_email],
                        body=f"""
Hello {user.user_name},

This is a reminder that your trek is scheduled for tomorrow.

Trek: {trek.trek_name}
Location: {trek.location}
Start Date: {trek.start_date.strftime('%d-%m-%Y')}

Get ready for your adventure!

Trekking Management Application
"""
                    )

                    mail.send(msg)

        return f"Daily reminders processed for {len(upcoming_treks)} treks."
    
    


from collections import Counter


@celery.task
def generate_monthly_report():

    with app.app_context():

        today = datetime.now().date()

        # Find the previous month's date range
        first_day_this_month = today.replace(day=1)
        last_day_previous_month = first_day_this_month - timedelta(days=1)
        first_day_previous_month = last_day_previous_month.replace(day=1)

        start_date = datetime.combine(
            first_day_previous_month, datetime.min.time()
        )
        end_date = datetime.combine(
            first_day_this_month, datetime.min.time()
        )

        # Find completed treks conducted during the previous month
        treks = Trek.query.filter(
            Trek.status == "Completed",
            Trek.start_date >= start_date,
            Trek.start_date < end_date
        ).all()

        trek_ids = [trek.trek_id for trek in treks]

        # Find completed bookings for these treks
        bookings = Booking.query.filter(
            Booking.trek_id.in_(trek_ids),
            Booking.booking_status == "Completed"
        ).all() if trek_ids else []

        total_participants = len(set(b.user_id for b in bookings))

        # Count participants per trek to identify popular treks
        trek_counts = Counter(b.trek_id for b in bookings)

        popular_treks = []

        for trek in treks:
            count = trek_counts.get(trek.trek_id, 0)
            if count > 0:
                popular_treks.append(
                    (trek.trek_name, count)
                )

        popular_treks.sort(key=lambda x: x[1], reverse=True)

        # Find Admin
        admin = User.query.filter_by(role="Admin").first()

        if not admin:
            return "Admin account not found."

        # Create HTML report
        popular_html = "".join(
            f"<li>{name} - {count} participants</li>"
            for name, count in popular_treks
        )

        if not popular_html:
            popular_html = "<li>No participant data available.</li>"

        report_html = f"""
        <h2>Monthly Trekking Activity Report</h2>
        <p>Report Month: {last_day_previous_month.strftime('%B %Y')}</p>

        <h3>Summary</h3>
        <p>Total Treks Conducted: {len(treks)}</p>
        <p>Total Participants: {total_participants}</p>

        <h3>Popular Treks</h3>
        <ul>{popular_html}</ul>

        <p>Trekking Management Application V2</p>
        """

        msg = Message(
            subject="Monthly Trekking Activity Report",
            recipients=[admin.user_email],
            html=report_html
        )

        mail.send(msg)

        return "Monthly report generated and emailed to Admin."
    
    
    
@celery.task
def export_trekking_history(user_id):

    with app.app_context():

        user = User.query.filter_by(
            user_id=user_id,
            role="Trekker"
        ).first()

        if not user:
            return "User not found."

        os.makedirs("exports", exist_ok=True)

        file_path = os.path.join(
            "exports",
            f"trekking_history_{user_id}.csv"
        )

        bookings = Booking.query.filter_by(
            user_id=user_id
        ).all()

        with open(file_path, "w", newline="", encoding="utf-8") as file:

            writer = csv.writer(file)

            writer.writerow([
                "User ID",
                "Trek Name",
                "Location",
                "Booking Status",
                "Start Date",
                "End Date"
            ])

            for booking in bookings:

                writer.writerow([
                    user.user_id,
                    booking.trek.trek_name,
                    booking.trek.location,
                    booking.booking_status,
                    booking.trek.start_date.strftime("%d-%m-%Y"),
                    booking.trek.end_date.strftime("%d-%m-%Y")
                ])

        msg = Message(
            subject="Your Trekking History Export is Ready",
            recipients=[user.user_email],
            body="Your trekking history CSV export has been generated successfully. Please find the attached file.",
        )

        with open(file_path, "rb") as file:
            msg.attach(
                os.path.basename(file_path),
                "text/csv",
                file.read()
            )

        mail.send(msg)

        return "CSV generated and notification email sent successfully."


