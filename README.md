# 🛡 Smart IoT Security System

A multi-layered IoT-based security surveillance system combining **computer vision**, **gas detection**, **geofencing**, and **real-time email alerts** — all managed through a live web dashboard.

![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-Web_Server-black?logo=flask)
![YOLOv8](https://img.shields.io/badge/YOLOv8-Object_Detection-orange)
![ESP32](https://img.shields.io/badge/ESP32-IoT_Hardware-red?logo=espressif)

---

## ✨ Features

- 🎥 **Live Camera Monitoring** — Real-time MJPEG video feed via IP webcam
- 🧍 **Person Detection** — YOLOv8 nano model detects human presence
- 🔍 **Face Recognition** — FaceNet (InceptionResnetV1) identifies workers vs intruders
- 🌫️ **Gas/Smoke Detection** — ESP32 + MQ-2 sensor with auto-calibration
- 🚧 **Geofencing** — Room-based access control with time-window policies
- 📧 **Email Alerts** — Gmail notifications with intruder snapshots (60s cooldown)
- 📊 **Admin Dashboard** — View person logs and sensor history
- 🎨 **Modern UI** — Glassmorphism dark theme with animated status indicators

---

## 🏗 Architecture

```
┌──────────────┐     ┌──────────────┐
│  IP Camera   │────▶│              │     ┌─────────────┐
│  (Phone)     │     │    Flask     │────▶│  Web Dashboard│
└──────────────┘     │   Backend    │     │  (Browser)   │
                     │              │     └─────────────┘
┌──────────────┐     │  • YOLOv8    │
│  ESP32 +     │────▶│  • FaceNet   │────▶ 📧 Email Alerts
│  MQ-2 Sensor │     │  • Geofence  │
└──────────────┘     └──────────────┘
```

---

## 📂 Project Structure

```
iot_security_system/
├── arduino/
│   └── mq2_sensor/
│       └── mq2_sensor.ino        # ESP32 gas sensor firmware
├── backend/
│   ├── app.py                    # Flask web server & routes
│   ├── live_detection.py         # YOLOv8 + FaceNet pipeline
│   ├── geofence.py               # Room access policies
│   ├── email_alert.py            # Gmail SMTP alerts
│   ├── sensor_fetcher.py         # ESP32 data poller
│   ├── logger.py                 # JSON file logger
│   ├── status.py                 # Shared state module
│   └── train_facenet.py          # Face enrollment script
├── dataset/                      # Face images per person
├── models/                       # YOLOv8 weights (not tracked)
├── static/
│   └── style.css                 # Glassmorphism UI theme
├── templates/                    # Jinja2 HTML templates
├── .env.example                  # Environment variable template
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🚀 Setup

### Prerequisites
- Python 3.8+
- ESP32 board + MQ-2 gas sensor
- Phone with [IP Webcam](https://play.google.com/store/apps/details?id=com.pas.webcam) app

### 1. Clone & Install

```bash
git clone https://github.com/YOUR_USERNAME/iot_security_system.git
cd iot_security_system
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
copy .env.example .env
# Edit .env with your Gmail app password and device IPs
```

### 3. Enroll Faces

Place face images in `dataset/<person_name>/` folders, then:

```bash
cd backend
python train_facenet.py
```

### 4. Flash ESP32

- Open `arduino/mq2_sensor/mq2_sensor.ino` in Arduino IDE
- Update WiFi credentials
- Flash to your ESP32 board

### 5. Download YOLOv8 Weights

```bash
mkdir models
# Download yolov8n.pt from https://github.com/ultralytics/assets/releases
# Place in models/
```

### 6. Run

```bash
cd backend
python app.py
```

Open `http://localhost:5000` in your browser.

---

## 🔐 Room Access Policies

| Room | Name         | Allowed Hours   |
|------|-------------|-----------------|
| 1    | Office Area  | 9 AM – 6 PM    |
| 2    | Control Room | 10 AM – 1 PM   |
| 3    | Server Room  | 🚫 Always Restricted |
| 4    | Storage Room | 8 AM – 8 PM    |

---

## 🛠 Tech Stack

| Layer     | Technology                          |
|-----------|-------------------------------------|
| Hardware  | ESP32, MQ-2 Gas Sensor              |
| Detection | YOLOv8 (Ultralytics), FaceNet (MTCNN + InceptionResnetV1) |
| Backend   | Flask, OpenCV, PyTorch              |
| Frontend  | HTML5, CSS3 (Glassmorphism), Jinja2 |
| Alerts    | Gmail SMTP with App Password        |

---

## 📜 License

This project is for educational purposes.
