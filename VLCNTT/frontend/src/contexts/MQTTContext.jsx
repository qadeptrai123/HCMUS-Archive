import React, { createContext, useContext, useEffect, useState, useRef } from 'react';
import { mqttClient, MQTT_TOPICS } from '../services/mqttClient';
import { useQueryClient } from '@tanstack/react-query';
import { queryKeys } from '../api/hooks';
import { useNotification } from './NotificationContext';

const MQTTContext = createContext();

export { MQTTContext };

export const useMQTT = () => {
  const context = useContext(MQTTContext);
  if (!context) {
    throw new Error('useMQTT must be used within a MQTTProvider');
  }
  return context;
};

export const MQTTProvider = ({ children }) => {
  const [isConnected, setIsConnected] = useState(false);
  const [deviceStatus, setDeviceStatus] = useState({
    online: false,
    foodLevel: 0,
    waterLevel: 0,
    lastSeen: null,
    version: null
  });

  // Dashboard data từ MQTT
  const [dashboardData, setDashboardData] = useState({
    food: { remaining: 0, current: 0, status: 'Unknown', statusCurrent: 'Unknown' },
    water: { remaining: 0, current: 0, status: 'Unknown', statusCurrent: 'Unknown' },
    schedule: []
  });

  const queryClient = useQueryClient();
  const notificationRef = useRef();
  
  // Store notification functions in ref để tránh dependency issues
  const { showSuccess, showError, showInfo, showWarning } = useNotification();
  notificationRef.current = { showSuccess, showError, showInfo, showWarning };

  useEffect(() => {
    // Chỉ chạy 1 lần khi component mount
    let isSubscribed = true;
    
    // Connect to MQTT when component mounts
    const connectMQTT = async () => {
      if (!isSubscribed) return;
      
      try {
        console.log('🔌 Connecting to MQTT...');
        await mqttClient.connect();
        if (isSubscribed) {
          setIsConnected(true);
          console.log('✅ MQTT Connected');
        }
      } catch (error) {
        console.error('❌ Failed to connect to MQTT:', error);
        if (isSubscribed) {
          setIsConnected(false);
        }
      }
    };

    connectMQTT();

    // Subscribe to various MQTT topics
    const subscriptions = [];

    // Device status updates
    subscriptions.push(
      mqttClient.subscribe(MQTT_TOPICS.DEVICE_STATUS, (data) => {
        setDeviceStatus(prev => ({ ...prev, ...data }));
        // console.log(data)
        // Refresh dashboard data when device status changes
        queryClient.invalidateQueries({ queryKey: queryKeys.dashboardData });
      })
    );

    // Device online/offline status
    subscriptions.push(
        mqttClient.subscribe(MQTT_TOPICS.DEVICE_ONLINE, (data) => {
            setDeviceStatus(prev => ({ 
                ...prev, 
                online: data.online
            }));
        
        if (data.online) {
          notificationRef.current?.showSuccess('Device Connected', 'Pet feeder is now online');
        } else {
          notificationRef.current?.showWarning('Device Disconnected', 'Pet feeder went offline');
        }
      })
    );

    // Food level updates
    subscriptions.push(
      mqttClient.subscribe(MQTT_TOPICS.FOOD_LEVEL, (data) => {
        setDeviceStatus(prev => ({ 
          ...prev, 
          foodLevel: data.level 
        }));
        
        // Show warning if food is low
        if (data.level < 20) {
          notificationRef.current?.showWarning('Low Food Level', `Food level is at ${data.level}%`);
        }
        
        // Refresh dashboard data
        queryClient.invalidateQueries({ queryKey: queryKeys.dashboardData });
      })
    );

    // Dashboard data updates từ MQTT
    subscriptions.push(
      mqttClient.subscribe(MQTT_TOPICS.DASHBOARD_DATA, (data) => {
        setDashboardData(prev => ({
          ...prev,
          ...data,
          // Merge với device status real-time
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

    // Schedule data updates
    subscriptions.push(
      mqttClient.subscribe(MQTT_TOPICS.SCHEDULE_DATA, (data) => {
        setDashboardData(prev => ({
          ...prev,
          schedule: data.schedule || []
        }));
      })
    );

    // Water level updates
    subscriptions.push(
      mqttClient.subscribe(MQTT_TOPICS.WATER_LEVEL, (data) => {
        setDeviceStatus(prev => ({ 
          ...prev, 
          waterLevel: data.level 
        }));
        
        // Show warning if water is low
        if (data.level < 20) {
          notificationRef.current?.showWarning('Low Water Level', `Water level is at ${data.level}%`);
        }
        
        // Refresh dashboard data
        queryClient.invalidateQueries({ queryKey: queryKeys.dashboardData });
      })
    );

    // Feeding status updates
    subscriptions.push(
      mqttClient.subscribe(MQTT_TOPICS.FEED_STATUS, (data) => {
        setDeviceStatus(prev => ({ 
          ...prev, 
          isFeeding: data.isFeeding 
        }));
        
        if (data.isFeeding) {
          notificationRef.current?.showInfo('Feeding Started', 'Pet is being fed');
        }
      })
    );

    // Feeding complete notifications
    subscriptions.push(
      mqttClient.subscribe(MQTT_TOPICS.FEEDING_COMPLETE, (data) => {
        setDeviceStatus(prev => ({ 
          ...prev, 
          isFeeding: false 
        }));
        
        notificationRef.current?.showSuccess('Feeding Complete', `Fed ${data.amount}g of food`);
        
        // Refresh both dashboard and history data
        queryClient.invalidateQueries({ queryKey: queryKeys.dashboardData });
        queryClient.invalidateQueries({ queryKey: queryKeys.feedingHistory });
      })
    );

    // Error status notifications
    subscriptions.push(
      mqttClient.subscribe(MQTT_TOPICS.ERROR_STATUS, (data) => {
        notificationRef.current?.showError('Device Error', data.message || 'Unknown device error');
        
        // Refresh dashboard to show error status
        queryClient.invalidateQueries({ queryKey: queryKeys.dashboardData });
      })
    );

    // Cleanup function
    return () => {
      console.log('🔌 Cleaning up MQTT connection...');
      isSubscribed = false;
      
      // Unsubscribe from all topics
      subscriptions.forEach(unsubscribe => unsubscribe());
      
      // Disconnect MQTT client
      mqttClient.disconnect();
      setIsConnected(false);
      console.log('✅ MQTT Disconnected');
    };
  }, []); // Empty dependency array - chỉ chạy 1 lần

  // Function to publish feed command
  const publishFeedCommand = (device_id, amount = 2) => {
    // if (!isConnected) {
    //   notificationRef.current?.showError('Device Offline', 'Cannot send command. Device is not connected.');
    //   return false;
    // }

    const feedCommand = {
      action: 'feed',
      duration: amount,
      device_id: device_id,
      timestamp: new Date().toISOString(),
    };

    mqttClient.publish('app/feed', feedCommand);
    notificationRef.current?.showInfo('Command Sent', 'Feeding command sent to device');
    return true;
  };

  const publishWaterCommand = (device_id, amount = 3) => {
    // if (!isConnected) {
    //   notificationRef.current?.showError('Device Offline', 'Cannot send command. Device is not connected.');
    //   return false;
    // }

    const waterCommand = {
      action: 'water',
      duration: amount,
      device_id: device_id,
      timestamp: new Date().toISOString(),
    };

    mqttClient.publish('app/water', waterCommand);
    notificationRef.current?.showInfo('Command Sent', 'Watering command sent to device');
    return true;
  };

  // Function to publish device command
  const publishDeviceCommand = (command, params = {}) => {
    if (!isConnected) {
      notificationRef.current?.showError('Device Offline', 'Cannot send command. Device is not connected.');
      return false;
    }

    const deviceCommand = {
      command,
      params,
      timestamp: new Date().toISOString(),
    };

    mqttClient.publish('petfeeder/commands/device', deviceCommand);
    notificationRef.current?.showInfo('Command Sent', `${command} command sent to device`);
    return true;
  };

  const value = {
    isConnected,
    deviceStatus,
    dashboardData, // Expose dashboard data từ MQTT
    publishFeedCommand,
    publishWaterCommand,
    publishDeviceCommand,
    mqttClient, // Expose client for advanced usage
  };

  return (
    <MQTTContext.Provider value={value}>
      {children}
    </MQTTContext.Provider>
  );
};
