import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import DashboardPage from './pages/DashboardPage';
import AppLayout from './components/layout/AppLayout';
import Settings from './pages/Settings';
import History from './pages/History';
import Statistics from './pages/Statistics';
import { AuthProvider, useAuth } from './Auth';
import { NotificationProvider } from './contexts/NotificationContext';
import { MQTTProvider } from './contexts/MQTTContext';
import './App.css';

// Protected Route Component
const ProtectedRoute = ({ children }) => {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? children : <Navigate to="/login" />;
};

// Auth Route Component (redirects authenticated users to dashboard)
const AuthRoute = ({ children }) => {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? <Navigate to="/dashboard" /> : children;
};

function App() {
  return (
    <NotificationProvider>
      <MQTTProvider>
        <div className="w-full" style={{height: '100vh', display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
          <Routes>
          <Route path="/login" element={
            <AuthProvider>
              <AuthRoute>
                <LoginPage />
              </AuthRoute>
            </AuthProvider>
          } />
          <Route path="/register" element={
            <AuthProvider>
              <AuthRoute>
                <RegisterPage />
              </AuthRoute>
            </AuthProvider>
          } />
          <Route
            path="/dashboard"
            element={
              <AppLayout>
                <ProtectedRoute>
                  <DashboardPage />
                </ProtectedRoute>
              </AppLayout>
            }
          />
          <Route
            path="/settings"
            element={
              <AppLayout>
                <ProtectedRoute>
                  <Settings />
                </ProtectedRoute>
              </AppLayout>
            }
          />
          {/* <Route path="/history"
            element={
              <AppLayout>
                <ProtectedRoute>
                  <History />
                </ProtectedRoute>
              </AppLayout>
            }
          /> */}
          <Route path="/statistics"
            element={
              <AppLayout>
                <ProtectedRoute>
                  <Statistics />
                </ProtectedRoute>
              </AppLayout>
            }
          />
          <Route path="*" element={
            <AuthProvider>
              <Navigate to="/login" />
            </AuthProvider>
          } />
          </Routes>
        </div>
      </MQTTProvider>
    </NotificationProvider>
  );
}export default App;
