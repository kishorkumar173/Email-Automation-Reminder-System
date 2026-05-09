import time
import pandas as pd

from apscheduler.schedulers.background import BackgroundScheduler

from src.email_sender import send_email
from src.template_manager import load_template
from src.report_generator import generate_report
from src.utils import get_current_time


results = []


def process_emails():

    print("\nProcessing Started...")
    print(f"Time: {get_current_time()}")

    contacts_df = pd.read_csv("data/contacts.csv")

    reminders_df = pd.read_csv("data/reminders.csv")

    template = load_template(
        "templates/reminder_template.html"
    )

    reminder_subject = reminders_df.iloc[0]["subject"]

    reminder_message = reminders_df.iloc[0]["message"]

    for _, row in contacts_df.iterrows():

        name = row["name"]

        email = row["email"]

        personalized_message = template.render(
            name=name,
            message=reminder_message
        )

        status = send_email(
            email,
            reminder_subject,
            personalized_message
        )

        results.append({
            "name": name,
            "email": email,
            "subject": reminder_subject,
            "status": status,
            "time": get_current_time()
        })

    generate_report(results)

    print("Processing Completed.\n")


def start_scheduler():

    scheduler = BackgroundScheduler()

    scheduler.add_job(
        process_emails,
        trigger='interval',
        minutes=1
    )

    scheduler.start()

    print("Scheduler Started...")
    print("Emails will process every 1 minute.")

    try:

        while True:
            time.sleep(5)

    except KeyboardInterrupt:

        scheduler.shutdown()

        print("\nScheduler Stopped.")