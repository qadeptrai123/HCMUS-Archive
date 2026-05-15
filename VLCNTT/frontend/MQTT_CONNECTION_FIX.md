# Fix MQTT Double Connection Issue

## ❌ **Vấn đề ban đầu:**
- MQTT connect 2 lần trong console log
- Gây ra duplicate connections và memory leaks
- Performance impact và confusion trong debugging

## 🔍 **Nguyên nhân:**

### 1. **useEffect Dependency Array**
```jsx
// ❌ TRƯỚC: Dependencies gây re-run
useEffect(() => {
  // Connect MQTT
}, [queryClient, showSuccess, showError, showInfo, showWarning]);
```
**Vấn đề**: Mỗi khi notification functions thay đổi reference → useEffect chạy lại → tạo connection mới

### 2. **React StrictMode** (đã được comment out)
- Trong development mode, React intentionally double-mount components
- Gây ra useEffect chạy 2 lần

## ✅ **Giải pháp đã áp dụng:**

### 1. **Empty Dependency Array**
```jsx
// ✅ SAU: Chỉ chạy 1 lần khi mount
useEffect(() => {
  // Connect MQTT logic
}, []); // Empty deps - chỉ chạy 1 lần
```

### 2. **useRef cho Notification Functions**
```jsx
// ✅ Store notification functions trong ref để tránh dependency
const notificationRef = useRef();
const { showSuccess, showError, showInfo, showWarning } = useNotification();
notificationRef.current = { showSuccess, showError, showInfo, showWarning };

// Sử dụng
notificationRef.current?.showSuccess('Connected', 'MQTT is online');
```

### 3. **Connection State Management**
```jsx
useEffect(() => {
  let isSubscribed = true; // Prevent race conditions
  
  const connectMQTT = async () => {
    if (!isSubscribed) return; // Bail out nếu component unmounted
    
    console.log('🔌 Connecting to MQTT...');
    await mqttClient.connect();
    if (isSubscribed) {
      setIsConnected(true);
      console.log('✅ MQTT Connected');
    }
  };

  return () => {
    isSubscribed = false; // Cleanup flag
    // ... disconnect logic
  };
}, []);
```

### 4. **Enhanced Logging**
```jsx
// Debug logs để track connection lifecycle
console.log('🔌 Connecting to MQTT...');
console.log('✅ MQTT Connected'); 
console.log('🔌 Cleaning up MQTT connection...');
console.log('✅ MQTT Disconnected');
```

## 🎯 **Kết quả đạt được:**

### ✅ **Single Connection**
- Chỉ 1 connection log trong console
- Không còn duplicate connections
- Clean connection lifecycle

### ✅ **Better Performance**
- Ít memory usage hơn
- Không còn unnecessary re-subscriptions
- Efficient resource management

### ✅ **Robust Error Handling**
- Race condition prevention với `isSubscribed` flag
- Safe notification calls với optional chaining
- Proper cleanup on component unmount

### ✅ **Debug-Friendly**
- Clear console logs với emojis
- Easy to track connection state
- Better development experience

## 📋 **Console Log Flow:**

### Before Fix:
```
🔌 Connecting to MQTT...
✅ MQTT Connected
🔌 Connecting to MQTT...  ← Duplicate!
✅ MQTT Connected         ← Duplicate!
```

### After Fix:
```
🔌 Connecting to MQTT...
✅ MQTT Connected         ← Single connection!
```

## 🔧 **Best Practices Applied:**

1. **Minimal Dependencies**: useEffect chỉ phụ thuộc vào những gì thực sự cần
2. **Ref Pattern**: Store functions trong useRef để tránh dependency issues  
3. **Cleanup Logic**: Proper cleanup với flags và disconnection
4. **Error Prevention**: Race condition handling
5. **Debug Logging**: Clear lifecycle tracking

**Result**: MQTT connection giờ stable, efficient và chỉ chạy đúng 1 lần! 🎉
