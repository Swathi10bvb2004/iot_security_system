import time, requests
import status
from logger import log_sensor_event
from config import ESP32_IP, ESP32_PORT

def sensor_loop():
    while True:
        try:
            r = requests.get(f"http://{ESP32_IP}:{ESP32_PORT}/data", timeout=1)
            data = r.json()

            status.gas_value = data["value"]
            status.gas_heading = data["status"]
            status.gas_color = "green" if data["status"] == "SAFE" else "red"

            log_sensor_event(status.gas_heading, status.gas_value)

        except:
            status.gas_heading = "DISCONNECTED"
            status.gas_color = "gray"
            status.gas_value = "-"

        time.sleep(1)
