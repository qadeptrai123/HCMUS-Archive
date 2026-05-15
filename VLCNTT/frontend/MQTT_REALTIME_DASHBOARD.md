# MQTT Real-time Dashboard Architecture

## Tổng quan
Dashboard data hiện đã **hoàn toàn real-time** qua MQTT, loại bỏ HTTP API calls để đạt được hiệu suất tối ưu và đồng bộ hóa tức thì.

## Kiến trúc mới

### 1. Data Flow - 100% MQTT
```
Device Pet Feeder → MQTT Broker → Web App → Real-time UI Updates
```

**Không còn HTTP APIs** cho dashboard data!

### 2. MQTT Topics Structure
```javascript
// Dashboard data topics
MQTT_TOPICS = {
  DASHBOARD_DATA: 'petfeeder/dashboard/data',  // Toàn bộ dashboard data
  SCHEDULE_DATA: 'petfeeder/schedule/data',    // Schedule data
  DEVICE_STATUS: 'petfeeder/device/status',    // Device status
  FOOD_LEVEL: 'petfeeder/sensor/food',         // Food level real-time
  WATER_LEVEL: 'petfeeder/sensor/water',       // Water level real-time
  FEED_COMMANDS: 'petfeeder/commands/feed',    // Feed commands
  WATER_COMMANDS: 'petfeeder/commands/water'   // Water commands
}
```

### 3. Message Formats

#### Dashboard Data Message
```json
{
  "food": {
    "remaining": 75,
    "current": 0.5,
    "status": "Good", 
    "statusCurrent": "Normal"
  },
  "water": {
    "remaining": 60,
    "current": 250,
    "status": "Normal",
    "statusCurrent": "Good"  
  },
  "schedule": [
    {
      "time": "07:00",
      "label": "Breakfast", 
      "type": "Daily"
    }
  ],
  "timestamp": "2024-01-15T10:30:00Z"
}
```

#### Sensor Data Messages
```json
// Food level
{
  "level": 75,
  "timestamp": "2024-01-15T10:30:00Z"
}

// Water level  
{
  "level": 60,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

## Cập nhật Code

### 1. MQTTContext.jsx - Dashboard State Management
```jsx
const [dashboardData, setDashboardData] = useState({
  food: { remaining: 0, current: 0, status: 'Unknown', statusCurrent: 'Unknown' },
  water: { remaining: 0, current: 0, status: 'Unknown', statusCurrent: 'Unknown' },
  schedule: []
});

// Subscribe dashboard data từ MQTT
subscriptions.push(
  mqttClient.subscribe(MQTT_TOPICS.DASHBOARD_DATA, (data) => {
    setDashboardData(prev => ({
      ...prev,
      ...data,
      food: {
        ...data.food,
        remaining: deviceStatus.foodLevel || data.food?.remaining || 0
      },
      water: {
        ...data.water, 
        remaining: deviceStatus.waterLevel || data.water?.remaining || 0
      }
    }));
  })
);
```

### 2. Custom Hooks
```javascript
// hooks/useMQTT.js
export const useDashboardData = () => {
  const { dashboardData } = useMQTT();
  return dashboardData;
};
```

### 3. DashboardPage.jsx - Pure MQTT
```jsx
// Không còn HTTP API calls
const { isConnected, publishFeedCommand, publishDeviceCommand } = useMQTT();
const deviceStatus = useDeviceStatus();
const dashboardData = useDashboardData(); // Pure MQTT data

// Dashboard data merge với real-time sensor data
const dashboard = {
  food: {
    remaining: deviceStatus.foodLevel || dashboardData.food?.remaining || 0,
    current: dashboardData.food?.current || 0,
    status: dashboardData.food?.status || 'Unknown',
    statusCurrent: dashboardData.food?.statusCurrent || 'Unknown'
  },
  water: {
    remaining: deviceStatus.waterLevel || dashboardData.water?.remaining || 0,
    current: dashboardData.water?.current || 0, 
    status: dashboardData.water?.status || 'Unknown',
    statusCurrent: dashboardData.water?.statusCurrent || 'Unknown'
  }
};
```

## Ưu điểm

### 1. **Zero Latency Updates**
- Không cần polling HTTP APIs
- UI updates ngay khi device thay đổi
- Real-time sensor readings

### 2. **Simplified Architecture**
- Loại bỏ HTTP endpoint calls cho dashboard
- Single source of truth từ MQTT
- Consistent data flow

### 3. **Better Performance**
- Ít network requests
- WebSocket connection hiệu quả hơn HTTP
- Automatic reconnection handling

### 4. **Enhanced UX**
- Instant feedback
- Live device status
- Real-time notifications

## Commands Integration

### Feed Command
```jsx
const handleFeedNow = async () => {
  if (isConnected && deviceStatus.online) {
    const success = publishFeedCommand(30); // Feed 30 giây
    if (success) {
      showSuccess('Pet fed successfully!', 'Feed command sent to device');
      return;
    }
  }
  showError('Cannot feed pet', 'Device is not connected');
};
```

### Water Command
```jsx  
const handleProvideWater = async () => {
  if (isConnected && deviceStatus.online) {
    const success = publishDeviceCommand('provide_water', {
      timestamp: new Date().toISOString()
    });
    if (success) {
      showSuccess('Water provided!', 'Water command sent to device');
    }
  }
};
```

## Testing

Device có thể gửi test messages:

```bash
# Test dashboard data
mosquitto_pub -t "petfeeder/dashboard/data" -m '{
  "food": {"remaining": 85, "current": 0.8, "status": "Good", "statusCurrent": "Normal"},
  "water": {"remaining": 70, "current": 300, "status": "Good", "statusCurrent": "Normal"}
}'

# Test sensor updates
mosquitto_pub -t "petfeeder/sensor/food" -m '{"level": 85}'
mosquitto_pub -t "petfeeder/sensor/water" -m '{"level": 70}'
```

## Kết luận
Dashboard hiện **hoàn toàn real-time** với MQTT, loại bỏ HTTP API polling và đạt được trải nghiệm người dùng tối ưu với instant updates từ thiết bị pet feeder.
