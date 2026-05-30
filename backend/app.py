import time,threading
from flask import Flask, render_template, Response, jsonify, session, request, redirect
from flask import session
import live_detection
import sensor_fetcher
from email_alert import send_alert
import os, cv2, time
import status
from logger import get_person_logs, get_sensor_logs

app = Flask(__name__, template_folder="../templates", static_folder="../static")
app.secret_key = "iot_security_secret"

# ---------- LOGIN ----------
@app.route("/")
def login():
    return render_template("login.html")

from flask import session

@app.route("/login", methods=["POST"])
def do_login():
    email = request.form["email"]

    status.admin_email = email   # 🔥 THIS IS THE KEY
    session["admin_email"] = email

    print("👤 ADMIN EMAIL SET:", email)
    return redirect("/home")

# ---------- HOME ----------
@app.route("/home")
def home():
    return render_template("home.html")

# ---------- ROOM ----------
@app.route("/room/<int:room_id>")
def room(room_id):
    live_detection.set_room(room_id)
    return render_template("room.html", room_id=room_id)

# ---------- ADMIN ----------
@app.route("/admin")
def admin():
    return render_template("admin.html", email=session.get("admin_email"))

@app.route("/admin/person_logs")
def person_logs():
    logs = get_person_logs()
    logs.reverse()   # newest first
    return render_template("person_logs.html", logs=logs)

@app.route("/admin/sensor_logs")
def sensor_logs():
    logs = get_sensor_logs()
    logs.reverse()
    return render_template("sensor_logs.html", logs=logs)

# ---------- VIDEO STREAM ----------
def generate_frames():
    while True:
        frame = live_detection.get_stream_frame()
        if frame is None:
            continue
        _, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" +
               buf.tobytes() + b"\r\n")
        time.sleep(0.03)

@app.route("/video")
def video():
    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )

# ---------- STATUS API ----------
@app.route("/status")
def get_status():
    data = {
        "heading": status.current_heading,
        "color": status.current_color,
        **status.current_details,
        "gas_heading": status.gas_heading,
        "gas_color": status.gas_color,
        "gas_value": status.gas_value
    }

    now = time.time()

    # -------- PERSON EMAIL --------
    if status.current_heading in ["UNSAFE","VIOLATION"]:
        if status.admin_email and now - status.last_human_email_time > status.EMAIL_COOLDOWN:
            status.last_human_email_time = now
            send_alert(
                to=status.admin_email,
                subject="🚨 HUMAN SECURITY ALERT",
                message=f"""
Room: {status.ROOM_MAP.get(live_detection.ROOM_ID)}
Person: {status.current_details['person_type']}
Status: {status.current_heading}
Time: {time.ctime()}
""",
                image_path=status.last_snapshot
            )

    # -------- GAS EMAIL --------
    if status.gas_heading == "UNSAFE":
        if status.admin_email and now - status.last_gas_email_time > status.EMAIL_COOLDOWN:
            status.last_gas_email_time = now
            send_alert(
                to=status.admin_email,
                subject="🔥 GAS ALERT",
                message=f"""
Gas Unsafe Detected
Room: {status.ROOM_MAP.get(live_detection.ROOM_ID)}
Value: {status.gas_value}
Time: {time.ctime()}
""",
                image_path=None
            )

    return jsonify(data)


# ---------- START SENSOR THREAD ----------
threading.Thread(
    target=sensor_fetcher.sensor_loop,
    daemon=True
).start()

if __name__ == "__main__":
    app.run(debug=True)
