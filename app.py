import streamlit as st
from streamlit_option_menu import option_menu
import pandas as pd
import sqlite3
import smtplib
import plotly.express as px
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from datetime import datetime

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Email Automation Dashboard",
    page_icon="📧",
    layout="wide"
)

# ---------------- DATABASE ----------------

conn = sqlite3.connect("emails.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS emails (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    recipient TEXT,
    subject TEXT,
    message TEXT,
    status TEXT,
    date TEXT
)
""")

conn.commit()

# ---------------- SIDEBAR ----------------

with st.sidebar:

    selected = option_menu(
        "Email Automation",
        ["Dashboard", "Send Email", "Analytics", "Database"],
        icons=["speedometer2", "envelope", "bar-chart", "database"],
        menu_icon="cast",
        default_index=0,
    )

# ---------------- DASHBOARD ----------------

if selected == "Dashboard":

    st.title("📧 Email Automation Dashboard")

    total_emails = cursor.execute(
        "SELECT COUNT(*) FROM emails"
    ).fetchone()[0]

    success_emails = cursor.execute(
        "SELECT COUNT(*) FROM emails WHERE status='Sent'"
    ).fetchone()[0]

    failed_emails = cursor.execute(
        "SELECT COUNT(*) FROM emails WHERE status='Failed'"
    ).fetchone()[0]

    success_rate = 0

    if total_emails > 0:
        success_rate = round(
            (success_emails / total_emails) * 100,
            2
        )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Emails Sent", total_emails)

    with col2:
        st.metric("Successful", success_emails)

    with col3:
        st.metric("Success Rate", f"{success_rate}%")

    st.subheader("Recent Emails")

    df = pd.read_sql_query(
        "SELECT * FROM emails ORDER BY id DESC",
        conn
    )

    st.dataframe(df, use_container_width=True)

# ---------------- SEND EMAIL ----------------

elif selected == "Send Email":

    st.title("✉ Send Email")

    sender_email = st.text_input(
        "Your Gmail"
    )

    app_password = st.text_input(
        "App Password",
        type="password"
    )

    recipients = st.text_area(
        "Recipients (comma separated)"
    )

    subject = st.text_input("Subject")

    message = st.text_area("Message")

    uploaded_file = st.file_uploader(
        "Attach File"
    )

    # AI Email Generator

    if st.button("Generate AI Email"):

        ai_message = f"""
Hello,

This is a professional automated email regarding:
{subject}

Thank you.
"""

        st.session_state["ai_message"] = ai_message

    if "ai_message" in st.session_state:
        message = st.text_area(
            "AI Generated Message",
            value=st.session_state["ai_message"],
            height=200
        )

    # Schedule

    schedule_date = st.date_input(
        "Schedule Date"
    )

    schedule_time = st.time_input(
    "   Schedule Time",
    step=60
)
    if st.button("Send Email"):

        recipient_list = recipients.split(",")

        for recipient in recipient_list:

            recipient = recipient.strip()

            try:

                msg = MIMEMultipart()

                msg["Subject"] = subject
                msg["From"] = sender_email
                msg["To"] = recipient

                msg.attach(
                    MIMEText(message, "plain")
                )

                # Attachment

                if uploaded_file is not None:

                    attachment = MIMEApplication(
                        uploaded_file.read(),
                        Name=uploaded_file.name
                    )

                    attachment[
                        "Content-Disposition"
                    ] = f'attachment; filename="{uploaded_file.name}"'

                    msg.attach(attachment)

                server = smtplib.SMTP(
                    "smtp.gmail.com",
                    587
                )

                server.starttls()

                server.login(
                    sender_email,
                    app_password
                )

                server.sendmail(
                    sender_email,
                    recipient,
                    msg.as_string()
                )

                server.quit()

                cursor.execute("""
                INSERT INTO emails (
                    recipient,
                    subject,
                    message,
                    status,
                    date
                )
                VALUES (?, ?, ?, ?, ?)
                """, (
                    recipient,
                    subject,
                    message,
                    "Sent",
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                ))

                conn.commit()

                st.success(
                    f"Email sent to {recipient} ✅"
                )

            except Exception as e:

                cursor.execute("""
                INSERT INTO emails (
                    recipient,
                    subject,
                    message,
                    status,
                    date
                )
                VALUES (?, ?, ?, ?, ?)
                """, (
                    recipient,
                    subject,
                    message,
                    "Failed",
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                ))

                conn.commit()

                st.error(
                    f"Failed for {recipient}: {e}"
                )

# ---------------- ANALYTICS ----------------

elif selected == "Analytics":

    st.title("📊 Email Analytics")

    df = pd.read_sql_query(
        "SELECT * FROM emails",
        conn
    )

    if len(df) > 0:

        status_count = (
            df["status"]
            .value_counts()
            .reset_index()
        )

        status_count.columns = [
            "Status",
            "Count"
        ]

        fig = px.pie(
            status_count,
            names="Status",
            values="Count",
            title="Email Status Distribution"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.info("No email data available.")

# ---------------- DATABASE ----------------

elif selected == "Database":

    st.title("🗄 Email Database")

    df = pd.read_sql_query(
        "SELECT * FROM emails",
        conn
    )

    st.dataframe(
        df,
        use_container_width=True
    )

    csv = df.to_csv(index=False)

    st.download_button(
        "Download CSV",
        csv,
        "emails.csv",
        "text/csv"
    )