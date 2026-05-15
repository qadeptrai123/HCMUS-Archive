
from fastapi import APIRouter, HTTPException, Depends
from firebase_admin import firestore, auth
from typing import Optional
from datetime import datetime
import jwt
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Query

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
    

@router.get("/water-history")
def get_water_history(
    device_id: str = Query(...),
    year: int = Query(...),
    month: int = Query(...),
    current_user_uid: str = Depends(get_current_user_uid)
):
    """Get water history for the current user"""
    water_history_ref = db.collection("water_history").where("device_id", "==", device_id)
    water_history = water_history_ref.stream()
    # Đếm số lần uống nước theo ngày, lọc theo tháng/năm
    water_counts_by_day = {}
    for doc in water_history:
        doc_data = doc.to_dict()
        timestamp = doc_data.get("timestamp")
        if not timestamp:
            continue 
        # Chuyển timestamp sang datetime
        if isinstance(timestamp, str):
            try:
                dt = datetime.fromisoformat(timestamp)
            except Exception:
                dt = datetime.utcfromtimestamp(float(timestamp))
        else:
            dt = datetime.utcfromtimestamp(float(timestamp))
        # Lọc theo tháng và năm
        if dt.year == year and dt.month == month:
            day_str = dt.strftime("%d")
            water_counts_by_day[day_str] = water_counts_by_day.get(day_str, 0) + 1
    # Trả về dữ liệu cho biểu đồ cột
    # Sắp xếp theo ngày tăng dần
    sorted_days = sorted(water_counts_by_day.keys())
    sorted_counts = [water_counts_by_day[day] for day in sorted_days]
    max_value = max(sorted_counts) if sorted_counts else 0
    chart_data = {
        "labels": sorted_days,
        "data": sorted_counts,
        "max": max_value
    }
    return chart_data

    
@router.get("/food-history")
def get_food_history(
    device_id: str = Query(...),
    year: int = Query(...),
    month: int = Query(...),
    current_user_uid: str = Depends(get_current_user_uid)
):
    """Get food history for the current user"""
    food_history_ref = db.collection("feed_history").where("device_id", "==", device_id)
    food_history = food_history_ref.stream()
    # Đếm số lần cho ăn theo ngày, lọc theo tháng/năm
    feed_counts_by_day = {}
    for doc in food_history:
        doc_data = doc.to_dict()
        timestamp = doc_data.get("timestamp")
        if not timestamp:
            continue
        # Chuyển timestamp sang datetime
        if isinstance(timestamp, str):
            try:
                dt = datetime.fromisoformat(timestamp)
            except Exception:
                dt = datetime.utcfromtimestamp(float(timestamp))
        else:
            dt = datetime.utcfromtimestamp(float(timestamp))
        # Lọc theo tháng và năm
        if dt.year == year and dt.month == month:
            day_str = dt.strftime("%d")
            feed_counts_by_day[day_str] = feed_counts_by_day.get(day_str, 0) + 1
    # Trả về dữ liệu cho biểu đồ cột
    # Sắp xếp theo ngày tăng dần
    sorted_days = sorted(feed_counts_by_day.keys())
    sorted_counts = [feed_counts_by_day[day] for day in sorted_days]
    max_value = max(sorted_counts) if sorted_counts else 0
    chart_data = {
        "labels": sorted_days,
        "data": sorted_counts,
        "max": max_value
    }
    return chart_data
