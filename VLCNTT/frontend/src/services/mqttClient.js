// MQTT Client configuration
import mqtt from 'mqtt';

// MQTT Configuration
const MQTT_CONFIG = {
  host: '<MQTT_BROKER_URL>', // Hoặc địa chỉ MQTT broker của bạn
  port: 8884, // WebSocket port cho MQTT
  protocol: 'wss', // Sử dụng WebSocket Secure
  username: '<MQTT_USERNAME>', // Nếu có authentication
  password: '<MQTT_PASSWORD>', // Nếu có authentication
  url: 'ws://<MQTT_BROKER_URL>:8884/mqtt'
};

// Topics configuration
export const MQTT_TOPICS = {
  DEVICE_STATUS: 'app/device_status',
  FEED_STATUS: 'app/feed/status',
  FOOD_LEVEL: 'app/sensor/food',
  WATER_LEVEL: 'app/sensor/water',
  FEEDING_COMPLETE: 'app/feed/complete',
  DEVICE_ONLINE: 'app/device/online',
  DASHBOARD_DATA: 'app/dashboard/data', // Toàn bộ dashboard data
  SCHEDULE_DATA: 'app/schedule/data',   // Schedule data
  ERROR_STATUS: 'app/device/error',
};

class MQTTClient {
  constructor() {
    this.client = null;
    this.subscribers = new Map();
    this.isConnected = false;
  }

  connect() {
    if (this.client && this.isConnected) {
      return Promise.resolve();
    }

    return new Promise((resolve, reject) => {
      const brokerUrl = `${MQTT_CONFIG.protocol}://${MQTT_CONFIG.host}:${MQTT_CONFIG.port}/mqtt`;
      
      console.log('Connecting to MQTT broker:', brokerUrl);
      
      this.client = mqtt.connect(brokerUrl, {
        username: MQTT_CONFIG.username,
        password: MQTT_CONFIG.password,
        keepalive: 60,
        reconnectPeriod: 1000,
        clean: true,
      });

      this.client.on('connect', () => {
        console.log('MQTT connected successfully');
        this.isConnected = true;
        this.subscribeToTopics();
        resolve();
      });

      this.client.on('error', (error) => {
        console.error('MQTT connection error:', error);
        this.isConnected = false;
        reject(error);
      });

      this.client.on('close', () => {
        console.log('MQTT connection closed');
        this.isConnected = false;
      });

      this.client.on('message', (topic, message) => {
        this.handleMessage(topic, message);
      });
    });
  }

  subscribeToTopics() {
    if (!this.client || !this.isConnected) return;

    Object.values(MQTT_TOPICS).forEach(topic => {
      this.client.subscribe(topic, (error) => {
        if (error) {
          console.error(`Failed to subscribe to ${topic}:`, error);
        } else {
          console.log(`Subscribed to ${topic}`);
        }
      });
    });
  }

  handleMessage(topic, message) {
    try {
      const data = JSON.parse(message.toString());
      console.log(`MQTT Message received from ${topic}:`, data);
      
      // Notify all subscribers for this topic
      const topicSubscribers = this.subscribers.get(topic) || [];
      topicSubscribers.forEach(callback => {
        try {
          callback(data);
        } catch (error) {
          console.error('Error in MQTT subscriber callback:', error);
        }
      });
    } catch (error) {
      console.error('Error parsing MQTT message:', error);
    }
  }

  subscribe(topic, callback) {
    if (!this.subscribers.has(topic)) {
      this.subscribers.set(topic, []);
    }
    this.subscribers.get(topic).push(callback);

    // Return unsubscribe function
    return () => {
      const topicSubscribers = this.subscribers.get(topic);
      if (topicSubscribers) {
        const index = topicSubscribers.indexOf(callback);
        if (index > -1) {
          topicSubscribers.splice(index, 1);
        }
      }
    };
  }

  publish(topic, message) {
    if (!this.client || !this.isConnected) {
      console.warn('MQTT client not connected. Cannot publish message.');
      return;
    }

    const messageString = typeof message === 'string' ? message : JSON.stringify(message);
    this.client.publish(topic, messageString, (error) => {
      if (error) {
        console.error(`Failed to publish to ${topic}:`, error);
      } else {
        console.log(`Published to ${topic}:`, message);
      }
    });
  }

  disconnect() {
    if (this.client) {
      this.client.end();
      this.isConnected = false;
    }
  }
}

// Export singleton instance
export const mqttClient = new MQTTClient();
