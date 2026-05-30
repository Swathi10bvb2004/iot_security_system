import cv2, time, threading, pickle, numpy as np, torch
from PIL import Image
from facenet_pytorch import InceptionResnetV1, MTCNN
from ultralytics import YOLO
import status
from geofence import evaluate_security
from logger import log_person_event
from datetime import datetime

# ================= CONFIG =================
from config import CAMERA_URL

STREAM_SIZE = (1280, 720)
PROCESS_SIZE = (640, 360)

YOLO_INTERVAL = 1.5
FACE_CONFIRM_TIME = 2
DISTANCE_THRESHOLD = 0.7
# =========================================

cap = cv2.VideoCapture(CAMERA_URL)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

yolo = YOLO("models/yolov8n.pt")

device = "cuda" if torch.cuda.is_available() else "cpu"
mtcnn = MTCNN(image_size=160, margin=20, device=device)
facenet = InceptionResnetV1(pretrained="vggface2").eval().to(device)

with open("face_embeddings.pkl", "rb") as f:
    known_faces = pickle.load(f)

ROOM_ID = 1
latest_frame = None
current_box = None
current_identity = None
face_seen_time = 0
last_yolo_time = 0

# 🔥 IMPORTANT FLAGS
person_logged = False

lock = threading.Lock()

def set_room(room_id):
    global ROOM_ID
    ROOM_ID = room_id

# ---------- FACE RECOGNITION ----------
def recognize_face(crop):
    face = mtcnn(Image.fromarray(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)))
    if face is None:
        return "Intruder"

    with torch.no_grad():
        emb = facenet(face.unsqueeze(0).to(device)).cpu().numpy()[0]

    best_dist = float("inf")
    best_name = None

    for item in known_faces:
        d = np.linalg.norm(emb - item["embedding"])
        if d < best_dist:
            best_dist = d
            best_name = item["name"]

    return f"Worker ({best_name})" if best_dist < DISTANCE_THRESHOLD else "Intruder"

# ---------- CAMERA THREAD ----------
def camera_loop():
    global latest_frame
    while True:
        ret, frame = cap.read()
        if ret:
            frame = cv2.resize(frame, STREAM_SIZE)
            with lock:
                latest_frame = frame
        time.sleep(0.01)

# ---------- LOGIC THREAD ----------
def logic_loop():
    global current_box, current_identity, face_seen_time, last_yolo_time, person_logged

    while True:
        time.sleep(0.1)

        with lock:
            if latest_frame is None:
                continue
            frame = latest_frame.copy()

        now = time.time()

        # ---------- YOLO ----------
        if now - last_yolo_time > YOLO_INTERVAL:
            small = cv2.resize(frame, PROCESS_SIZE)
            res = yolo(small, conf=0.5, classes=[0])

            if res[0].boxes:
                box = res[0].boxes[0].xyxy[0].cpu().numpy()
                sx, sy = STREAM_SIZE[0]/PROCESS_SIZE[0], STREAM_SIZE[1]/PROCESS_SIZE[1]
                current_box = tuple(map(int, [box[0]*sx, box[1]*sy, box[2]*sx, box[3]*sy]))

                if face_seen_time == 0:
                    face_seen_time = now
                    current_identity = None
                    person_logged = False   # 🔥 reset for new person
            else:
                current_box = None
                current_identity = None
                face_seen_time = 0
                person_logged = False

            last_yolo_time = now

        # ---------- NO PERSON ----------
        if current_box is None:
            status.current_heading = "SAFE"
            status.current_color = "green"
            status.current_details = {
                "human_detected": "No",
                "person_type": "None",
                "entry_time": "--:--:--",
                "geofence_result": "Idle"
            }
            continue

        # ---------- ANALYZING ----------
        if current_identity is None:
            status.current_heading = "ANALYZING"
            status.current_color = "orange"
            status.current_details = {
                "human_detected": "Yes",
                "person_type": "Analyzing...",
                "entry_time": "--:--:--",
                "geofence_result": "Processing"
            }

            if now - face_seen_time >= FACE_CONFIRM_TIME:
                x1,y1,x2,y2 = current_box
                crop = frame[y1:y2, x1:x2]
                current_identity = recognize_face(crop)

                status.last_snapshot = f"logs/snapshots/{int(now)}.jpg"
                cv2.imwrite(status.last_snapshot, crop)

            continue

        # ---------- FINAL DECISION ----------
        heading, color, details = evaluate_security(ROOM_ID, current_identity)
        status.current_heading = heading
        status.current_color = color
        status.current_details = details

        # ---------- ✅ PERSON LOG (FIX) ----------
        if not person_logged:
            person_logged = True
            log_person_event(
                identity=current_identity,
                room=ROOM_ID,
                snapshot=status.last_snapshot.split("/")[-1]
            )
            print("✅ PERSON LOGGED:", current_identity)

# ---------- STREAM ----------
def get_stream_frame():
    with lock:
        if latest_frame is None:
            return None
        frame = latest_frame.copy()

    if current_box and current_identity:
        x1,y1,x2,y2 = current_box
        clr = (0,255,0) if current_identity.startswith("Worker") else (0,0,255)
        cv2.rectangle(frame,(x1,y1),(x2,y2),clr,3)
        cv2.putText(frame,current_identity,(x1,y1-10),
                    cv2.FONT_HERSHEY_SIMPLEX,0.9,clr,2)
    return frame

threading.Thread(target=camera_loop, daemon=True).start()
threading.Thread(target=logic_loop, daemon=True).start()
