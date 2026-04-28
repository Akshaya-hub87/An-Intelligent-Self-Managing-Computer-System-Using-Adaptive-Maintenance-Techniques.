# ==========================================================
# AI-POWERED INTELLIGENT SELF-MANAGING COMPUTER SYSTEM
# FINAL SUBMISSION VERSION
# FIXED GRAPH VERSION
# ==========================================================

import tkinter as tk
from tkinter import messagebox
import psutil
import platform
import os
import shutil
import time
import threading
import smtplib
from email.mime.text import MIMEText
from datetime import datetime
from sklearn.ensemble import IsolationForest
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import pyttsx3
from reportlab.pdfgen import canvas

# ==========================================================
# EMAIL CONFIGURATION
# ==========================================================
EMAIL_ADDRESS = "akshayaproject9010@gmail.com"
EMAIL_PASSWORD = "YOUR_NEW_APP_PASSWORD"
TO_EMAIL = "akshayaproject9010@gmail.com"

# ==========================================================
# ADMIN LOGIN DETAILS
# ==========================================================
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "1234"

# ==========================================================
# LOG FILE
# ==========================================================
LOG_FILE = "system_log.txt"

# ==========================================================
# GLOBAL DATA
# ==========================================================
cpu_data = []
memory_data = []
disk_data = []
battery_data = []
battery_warning_given = False

# ==========================================================
# VOICE ENGINE SETUP
# ==========================================================
voice_engine = pyttsx3.init()
voice_engine.setProperty("rate", 150)
voice_engine.setProperty("volume", 1.0)

voices = voice_engine.getProperty("voices")
if len(voices) > 1:
    voice_engine.setProperty("voice", voices[1].id)

def voice_alert(message):
    voice_engine.say(message)
    voice_engine.runAndWait()

# ==========================================================
# LOGGING FUNCTION
# ==========================================================
def log_event(message):
    with open(LOG_FILE, "a") as file:
        file.write(f"{datetime.now()} - {message}\n")

# ==========================================================
# EMAIL ALERT FUNCTION
# ==========================================================
def send_email_alert(subject, body):
    try:
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = TO_EMAIL

        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.sendmail(EMAIL_ADDRESS, TO_EMAIL, msg.as_string())
        server.quit()

        log_event("Email alert sent successfully.")

    except Exception as e:
        messagebox.showerror("Email Error", str(e))
        log_event(f"Email Error: {str(e)}")

# ==========================================================
# TEST EMAIL
# ==========================================================
def test_email():
    send_email_alert(
        "Test Email Alert",
        "This is a test email from Intelligent Self-Managing Computer System."
    )
    messagebox.showinfo("Success", "Test email sent successfully!")
    voice_alert("Test email sent successfully")

# ==========================================================
# TEST VOICE
# ==========================================================
def test_voice():
    voice_alert("Voice system is working correctly")
    messagebox.showinfo("Voice Test", "Voice alert tested successfully")

# ==========================================================
# SYSTEM INFO
# ==========================================================
def get_system_info():
    battery = psutil.sensors_battery()

    if battery:
        battery_percent = battery.percent
        charging_status = "Charging" if battery.power_plugged else "Not Charging"
    else:
        battery_percent = "Not Available"
        charging_status = "Unknown"

    info = f"""
System: {platform.system()}
Node Name: {platform.node()}
Release: {platform.release()}
Version: {platform.version()}
Machine: {platform.machine()}
Processor: {platform.processor()}
Battery: {battery_percent}%
Charging Status: {charging_status}
"""
    messagebox.showinfo("System Information", info)
    voice_alert("System information opened")

# ==========================================================
# CLEAN TEMP FILES
# ==========================================================
def cleanup_temp_files():
    temp_path = os.getenv("TEMP") or "/tmp"

    if os.path.exists(temp_path):
        for filename in os.listdir(temp_path):
            file_path = os.path.join(temp_path, filename)
            try:
                if os.path.isfile(file_path):
                    os.remove(file_path)
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path)
            except:
                pass

        messagebox.showinfo("Cleanup", "Temporary files cleaned successfully.")
        voice_alert("Temporary files cleaned")

# ==========================================================
# PDF REPORT
# ==========================================================
def export_pdf_report():
    pdf = canvas.Canvas("System_Report.pdf")

    pdf.drawString(100, 800, "AI Self-Managing Computer System Report")
    pdf.drawString(100, 780, f"Generated: {datetime.now()}")

    cpu = psutil.cpu_percent()
    mem = psutil.virtual_memory().percent
    disk = psutil.disk_usage('/').percent

    battery = psutil.sensors_battery()
    battery_percent = battery.percent if battery else "N/A"

    pdf.drawString(100, 740, f"CPU Usage: {cpu}%")
    pdf.drawString(100, 720, f"Memory Usage: {mem}%")
    pdf.drawString(100, 700, f"Disk Usage: {disk}%")
    pdf.drawString(100, 680, f"Battery: {battery_percent}%")

    pdf.save()

    os.startfile("System_Report.pdf")
    messagebox.showinfo("PDF Export", "PDF Report Generated Successfully")
    voice_alert("PDF report generated")

