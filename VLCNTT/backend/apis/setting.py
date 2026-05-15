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

@router.get("/", response_model=UserSettingsResponse)
async def get_user_settings(current_user_uid: str = Depends(get_current_user_uid)):
    """Get user settings from Firestore"""
    try:
        # Get user settings from users_settings collection
        settings_ref = db.collection('users_settings').document(current_user_uid)
        settings_doc = settings_ref.get()
        
        if settings_doc.exists:
            settings_data = settings_doc.to_dict()
            return UserSettingsResponse(**settings_data)
        else:
            # Return default settings if none exist
            return UserSettingsResponse(
                default_portion=30
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving settings: {str(e)}")

@router.put("/update-settings", response_model=UserSettingsResponse)
async def update_user_settings(
    settings: UserSettingsRequest,
    current_user_uid: str = Depends(get_current_user_uid)
):
    """Update user settings in Firestore"""
    try:
        # Prepare update data
        user = auth.get_user(current_user_uid)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        update_data = {}
        if settings.default_portion is not None:
            update_data['default_portion'] = settings.default_portion
        
        # Add timestamp
        # print(user.email)
        update_data['email'] = user.email
        update_data['updated_at'] = datetime.now().isoformat()
        
        # Update settings in Firestore
        settings_ref = db.collection('users_settings').document(current_user_uid)
        settings_ref.set(update_data, merge=True)
        # print(update_data)
        # Return updated settings
        updated_doc = settings_ref.get()
        updated_data = updated_doc.to_dict()
        
        return UserSettingsResponse(**updated_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating settings: {str(e)}")

@router.get("/profile")
async def get_user_profile(current_user_uid: str = Depends(get_current_user_uid)):
    """Get user profile information"""
    try:
        # Get user data from users collection
        user_ref = db.collection('users').document(current_user_uid)
        user_doc = user_ref.get()
        
        # Get user settings
        settings_ref = db.collection('users_settings').document(current_user_uid)
        settings_doc = settings_ref.get()
        
        user_data = user_doc.to_dict() if user_doc.exists else {}
        settings_data = settings_doc.to_dict() if settings_doc.exists else {}
        
        # Combine user data and settings
        profile = {
            "email": user_data.get("email"),
            "display_name": settings_data.get("display_name") or user_data.get("display_name"),
            "phone": settings_data.get("phone"),
            "default_portion": settings_data.get("default_portion", 30),
            "uid": current_user_uid
        }
        
        return profile
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving profile: {str(e)}")

@router.put("/update-account")
async def update_user_account(
    account_data: UserAccountRequest,
    current_user_uid: str = Depends(get_current_user_uid)
):
    """Update user account information in users collection"""
    try:
        # Prepare update data
        update_data = {}
        if account_data.display_name is not None:
            update_data['display_name'] = account_data.display_name
        if account_data.phone is not None:
            update_data['phone'] = account_data.phone
        
        # Add timestamp
        update_data['updated_at'] = datetime.now().isoformat()
        
        # Update user data in Firestore users collection
        user_ref = db.collection('users').document(current_user_uid)
        user_ref.set(update_data, merge=True)
        
        # Return updated data
        updated_doc = user_ref.get()
        updated_data = updated_doc.to_dict()
        
        return {
            "display_name": updated_data.get("display_name"),
            "phone": updated_data.get("phone"),
            "updated_at": updated_data.get("updated_at")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating account: {str(e)}")

@router.put("/update-password")
async def change_password(
    password_data: ChangePasswordRequest,
    current_user_uid: str = Depends(get_current_user_uid)
):
    """Change user password"""
    try:
        # Get user from Firebase Auth
        user = auth.get_user(current_user_uid)
        
        # Verify current password by attempting to sign in
        # Note: In a real implementation, you might want to use Firebase client SDK
        # For now, we'll just update the password directly
        
        # Update password in Firebase Auth
        auth.update_user(current_user_uid, password=password_data.new_password)
        
        return {"message": "Password changed successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error changing password: {str(e)}")