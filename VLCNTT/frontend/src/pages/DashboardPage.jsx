import React, { useState } from 'react';
import { useAuth } from '../Auth';
import { useNavigate } from 'react-router-dom';
import { useNotification } from '../contexts/NotificationContext';
import { useMQTT, useDeviceStatus, useDashboardData } from '../hooks/useMQTT.js';
import Navbar from '../components/common/Navbar';
import DeviceStatus from '../components/common/DeviceStatus';
import Food from '../assets/food';
import Water from '../assets/water';
import FoodManual from '../assets/foodmanual';
import WaterManual from '../assets/watermanual';

const mockDashboard = {
  food: { remaining: 75, current: 0.2, status: 'Good', statusCurrent: 'Bad' },
  water: { remaining: 60, current: 30, status: 'Normal', statusCurrent: 'Bad' },
};

const mockSchedule = [
  { time: '07:00', label: 'Breakfast', type: 'Daily' },
  { time: '07:00', label: 'Breakfast', type: 'Daily' },
  { time: '07:00', label: 'Breakfast', type: '21/07/2025' },
  { time: '07:00', label: 'Breakfast', type: '02/08/2025' },
];

const DashboardPage = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const { showSuccess, showError } = useNotification();

  // MQTT hooks - dashboard data hoàn toàn real-time
  const { isConnected, publishFeedCommand, publishWaterCommand, publishDeviceCommand } = useMQTT();
  const deviceStatus = useDeviceStatus();
  // const dashboardData = useDashboardData(); // Lấy từ MQTT thay vì HTTP

  const [mode, setMode] = useState('Auto');

  // Không cần merge với API data nữa, chỉ dùng MQTT data
  const dashboard = {
    food: {
      remaining: deviceStatus.remaining_food == 1 ? "Good" : "Bad" || "Bad",
      current: parseInt(Math.max(deviceStatus.current_food, 0)) || 0,
      status: deviceStatus.status_food || 'Unknown',
      statusCurrent: deviceStatus.statusCurrent_food || 'Unknown'
    },
    water: {
      remaining: deviceStatus.remaining_water || 0,
      current: deviceStatus.current_water || 0,
      status: deviceStatus.status_water || 'Unknown',
      statusCurrent: deviceStatus.statusCurrent_water || 'Unknown'
    },
    device_id: deviceStatus.device_id || 'Unknown'
  };

  const schedule = mockSchedule;

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  // Feed pet handler - chỉ dùng MQTT
  const handleFeedNow = async () => {
    if (isConnected && deviceStatus.online) {
      const success = publishFeedCommand(dashboard.device_id, 2); // Feed 30 seconds
      if (success) {
        showSuccess('Pet fed successfully!', 'Feed command sent to device');
        return;
      }
    }
    
    // Hiển thị lỗi nếu không kết nối MQTT
    showError('Cannot feed pet', 'Device is not connected or MQTT is offline');
  };
  // Provide water handler - qua MQTT
  const handleProvideWater = async () => {
    if (isConnected && deviceStatus.online) {
      // Gửi lệnh cung cấp nước qua MQTT
      const success = publishWaterCommand(dashboard.device_id, 3); // Provide 30 seconds of water
      if (success) {
        showSuccess('Water provided!', 'Water command sent to device');
        return;
      }
    }
    
    showError('Cannot provide water', 'Device is not connected or MQTT is offline');
  };

  return (
    <div className="w-full min-h-screen bg-[#F3F4F6]">
      <div className="max-w-md mx-auto pt-6 pb-4 px-2">
        <div className="flex items-center justify-between mb-1">
          <h1 className="text-3xl font-bold text-black">Dashboard</h1>
          {/* <DeviceStatus /> */}
        </div>
        <p className="text-gray-500 mb-4">Manage you pet’s feeding smartly</p>
        {/* Food & Water Cards */}
        <div className="grid grid-cols-2 gap-4 mb-4">
          {/* Food Remaining */}
          <div className="bg-white rounded-xl shadow p-4 flex flex-col gap-2 min-h-[120px] justify-between">
            <div>
              <div className="flex items-center gap-2 mb-2">
                <span className="w-6 h-6"><Food /></span>
                <span className="font-semibold text-sm text-gray-700">Remaining food</span>
              </div>
              <div className="flex items-center gap-2 mt-1">
                {dashboard.food.remaining === 'Good' ? (<span className="text-3xl font-bold text-[#22C55E]">{dashboard.food.remaining}</span>) : (<span className="text-3xl font-bold text-[#EE1C25]">{dashboard.food.remaining}</span>)}
              </div>
            </div>
            {/* <div className="flex items-center gap-2">
              <span className={`px-2 py-1 rounded-full text-xs font-semibold ${dashboard.food.status === 'Good' ? 'bg-[#22C55E] text-white' : 'bg-[#F9ED32] text-black'}`}>{dashboard.food.status}</span>
            </div> */}
          </div>
          {/* Food Current */}
          <div className="bg-white rounded-xl shadow p-4 flex flex-col gap-2 min-h-[120px] justify-between">
            <div>
              <div className="flex items-center gap-2 mb-2">
                <span className="w-6 h-6"><Food /></span>
                <span className="font-semibold text-sm text-gray-700">Current food</span>
              </div>
              <div className="flex items-center gap-2 mt-1">
                <span className="text-3xl font-bold text-[#F9A825]">{dashboard.food.current} g</span>
              </div>
            </div>
            {/* <div className="flex items-center gap-2"> */}
              {/* <span className={`px-2 py-1 rounded-full text-xs font-semibold ${dashboard.food.statusCurrent === 'Good' ? 'bg-[#22C55E] text-white' : 'bg-[#F9ED32] text-black'}`}>{dashboard.food.statusCurrent}</span> */}
            {/* </div> */}
          </div>
          {/* Water Remaining */}
          <div className="bg-white rounded-xl shadow p-4 flex flex-col gap-2 min-h-[120px] justify-between">
            <div>
              <div className="flex items-center gap-2 mb-2">
                <span className="w-6 h-6"><Water /></span>
                <span className="font-semibold text-sm text-gray-700">Remaining water</span>
              </div>
              <div className="flex items-center gap-2 mt-1">
                <span className="text-3xl font-bold text-[#00BCD4]">{dashboard.water.remaining}%</span>
              </div>
            </div>
            {/* <div className="flex items-center gap-2"> */}
              {/* <span className={`px-2 py-1 rounded-full text-xs font-semibold ${
                dashboard.water.status === 'Good' ? 'bg-[#22C55E] text-white' : 'bg-[#F9ED32] text-black'}`}>
                  {dashboard.water.status}
              </span> */}
            {/* </div> */}
          </div>
          {/* Water Current */}
          <div className="bg-white rounded-xl shadow p-4 flex flex-col gap-2 min-h-[120px] justify-between">
            <div>
              <div className="flex items-center gap-2 mb-2">
                <span className="w-6 h-6"><Water /></span>
                <span className="font-semibold text-sm text-gray-700">Current water</span>
              </div>
              <div className="flex items-center gap-2 mt-1 ">
                <span className="text-3xl font-bold text-[#00BCD4]">{dashboard.water.current}ml</span>
              </div>
            </div>
            {/* <div className="flex items-center gap-2">
              <span className={`px-2 py-1 rounded-full text-xs font-semibold ${dashboard.water.statusCurrent === 'Good' ? 'bg-[#22C55E] text-white' : 'bg-[#F9ED32] text-black'}`}>{dashboard.water.statusCurrent}</span>
            </div> */}
          </div>
        </div>
        {/* Feeding Control */}
        <div className="bg-white rounded-xl shadow p-4 mb-4">
          <h2 className="text-xl font-bold text-black mb-1">Feeding Control</h2>
          <p className="text-gray-500 mb-3">Manage feeding manually</p>
          {/* <div className="flex gap-2 mb-3">
            <button
              className={`flex-1 py-2 rounded-lg font-semibold ${mode === 'Manual' ? 'bg-[#22C55E] text-white' : 'bg-white text-black border'} transition`}
            >Manual</button>
          </div> */}
          
              <div className="text-gray-700 font-semibold mb-2">Feed immediately</div>
              {/* Feed Now Card */}
              <div className="bg-white border rounded-xl shadow-sm p-4 mb-4 flex flex-col items-center border-gray-400">
                <span className="mb-2 w-10">
                  {/* Replace with your food icon */}
                  <FoodManual />
                </span>
                <div className="text-gray-500 mb-2 text-center">Feed your pet immediately</div>
                <button
                  className="bg-[#22C55E] text-white font-semibold rounded-lg px-6 py-2 mt-1"
                  onClick={handleFeedNow}
                >Feed now</button>
              </div>
              {/* Provide Water Card */}
              <div className="bg-white border rounded-xl shadow-sm p-4 mb-2 flex flex-col items-center  border-gray-400">
                <span className="mb-2 w-10">
                  {/* Replace with your water icon */}
                  <WaterManual/>
                </span>
                <div className="text-gray-500 mb-2 text-center">Provide drinking water for your pet now</div>
                <button
                  className="bg-[#22C55E] text-white font-semibold rounded-lg px-6 py-2 mt-1"
                  onClick={handleProvideWater}
                >Provide water now</button>
              </div>
           
        </div>
      </div>
    </div>
  );
};

export default DashboardPage;
