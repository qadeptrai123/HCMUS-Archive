import { useContext } from 'react';
import { MQTTContext } from '../contexts/MQTTContext.jsx';

/**
 * Hook để sử dụng MQTT context
 * @returns {object} MQTT context với isConnected, deviceStatus, và publishFeedCommand
 */
export const useMQTT = () => {
  const context = useContext(MQTTContext);
  if (!context) {
    throw new Error('useMQTT must be used within an MQTTProvider');
  }
  return context;
};

/**
 * Hook để lấy trạng thái kết nối MQTT
 * @returns {boolean} true nếu MQTT đã kết nối
 */
export const useMQTTConnection = () => {
  const { isConnected } = useMQTT();
  return isConnected;
};

/**
 * Hook để lấy trạng thái thiết bị từ MQTT
 * @returns {object} device status từ MQTT messages
 */
export const useDeviceStatus = () => {
  const { deviceStatus } = useMQTT();
  return deviceStatus;
};

/**
 * Hook để lấy dashboard data từ MQTT (thay thế HTTP API)
 * @returns {object} dashboard data từ MQTT real-time
 */
export const useDashboardData = () => {
  const { dashboardData } = useMQTT();
  return dashboardData;
};

/**
 * Hook để gửi lệnh cho thiết bị qua MQTT
 * @returns {function} publishFeedCommand function
 */
export const useFeedCommand = () => {
  const { publishFeedCommand } = useMQTT();
  return publishFeedCommand;
};

export const useWaterCommand = () => {
  const { publishWaterCommand } = useMQTT();
  return publishWaterCommand;
};

