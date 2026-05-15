
from fastapi import APIRouter, HTTPException, Request, Depends

from schema import LoginRequest, RegisterRequest, TokenResponse, ChangePasswordRequest, UserResponse
import requests
import asyncio
from mqtt_client import mqtt_client
from firebase_utils import store_user_data, get_user_data_by_email, verify_id_token, get_user_settings_by_email, verify_secret_code_with_device, db

FIREBASE_API_KEY = "AIzaSyCaeQssjiC2fWoKXAIytUAwHEMSFCAmk4Y"
FIREBASE_AUTH_URL = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={FIREBASE_API_KEY}"
FIREBASE_REGISTER_URL = f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={FIREBASE_API_KEY}"
FIREBASE_REFRESH_URL = f"https://securetoken.googleapis.com/v1/token?key={FIREBASE_API_KEY}"
FIREBASE_GET_USER_URL = f"https://identitytoolkit.googleapis.com/v1/accounts:lookup?key={FIREBASE_API_KEY}"
FIREBASE_CHANGE_PASSWORD_URL = f"https://identitytoolkit.googleapis.com/v1/accounts:update?key={FIREBASE_API_KEY}"



router = APIRouter()


def get_current_user(request: Request):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not token:
        raise HTTPException(status_code=401, detail="Missing token")
    payload = {"idToken": token}
    resp = requests.post(FIREBASE_GET_USER_URL, json=payload)
    if resp.status_code != 200:
        raise HTTPException(status_code=401, detail="Invalid token")
    users = resp.json().get("users", [])
    if not users:
        raise HTTPException(status_code=404, detail="User not found")
    return users[0]

@router.post('/login', response_model=TokenResponse)
async def login(login_data: LoginRequest):
    # First authenticate with Firebase
    payload = {
        "email": login_data.email,
        "password": login_data.password,
        "returnSecureToken": True
    }
    resp = requests.post(FIREBASE_AUTH_URL, json=payload)
    if resp.status_code != 200:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    firebase_data = resp.json()
    
    # Get user's stored secret code from database
    user_data = get_user_data_by_email(login_data.email)
    if not user_data:
        raise HTTPException(status_code=404, detail="User data not found. Please register first.")
    
    secret_code = user_data.get('secret_code')
    if not secret_code:
        raise HTTPException(status_code=404, detail="Product secret code not found for user.")
    
    return TokenResponse(
        access_token=firebase_data["idToken"], 
        refresh_token=firebase_data["refreshToken"],
        secret_code=secret_code
    )

@router.post('/register', response_model=TokenResponse)
async def register(register_data: RegisterRequest):
    # Validate secret code with ESP32 device via MQTT first
    verification_result = verify_secret_code_with_device(register_data.secret_code)
    
    if not verification_result.get("valid", False):
        error_message = verification_result.get("error", "Invalid product secret code")
        raise HTTPException(
            status_code=403, 
            detail=f"Device verification failed: {error_message}. Please check your product secret code."
        )
    
    # Create Firebase user
    payload = {
        "email": register_data.email,
        "password": register_data.password,
        "returnSecureToken": True
    }
    
    # Add display name if provided
    if register_data.display_name:
        payload["displayName"] = register_data.display_name
    
    resp = requests.post(FIREBASE_REGISTER_URL, json=payload)
    if resp.status_code != 200:
        error_data = resp.json()
        error_message = error_data.get("error", {}).get("message", "Registration failed")
        
        # Handle specific Firebase errors
        if "EMAIL_EXISTS" in error_message:
            raise HTTPException(status_code=400, detail="Email already exists")
        elif "WEAK_PASSWORD" in error_message:
            raise HTTPException(status_code=400, detail="Password is too weak")
        elif "INVALID_EMAIL" in error_message:
            raise HTTPException(status_code=400, detail="Invalid email format")
        else:
            raise HTTPException(status_code=400, detail="Registration failed")
    
    firebase_data = resp.json()
    
    # Verify the token to get the UID
    decoded_token = verify_id_token(firebase_data["idToken"])
    print(decoded_token)
    if not decoded_token:
        raise HTTPException(status_code=500, detail="Failed to verify user token")
    
    uid = decoded_token['uid']
    
    # Store user data including secret code in Firestore
    success = await store_user_data(
        uid=uid,
        email=register_data.email,
        display_name=register_data.display_name,
        secret_code=register_data.secret_code
    )
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to store user data")
    
    return TokenResponse(
        access_token=firebase_data["idToken"], 
        refresh_token=firebase_data["refreshToken"],
        secret_code=register_data.secret_code
    )

