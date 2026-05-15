from fastapi import APIRouter, HTTPException, Depends
from firebase_admin import firestore, auth
from typing import Optional
from datetime import datetime
import jwt
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from schema import UserSettingsRequest, UserSettingsResponse, UserAccountRequest, ChangePasswordRequest

router = APIRouter()
security = HTTPBearer()
db = firestore.client()

def get_current_user_uid(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Extract user UID from JWT token"""
    try:
        token = credentials.credentials
        # Decode JWT token (replace 'your-secret-key' with your actual secret)
        decoded_token = jwt.decode(token, options={"verify_signature": False})
        return decoded_token.get('sub')  # 'sub' typically contains the user ID
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid token")
