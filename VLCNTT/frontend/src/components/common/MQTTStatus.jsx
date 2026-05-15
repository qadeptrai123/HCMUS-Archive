import React from 'react';
import { useMQTT } from '../../contexts/MQTTContext';

const MQTTStatus = () => {
  const { isConnected, deviceStatus } = useMQTT();

  return (
    <div className="flex items-center gap-2 text-sm">
      {/* MQTT Connection Status */}
      {/* <div className="flex items-center gap-1">
        <div className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'}`} />
        <span className={`text-xs ${isConnected ? 'text-green-600' : 'text-red-600'}`}>
          {isConnected ? 'Connected' : 'Disconnected'}
        </span>
      </div> */}

      {/* Device Status */}
    <div className="flex items-center gap-1">
        <div className={`w-2 h-2 rounded-full ${deviceStatus.online ? 'bg-green-500' : 'bg-red-400'}`} />
        <span className={`text-xs ${deviceStatus.online ? 'text-green-600' : 'text-red-600'}`}>
        {deviceStatus.online ? 'Machine Online' : 'Machine Offline'}
        </span>
    </div>
      
      {/* Feeding Status */}
      {/* {deviceStatus.isFeeding && (
        <div className="flex items-center gap-1">
          <div className="w-2 h-2 rounded-full bg-orange-500 animate-pulse" />
          <span className="text-xs text-orange-600">Feeding...</span>
        </div>
      )} */}
    </div>
  );
};

export default MQTTStatus;
