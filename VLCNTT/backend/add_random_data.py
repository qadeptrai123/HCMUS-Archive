import random
from datetime import datetime, timedelta
import firebase_admin
from firebase_admin import credentials, firestore

# Khởi tạo Firebase
cred = credentials.Certificate('serviceAccountKey.json')
firebase_admin.initialize_app(cred)
db = firestore.client()

DEVICE_ID = 'pet-feeder'
COLLECTIONS = ['feed_history', 'water_history']

# Lấy ngày đầu và cuối tháng hiện tại
now = datetime.now()
first_day = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
last_day = now.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=1)

days_in_month = (last_day - first_day).days + 1

for collection in COLLECTIONS:
    for i in range(days_in_month):
        day = first_day + timedelta(days=i)
        # Số lần cho ăn/uống nước ngẫu nhiên từ 0-5
        count = random.randint(1, 5)
        for _ in range(count):
            # Tạo timestamp ngẫu nhiên trong ngày đó
            hour = random.randint(6, 20)
            minute = random.randint(0, 59)
            ts = day.replace(hour=hour, minute=minute)
            doc = {
                'device_id': DEVICE_ID,
                'timestamp': ts.isoformat()
            }
            db.collection(collection).add(doc)
print('Đã thêm dữ liệu ngẫu nhiên cho tháng này!')