# ==========================================================
# ML MODEL
# ==========================================================
model = IsolationForest(contamination=0.1, random_state=42)
training_data = np.random.rand(100, 3) * 100
model.fit(training_data)

def ml_anomaly_detection(cpu, mem, disk):
    data = np.array([[cpu, mem, disk]])
    prediction = model.predict(data)

    if prediction[0] == -1:
        send_email_alert(
            "System Anomaly Alert",
            f"Anomaly Detected!\nCPU: {cpu}%\nMemory: {mem}%\nDisk: {disk}%"
        )
        voice_alert("Warning! System anomaly detected")

# ==========================================================
# OVERHEAT SHUTDOWN
# ==========================================================
def auto_shutdown(temp):
    if temp > 80:
        send_email_alert(
            "Overheating Alert",
            f"Critical Temperature: {temp}°C"
        )
        voice_alert("Critical overheating detected")

# ==========================================================
# MONITOR SYSTEM
# ==========================================================
def monitor_system():
    global battery_warning_given

    while True:
        cpu = psutil.cpu_percent(interval=1)
        mem = psutil.virtual_memory().percent
        disk = psutil.disk_usage('/').percent

        battery = psutil.sensors_battery()
        battery_percent = battery.percent if battery else 0

        cpu_data.append(cpu)
        memory_data.append(mem)
        disk_data.append(disk)
        battery_data.append(battery_percent)

        if len(cpu_data) > 20:
            cpu_data.pop(0)
            memory_data.pop(0)
            disk_data.pop(0)
            battery_data.pop(0)

        ml_anomaly_detection(cpu, mem, disk)

        if battery:
            if battery.percent < 20 and not battery_warning_given:
                voice_alert("Warning! Battery low")
                battery_warning_given = True
            elif battery.percent >= 20:
                battery_warning_given = False

        status_label.config(
            text=f"CPU: {cpu}% | Memory: {mem}% | Disk: {disk}% | Battery: {battery_percent}%"
        )

        time.sleep(2)

# ==========================================================
# FIXED GRAPH FUNCTION
# ==========================================================
def show_graph():
    fig, ax = plt.subplots()

    def update(frame):
        ax.clear()
        ax.plot(cpu_data, label="CPU Usage")
        ax.plot(memory_data, label="Memory Usage")
        ax.plot(disk_data, label="Disk Usage")
        ax.plot(battery_data, label="Battery %")
        ax.legend()
        ax.set_title("Real-Time System Monitoring")

    ani = FuncAnimation(fig, update, interval=1000)
    plt.show()

# ==========================================================
# EXIT SYSTEM
# ==========================================================
def exit_system():
    voice_alert("System shutting down. Goodbye.")
    root.quit()

# ==========================================================
# LOGIN FUNCTION
# ==========================================================
def login():
    username = username_entry.get()
    password = password_entry.get()

    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        voice_alert("Login successful")
        login_window.destroy()
        start_main_dashboard()
    else:
        messagebox.showerror("Login Failed", "Invalid Username or Password")
        voice_alert("Login failed")

# ==========================================================
# MAIN DASHBOARD
# ==========================================================
def start_main_dashboard():
    global root, status_label

    root = tk.Tk()
    root.title("AI Self-Managing Computer System")
    root.geometry("700x600")
    root.configure(bg="black")

    voice_alert("Welcome Akshaya. Dashboard starting now.")

    title = tk.Label(root, text="Adaptive Maintenance Dashboard",
                     font=("Arial", 16, "bold"),
                     fg="white", bg="black")
    title.pack(pady=10)

    status_label = tk.Label(root,
                            text="Monitoring Started...",
                            font=("Arial", 12),
                            fg="lime",
                            bg="black")
    status_label.pack(pady=10)

    tk.Button(root, text="System Info", width=25, command=get_system_info).pack(pady=5)
    tk.Button(root, text="Cleanup Temporary Files", width=25, command=cleanup_temp_files).pack(pady=5)
    tk.Button(root, text="Show Real-Time Graph", width=25, command=show_graph).pack(pady=5)
    tk.Button(root, text="Test Email Alert", width=25, command=test_email).pack(pady=5)
    tk.Button(root, text="Test Voice Alert", width=25, command=test_voice).pack(pady=5)
    tk.Button(root, text="Export PDF Report", width=25, command=export_pdf_report).pack(pady=5)
    tk.Button(root, text="Exit", width=25, command=exit_system).pack(pady=20)

    threading.Thread(target=monitor_system, daemon=True).start()

    root.mainloop()

# ==========================================================
# LOGIN PAGE
# ==========================================================
login_window = tk.Tk()
login_window.title("Admin Login")
login_window.geometry("400x300")
login_window.configure(bg="black")

tk.Label(login_window,
         text="Admin Login",
         font=("Arial", 16, "bold"),
         fg="white",
         bg="black").pack(pady=20)

tk.Label(login_window, text="Username", fg="white", bg="black").pack()
username_entry = tk.Entry(login_window)
username_entry.pack()

tk.Label(login_window, text="Password", fg="white", bg="black").pack()
password_entry = tk.Entry(login_window, show="*")
password_entry.pack()

tk.Button(login_window,
          text="Login",
          width=20,
          command=login).pack(pady=20)

login_window.mainloop()