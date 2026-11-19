
from tasks import send_daily_reminders, generate_monthly_report

print("Starting Daily Trek Reminders...")
send_daily_reminders.delay()
print("Daily reminder task submitted!")

print("Starting Monthly Admin Report...")
generate_monthly_report.delay()
print("Monthly report task submitted!")

print("Both tasks submitted to Celery!")
