import React, { useState, useEffect } from 'react';
import { apiClient } from '../../api/client';

const DeviceStatus = () => {
  const [deviceStatus, setDeviceStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [lastUpdate, setLastUpdate] = useState(null);

  const fetchDeviceStatus = async () => {
    try {
      const data = await apiClient('/auth/device-status');
      setDeviceStatus(data);
      setLastUpdate(new Date());
    } catch (err) {
      console.error('Failed to fetch device status:', err);
      setDeviceStatus({ device_online: false, status: 'error' });
      setLastUpdate(new Date());
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    // Fetch initial status
    fetchDeviceStatus();

    // Set up periodic status checks every 15 seconds
    const interval = setInterval(fetchDeviceStatus, 15000);

    return () => clearInterval(interval);
  }, []);

  if (loading) {
    return (
      <div className="flex items-center gap-2">
        <div className="w-2 h-2 bg-gray-400 rounded-full animate-pulse"></div>
        <span className="text-sm text-gray-500">Checking...</span>
      </div>
    );
  }

  const isOnline = deviceStatus?.device_online && deviceStatus?.status === 'online';

  return (
    <div className="flex flex-col items-end gap-1">
      <div className="flex items-center gap-2">
        <div 
          className={`w-3 h-3 rounded-full ${
            isOnline ? 'bg-green-500 animate-pulse' : 'bg-red-500'
          }`}
        ></div>
        <span className={`text-sm font-medium ${
          isOnline ? 'text-green-600' : 'text-red-600'
        }`}>
          {isOnline ? 'Online' : 'Offline'}
        </span>
      </div>
      <span className="text-xs text-gray-500">
        ESP32 Device
      </span>
    </div>
  );
};

export default DeviceStatus;
