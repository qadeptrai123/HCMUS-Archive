import firebase_admin
from firebase_admin import auth, credentials, firestore

cred = credentials.Certificate("serviceAccountKey.json")

firebase_admin.initialize_app(cred)
db = firestore.client()

def verify_id_token(token):
    try:
        print(token)
        decoded_token = auth.verify_id_token(token)
        print(decoded_token)
        return decoded_token
    except Exception as e:
        print(e)
        return None

def get_user_by_email(email):
    try:
        user = auth.get_user_by_email(email)
        return user
    except Exception:
        return None

def update_user_password(uid, new_password):
    try:
        auth.update_user(uid, password=new_password)
        return True
    except Exception:
        return False

async def store_user_data(uid, email, display_name, secret_code):
    """Store user data including secret code in Firestore"""
    try:
        user_data = {
            'uid': uid,
            'email': email,
            'display_name': display_name,
            'secret_code': secret_code,
            'created_at': firestore.SERVER_TIMESTAMP
        }
        db.collection('users').document(uid).set(user_data)
        return True
    except Exception as e:
        print(f"Error storing user data: {e}")
        return False

def get_user_data(uid):
    """Retrieve user data including secret code from Firestore"""
    try:
        user_ref = db.collection('users').document(uid)
        user_doc = user_ref.get()
        if user_doc.exists:
            return user_doc.to_dict()
        return None
    except Exception as e:
        print(f"Error retrieving user data: {e}")
        return None

def get_user_data_by_email(email):
    """Retrieve user data by email"""
    try:
        users_ref = db.collection('users')
        query = users_ref.where('email', '==', email).limit(1)
        docs = query.stream()
        for doc in docs:
            return doc.to_dict()
        return None
    except Exception as e:
        print(f"Error retrieving user data by email: {e}")
        return None

def get_user_settings_by_email(email):
    """Retrieve user settings by email"""
    try:
        users_ref = db.collection('users_settings')
        query = users_ref.where('email', '==', email).limit(1)
        docs = query.stream()
        for doc in docs:
            return doc.to_dict()
        return None
    except Exception as e:
        print(f"Error retrieving user settings by email: {e}")
        return None

def verify_secret_code_with_device(secret_code):
    """Verify the product secret code with ESP32 device via MQTT"""
    try:
        devices = db.collection('devices').where('secret_code', '==', secret_code).limit(1)
        docs = devices.stream()
        for doc in docs:
            return {"valid": True, "device_id": doc.id}
        return {"valid": False, "error": "Device not found"}
    except Exception as e:
        print(f"Error verifying secret code: {e}")
        return {"valid": False, "error": str(e)}