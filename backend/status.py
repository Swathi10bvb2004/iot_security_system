# ---------- ROOM MAP ----------
ROOM_MAP = {
    1: "Office Area",
    2: "Control Room",
    3: "Server Room",
    4: "Storage Room"
}

# ---------- ADMIN ----------
admin_email = None

# ---------- HUMAN STATUS ----------
current_heading = "SAFE"
current_color = "green"

current_details = {
    "human_detected": "No",
    "person_type": "None",
    "entry_time": "--:--:--",
    "geofence_result": "Idle"
}

# ---------- GAS STATUS ----------
gas_heading = "SAFE"
gas_color = "green"
gas_value = "-"

# ---------- EMAIL CONTROL ----------
last_human_email_time = 0
last_gas_email_time = 0

EMAIL_COOLDOWN = 60  # seconds

# ---------- SNAPSHOT ----------
last_snapshot = None
