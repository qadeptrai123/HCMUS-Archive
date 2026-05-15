# MQTT + TanStack Query Integration

Tích hợp giữa MQTT và TanStack Query để đồng bộ hóa dữ liệu real-time giữa thiết bị pet feeder và web interface.

## Cách Hoạt Động

### 1. MQTT Client Service (`src/services/mqttClient.js`)
- Singleton pattern để quản lý kết nối MQTT
- WebSocket connection tới MQTT broker
- Quản lý các MQTT topics:
  - `pet-feeder/status` - Trạng thái thiết bị
  - `pet-feeder/sensors` - Dữ liệu cảm biến (mức thức ăn, nước)
  - `pet-feeder/commands` - Lệnh điều khiển
  - `pet-feeder/errors` - Lỗi từ thiết bị

### 2. MQTT Context (`src/contexts/MQTTContext.jsx`)
- React Context cung cấp MQTT state toàn ứng dụng
- Tự động invalidate TanStack Query cache khi nhận MQTT messages
- Đồng bộ hóa dữ liệu real-time với cached data
- Integration với notification system

### 3. Custom Hooks (`src/hooks/useMQTT.js`)
```javascript
import { useMQTT, useDeviceStatus, useFeedCommand } from '../hooks/useMQTT.js';

// Sử dụng trong component
const { isConnected } = useMQTT();
const deviceStatus = useDeviceStatus();
const publishFeedCommand = useFeedCommand();
```

### 4. Automatic Cache Invalidation
Khi nhận MQTT messages, tự động invalidate relevant queries:
- Sensor data → invalidate dashboard queries
- Feed commands → invalidate feeding history
- Device errors → invalidate device status

## Luồng Đồng Bộ

```
Device MQTT Message → MQTT Context → TanStack Query Cache Invalidation → UI Re-render
```

### Ví Dụ Luồng:
1. Thiết bị gửi sensor data qua MQTT topic `pet-feeder/sensors`
2. MQTT Context nhận message và parse data
3. Context gọi `queryClient.invalidateQueries(['dashboard'])`
4. TanStack Query tự động refetch data mới
5. UI component re-render với dữ liệu mới nhất

## Real-time Features

### 1. Device Status Monitoring
- Connection status (online/offline)
- Food level real-time updates
- Water level real-time updates
- Error notifications

### 2. Bidirectional Communication
- **Device → Web**: Status updates, sensor data, error messages
- **Web → Device**: Feed commands, configuration changes

### 3. Fallback Mechanism
```javascript
// Ưu tiên MQTT, fallback về API
const handleFeedNow = async () => {
  if (isConnected && deviceStatus.online) {
    const success = publishFeedCommand(30);
    if (success) return;
  }
  
  // Fallback to API
  await feedPetMutation.mutateAsync({ type: 'manual' });
};
```

## Components Integration

### 1. MQTTStatus Component
- Hiển thị trạng thái kết nối MQTT
- Visual indicators (green/red dots)
- Device online/offline status

### 2. Dashboard Real-time Updates
- Merge dữ liệu từ API với MQTT real-time data
- Automatic UI updates khi device state thay đổi
- No manual refresh needed

### 3. Notification Integration
- MQTT errors → Toast notifications
- Device state changes → User alerts
- Feed completion confirmations

## Configuration

### MQTT Topics Structure:
```javascript
const MQTT_TOPICS = {
  DEVICE_STATUS: 'pet-feeder/status',
  SENSOR_DATA: 'pet-feeder/sensors', 
  COMMANDS: 'pet-feeder/commands',
  ERRORS: 'pet-feeder/errors'
};
```

### Message Formats:
```javascript
// Sensor Data
{
  foodLevel: 75,
  waterLevel: 60,
  timestamp: "2024-01-15T10:30:00Z"
}

// Device Status  
{
  online: true,
  lastSeen: "2024-01-15T10:30:00Z",
  version: "1.2.0"
}

// Feed Command
{
  action: "feed",
  duration: 30,
  timestamp: "2024-01-15T10:30:00Z"
}
```

## Benefits

1. **Real-time Sync**: Thiết bị và web luôn đồng bộ
2. **Automatic Updates**: Không cần manual refresh
3. **Robust Fallback**: API backup khi MQTT unavailable  
4. **Optimistic UI**: Instant feedback với MQTT commands
5. **Error Handling**: Comprehensive error notifications
6. **Performance**: Efficient cache invalidation patterns

## Usage Example

```jsx
import { useMQTT, useDeviceStatus } from '../hooks/useMQTT.js';

function Dashboard() {
  const { isConnected, publishFeedCommand } = useMQTT();
  const deviceStatus = useDeviceStatus();
  
  const handleFeed = () => {
    if (isConnected && deviceStatus.online) {
      publishFeedCommand(30); // 30 seconds
    }
  };
  
  return (
    <div>
      <p>Device: {deviceStatus.online ? 'Online' : 'Offline'}</p>
      <p>Food Level: {deviceStatus.foodLevel}%</p>
      <button onClick={handleFeed}>Feed Now</button>
    </div>
  );
}
```
