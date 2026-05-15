import React from 'react';
import Logo from '../assets/logo';
import { useAuth } from '../Auth';
import { useNavigate } from 'react-router-dom';
import { useLogin } from '../api/hooks';
import { useNotification } from '../contexts/NotificationContext';

const LoginPage = () => {
  const { login, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const loginMutation = useLogin();
  const { showSuccess, showError } = useNotification();
  
  const [email, setEmail] = React.useState('');
  const [password, setPassword] = React.useState('');
  const [error, setError] = React.useState(null);

  const handleLogin = async (e) => {
    e.preventDefault();
    setError(null);
    
    try {
      const result = await loginMutation.mutateAsync({ email, password });
      console.log('Login result:', result);
      const { access_token, refresh_token, secret_code } = result;

      if (access_token) {
        localStorage.setItem('token', access_token);
      }
      if (refresh_token) {
        localStorage.setItem('refresh_token', refresh_token);
      }
      if (secret_code) {
        localStorage.setItem('secret_code', secret_code);
      }
      
      // await login(result); // Update auth context
      showSuccess('Login successful!', 'Welcome back');
      navigate('/dashboard');
    } catch (err) {
      console.error('Login error:', err);
      const errorMessage = err.message || 'Login failed';
      setError(errorMessage);
      showError('Login failed', errorMessage);
    }
  };

  return (
      <div id="inside" className="w-full flex flex-col items-center justify-center mt-20 px-10">
        <div className="flex flex-col items-center mb-10">
          <div className="bg-[#22C55E] rounded-xl flex items-center justify-center w-20 h-20 mb-4">
            <Logo style={{ width: '100%', height: '100%' }} />
          </div>
          <h1 className="text-2xl font-bold text-black mb-2">GAY Pet Feeder</h1>
        </div>
        <form className="w-full flex flex-col gap-4" onSubmit={handleLogin}>
          {error && (
            <div className="bg-red-100 text-red-700 rounded-xl px-4 py-2 mb-2 text-center text-sm font-medium">
              {error}
            </div>
          )}
          <div>
            <label htmlFor="email" className="block text-base font-medium text-gray-500 mb-1">Email</label>
            <input
              id="email"
              name="email"
              type="email"
              required
              autoComplete="email"
              placeholder="nva.example@gmail.com"
              className="block w-full rounded-xl bg-[#B0BAC3]/40 px-4 py-3 text-base text-gray-700 placeholder:text-gray-500 focus:outline-none"
              value={email}
              onChange={e => setEmail(e.target.value)}
              disabled={loginMutation.isPending}
            />
          </div>
          <div>
            <label htmlFor="password" className="block text-base font-medium text-gray-500 mb-1">Password</label>
            <input
              id="password"
              name="password"
              type="password"
              required
              autoComplete="current-password"
              placeholder="••••••••"
              className="block w-full rounded-xl bg-[#B0BAC3]/40 px-4 py-3 text-base text-gray-700 placeholder:text-gray-500 focus:outline-none"
              value={password}
              onChange={e => setPassword(e.target.value)}
              disabled={loginMutation.isPending}
            />
            <div className="flex justify-end mt-1 mb-3">
              <a href="#" className="text-sm font-medium" style={{ color: '#22C55E' }}>
                Forgot password?
              </a>
            </div>
          </div>
          <button
            type="submit"
            className="mt-10 mx-auto w-50 rounded-xl bg-[#F9ED32]/100 py-3 text-lg font-semibold text-black shadow hover:bg-[#f7e600] transition"
            disabled={loginMutation.isPending}
          >
            {loginMutation.isPending ? 'Logging in...' : 'Login'}
          </button>
        </form>
        <div className="flex flex-col items-center w-full mt-8">
          <p className="text-sm text-gray-600">
            Don't have an account?{' '}
            <button
              onClick={() => navigate('/register')}
              className="font-medium hover:underline"
              style={{ color: '#22C55E' }}
              disabled={loginMutation.isPending}
            >
              Create one here
            </button>
          </p>
          <div className="flex items-center w-full mb-4">
          </div>
        </div>
      </div>
  );
};

export default LoginPage;
