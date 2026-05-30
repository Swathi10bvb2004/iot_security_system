from datetime import datetime
import status

ROOM_POLICIES = {
    1: {"start": 9, "end": 18},
    2: {"start": 10, "end": 13},
    3: {"start": None, "end": None},
    4: {"start": 8, "end": 20}
}

def evaluate_security(room_id, person):
    now = datetime.now()
    hour = now.hour
    time_str = now.strftime("%H:%M:%S")

    gas_status = status.current_details.get("gas_status", "")

    if "Gas detected" in gas_status:
        return "UNSAFE","red",{
            "human_detected":"Yes",
            "person_type":person,
            "entry_time":time_str,
            "geofence_result":"Gas Emergency",
            "gas_status":gas_status
        }

    if person == "Intruder":
        return "UNSAFE","red",{
            "human_detected":"Yes",
            "person_type":"Intruder",
            "entry_time":time_str,
            "geofence_result":"Unauthorized Entry",
            "gas_status":gas_status
        }

    policy = ROOM_POLICIES[room_id]
    if policy["start"] is None:
        return "VIOLATION","orange",{
            "human_detected":"Yes",
            "person_type":person,
            "entry_time":time_str,
            "geofence_result":"Restricted Area",
            "gas_status":gas_status
        }

    if policy["start"] <= hour < policy["end"]:
        return "SAFE","green",{
            "human_detected":"Yes",
            "person_type":person,
            "entry_time":time_str,
            "geofence_result":"Authorized",
            "gas_status":gas_status
        }

    return "VIOLATION","orange",{
        "human_detected":"Yes",
        "person_type":person,
        "entry_time":time_str,
        "geofence_result":"Time Violation",
        "gas_status":gas_status
    }