@router.post('/refresh', response_model=TokenResponse)
async def refresh_token(request: Request):
    body = await request.json()
    refresh_token = body.get("refresh_token")
    payload = {
        "grant_type": "refresh_token",
        "refresh_token": refresh_token
    }
    resp = requests.post(FIREBASE_REFRESH_URL, data=payload)
    if resp.status_code != 200:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    data = resp.json()
    return TokenResponse(access_token=data["id_token"], refresh_token=data["refresh_token"])

@router.get('/get-me', response_model=UserResponse)
async def get_me(user=Depends(get_current_user)):
    return UserResponse(email=user.get("email"), display_name=user.get("displayName", ""))

@router.post('/change-password')
async def change_password(data: ChangePasswordRequest, user=Depends(get_current_user)):
    token = user.get("idToken")
    payload = {
        "idToken": token,
        "password": data.new_password,
        "returnSecureToken": True
    }
    resp = requests.post(FIREBASE_CHANGE_PASSWORD_URL, json=payload)
    if resp.status_code != 200:
        raise HTTPException(status_code=400, detail="Password update failed")
    return {"message": "Password updated successfully"}

@router.get('/device-status')
async def get_device_status():
    """Check if the ESP32 device is online and responsive via MQTT ping"""
    try:
        # Ping the ESP32 device via MQTT
        status_result = await mqtt_client.ping_device()
        
        return {
            "device_online": status_result.get("device_online", False),
            "mqtt_connected": status_result.get("mqtt_connected", False),
            "status": status_result.get("status", "unknown"),
            "device_id": status_result.get("device_id"),
            "uptime": status_result.get("uptime"),
            "response_time": status_result.get("response_time"),
            "error": status_result.get("error")
        }
    except Exception as e:
        return {
            "device_online": False,
            "mqtt_connected": False,
            "status": "error",
            "error": str(e)
        }

@router.get('/user-data')
async def get_user_data(user=Depends(get_current_user)):
    """Get current user's data including display name, email, and secret code"""
    try:
        # Verify the token to get the UID
        token = user.get("idToken")
        if not token:
            # If no idToken in user object, try to get from localId
            uid = user.get("localId")
        else:
            decoded_token = verify_id_token(token)
            if not decoded_token:
                raise HTTPException(status_code=401, detail="Invalid token")
            uid = decoded_token.get('uid')
        
        if not uid:
            raise HTTPException(status_code=401, detail="User ID not found")
        
        # Get user data from Firestore
        user_data = get_user_data_by_email(user.get("email"))
        user_settings = get_user_settings_by_email(user.get("email"))
        if not user_data:
            # Return basic info from Firebase Auth if no Firestore data
            return {
                "uid": uid,
                "email": user.get("email"),
                "display_name": user.get("displayName", ""),
                "default_portion": 2,
                "secret_code": None,
                "created_at": None
            }
        
        return {
            "uid": uid,
            "email": user_data.get("email"),
            "display_name": user_data.get("display_name", ""),
            "secret_code": user_data.get("secret_code"),
            "created_at": user_data.get("created_at"),
            "default_portion": user_settings.get("default_portion", 2)  # Default to 2 if not set
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get user data: {str(e)}")

@router.get('/get-email')
async def get_email(secret_code: str):
    """Get current user's email"""
    return {"emails": ["anhle1712005@gmail.com"]}