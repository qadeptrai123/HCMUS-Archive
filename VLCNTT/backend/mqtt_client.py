import paho.mqtt.client as mqtt
import json
import asyncio
import threading
import time
from typing import Optional, Dict, Any
import uuid
from firebase_utils import db
import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# 🔐 Cấu hình Gmail SMTP
SMTP_SERVER   = "smtp.gmail.com"
SMTP_PORT     = 587    # Dùng STARTTLS
SENDER_EMAIL  = "<MQTT_USERNAME>@gmail.com"
SENDER_PASS   = "<SMTP_PASSWORD>"  # App Password 16 ký tự

class MQTTClient:
    def __init__(self):
        self.client = None
        self.connected = False
        self.pending_requests = {}
        self.device_status = None
        self.last_device_response = None
        self.response_timeout = 10  # seconds
        
        # MQTT settings - same as ESP32
        self.mqtt_server = "<MQTT_BROKER_URL>"
        self.mqtt_port = 8883
        self.mqtt_user = "<MQTT_USERNAME>"
        self.mqtt_pass = "<MQTT_PASSWORD>"
        
        self.setup_client()
    
    def setup_client(self):
        """Setup MQTT client with SSL and callbacks"""
        self.client = mqtt.Client(client_id="Backend-GAYPetFeeder-API")
        self.client.username_pw_set(self.mqtt_user, self.mqtt_pass)
        
        # Enable SSL/TLS
        self.client.tls_set()
        self.client.tls_insecure_set(True)
        # Set callbacks
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.client.on_disconnect = self.on_disconnect
        
        # Connect to broker
        try:
            self.client.connect(self.mqtt_server, self.mqtt_port, 60)
            self.client.loop_start()
        except Exception as e:
            print(f"Failed to connect to MQTT broker: {e}")
    
    def on_connect(self, client, userdata, flags, rc):
        """Callback for when the client connects to the broker"""
        if rc == 0:
            self.connected = True
            print("Connected to MQTT broker")
            # Subscribe to response topics
            client.subscribe("app/verify_response")
            client.subscribe("app/device_status")
            client.subscribe("app/ping_response")
            client.subscribe("app/send_email")
            client.subscribe("app/feed")
            client.subscribe("app/water")
        else:
            print(f"Failed to connect to MQTT broker with code {rc}")
    
    def on_disconnect(self, client, userdata, rc):
        """Callback for when the client disconnects"""
        self.connected = False
        print("Disconnected from MQTT broker")
    
    def on_message(self, client, userdata, msg):
        """Callback for when a message is received"""
        try:
            topic = msg.topic
            payload = json.loads(msg.payload.decode())
            
            print(f"Received MQTT message on {topic}: {payload}")
            
            if topic == "app/verify_response":
                self.handle_verify_response(payload)
            elif topic == "app/device_status":
                self.handle_device_status(payload)
            elif topic == "app/ping_response":
                self.handle_ping_response(payload)
            elif topic == "app/send_email":
                self.handle_send_email(payload)
            elif topic == "app/feed":
                self.handle_feed(payload)
            elif topic == "app/water":
                self.handle_water(payload)
                
        except Exception as e:
            print(f"Error processing MQTT message: {e}")
    
    def handle_verify_response(self, payload: Dict[str, Any]):
        """Handle secret code verification response from ESP32"""
        request_id = payload.get("request_id")
        if request_id and request_id in self.pending_requests:
            self.pending_requests[request_id]["response"] = payload
            self.pending_requests[request_id]["event"].set()
    
    def smtp_send_email(self, to_email: str, subject: str, body: str):
        print(f"Sending email to {to_email} with subject '{subject}' and body '{body}'")
        try:
            # Tạo message
            msg = MIMEMultipart()
            msg["From"]    = SENDER_EMAIL
            msg["To"]      = to_email
            msg["Subject"] = subject
            msg.attach(MIMEText(body, "plain"))

            # Kết nối tới Gmail SMTP server
            server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
            server.ehlo()
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASS)

            # Gửi và đóng kết nối
            server.send_message(msg)
            server.quit()

            print(f"Send mail to {to_email}")
            return True

        except Exception as e:
            print(f"Send failed: {e}")
            return False
    
    def handle_send_email(self, payload: Dict[str, Any]):
        users_ref = db.collection('users').where('secret_code', '==', payload['secret_code'])
        docs = users_ref.stream()
    
        for doc in docs:
            user_data = doc.to_dict()
            email = user_data.get('email')  
            if email:
                # Call a function to send email (placeholder)
                print(email)
                self.smtp_send_email(email, payload['subject'], payload['content'])
                print(f"Email sent to {email} with subject '{payload['subject']}'")
            else:
                print("No email found for user with secret code:", payload['secret_code'])
    
    def handle_feed(self, payload: Dict[str, Any]):
        """Handle feed command from app"""
        device_id = payload.get("device_id")
        feed_history = db.collection("feed_history").add({
            "device_id": device_id,
            "timestamp": time.time()
        })

    def handle_device_status(self, payload: Dict[str, Any]):
        """Handle device status updates"""
        print(f"Device status update: {payload}")
        self.device_status = payload
        self.last_device_response = time.time()
        device_id = payload["device_id"]
        secret = payload["secret_code"]
        
        doc_ref = db.collection("device_status").document(device_id)
        doc_ref.set({
            "online": "Yes" if payload["online"] == 1 else "No",
            "remaining_food": "Bad" if payload["remaining_food"] == 0 else "Good",
            "current_food": payload["current_food"],
            "remaining_water": "Good" if payload["remaining_water"] == 1 else "Bad",
            "current_water": payload["current_water"],
        }, merge=True)
        
        if payload["remaining_food"] == 0 or payload["remaining_water"] < 25:
            # self.send_notification(device_id, payload)
            email_content = {
                "secret_code": payload["secret_code"],
                "subject": "GAY Pet Feeder Warning Warning !!! !!!",
                "content": f'Device {device_id} is out of food or low on water. Check it!'
            }
            self.handle_send_email(email_content)

    def send_notification(self, device_id, payload):
        """Send notification based on device status"""
        http_request = f"https://www.pushsafer.com/api?k=De8WYHSmTVLtWQV898Xg&t=GAY%20Pet%20Feeder%20Warning%20Warning%20!!!%20!!!&m=Device%20{device_id}%20is%20out%20of%20food%20or%20low%20on%20water.%20Check%20it!"
        requests.get(http_request)

        

    def handle_water(self, payload: Dict[str, Any]):
        """Handle water command from app"""
        device_id = payload.get("device_id")
        water_history = db.collection("water_history").add({
            "device_id": device_id,
            "timestamp": time.time()
        })

    def handle_ping_response(self, payload: Dict[str, Any]):
        """Handle ping response from ESP32"""
        request_id = payload.get("request_id")
        if request_id and request_id in self.pending_requests:
            self.pending_requests[request_id]["response"] = payload
            self.pending_requests[request_id]["event"].set()
        
        # Also update device status from ping response
        self.device_status = payload
        self.last_device_response = time.time()
        print(f"Device ping response: {payload}")
    
    async def verify_secret_code(self, secret_code: str) -> Dict[str, Any]:
        """Send secret code to ESP32 for verification and wait for response"""
        if not self.connected:
            return {"valid": False, "error": "MQTT connection not available"}
        
        # Generate unique request ID
        request_id = str(uuid.uuid4())
        
        # Prepare verification request
        verify_request = {
            "request_id": request_id,
            "secret_code": secret_code,
            "timestamp": time.time()
        }
        
        # Setup response waiting mechanism
        response_event = threading.Event()
        self.pending_requests[request_id] = {
            "event": response_event,
            "response": None
        }
        
        try:
            # Send verification request to ESP32
            self.client.publish("app/verify_secret", json.dumps(verify_request))
            print(f"Sent verification request: {verify_request}")
            
            # Wait for response with timeout
            response_received = response_event.wait(timeout=self.response_timeout)
            
            if response_received:
                response = self.pending_requests[request_id]["response"]
                return {
                    "valid": response.get("valid", False),
                    "device_id": response.get("device_id"),
                    "request_id": request_id
                }
            else:
                return {
                    "valid": False,
                    "error": "Timeout waiting for device response"
                }
                
        except Exception as e:
            return {
                "valid": False,
                "error": f"Verification failed: {str(e)}"
            }
        finally:
            # Cleanup pending request
            if request_id in self.pending_requests:
                del self.pending_requests[request_id]
    
    async def ping_device(self) -> Dict[str, Any]:
        """Ping ESP32 device via MQTT and wait for response"""
        if not self.connected:
            return {
                "device_online": False,
                "mqtt_connected": False,
                "status": "mqtt_disconnected",
                "error": "Backend MQTT connection not available"
            }
        
        # Generate unique request ID
        request_id = str(uuid.uuid4())
        
        # Prepare ping request
        ping_request = {
            "request_id": request_id,
            "timestamp": time.time(),
            "type": "ping"
        }
        
        # Setup response waiting mechanism
        response_event = threading.Event()
        self.pending_requests[request_id] = {
            "event": response_event,
            "response": None
        }
        
        try:
            # Send ping request to ESP32
            self.client.publish("app/ping_device", json.dumps(ping_request))
            print(f"Sent ping request: {ping_request}")
            
            # Wait for response with timeout
            response_received = response_event.wait(timeout=self.response_timeout)
            
            if response_received:
                response = self.pending_requests[request_id]["response"]
                return {
                    "device_online": True,
                    "mqtt_connected": True,
                    "status": "online",
                    "device_id": response.get("device_id"),
                    "uptime": response.get("uptime"),
                    "request_id": request_id,
                    "response_time": time.time() - ping_request["timestamp"]
                }
            else:
                return {
                    "device_online": False,
                    "mqtt_connected": True,
                    "status": "timeout",
                    "error": "Timeout waiting for device ping response"
                }
                
        except Exception as e:
            return {
                "device_online": False,
                "mqtt_connected": self.connected,
                "status": "error",
                "error": f"Ping failed: {str(e)}"
            }
        finally:
            # Cleanup pending request
            if request_id in self.pending_requests:
                del self.pending_requests[request_id]
    
    def is_device_online(self) -> bool:
        """Check if ESP32 device is online based on last response"""
        if not self.last_device_response:
            return False
        # Consider device online if we got a response in the last 60 seconds
        return (time.time() - self.last_device_response) < 60
    
    def disconnect(self):
        """Disconnect from MQTT broker"""
        if self.client:
            self.client.loop_stop()
            self.client.disconnect()

# Global MQTT client instance
mqtt_client = MQTTClient()
