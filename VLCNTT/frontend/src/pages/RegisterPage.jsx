import React from 'react';
import Logo from '../assets/logo';
import { useAuth } from '../Auth';
import { useNavigate } from 'react-router-dom';
import { useRegister, useLogin } from '../api/hooks';
import { useNotification } from '../contexts/NotificationContext';

const RegisterPage = () => {
  const { register, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const registerMutation = useRegister();
  const loginMutation = useLogin();
  const { showSuccess, showError } = useNotification();
  
  const [email, setEmail] = React.useState('');
  const [password, setPassword] = React.useState('');
  const [confirmPassword, setConfirmPassword] = React.useState('');
  const [displayName, setDisplayName] = React.useState('');
  const [secretCode, setSecretCode] = React.useState('');
  const [error, setError] = React.useState(null);

  React.useEffect(() => {
    if (isAuthenticated) {
      navigate('/dashboard');
    }
  }, [isAuthenticated, navigate]);

  const handleRegister = async (e) => {
    e.preventDefault();
    setError(null);

    // Validate password match
    if (password !== confirmPassword) {
      setError('Passwords do not match');
      showError('Validation Error', 'Passwords do not match');
      return;
    }

    // Validate password strength
    if (password.length < 6) {
      setError('Password must be at least 6 characters long');
      showError('Validation Error', 'Password must be at least 6 characters long');
      return;
    }

    try {
      // First register the user
      const registerResult = await registerMutation.mutateAsync({ 
        email, 
        password, 
        display_name: displayName, 
        secret_code: secretCode 
      });
      console.log('Register result:', registerResult);

      // After successful registration, immediately login to ensure proper flow
      const loginResult = await loginMutation.mutateAsync({ 
        email, 
        password 
      });
      console.log('Auto-login result:', loginResult);
      
      const { access_token, refresh_token, secret_code } = loginResult;

      if (access_token) {
        localStorage.setItem('token', access_token);
      }
      if (refresh_token) {
        localStorage.setItem('refresh_token', refresh_token);
      }
      if (secret_code) {
        localStorage.setItem('secret_code', secret_code);
      }
      
      showSuccess('Registration successful!', 'Welcome to Pet Feeder');
      navigate('/dashboard');
    } catch (err) {
      console.error('Registration error:', err);
      const errorMessage = err.message || 'Registration failed';
      setError(errorMessage);
      showError('Registration failed', errorMessage);
    }
  };

  return (
    <div id="inside" className="w-full flex flex-col items-center justify-center mt-20 px-10">
      <div className="flex flex-col items-center mb-10">
        <div className="bg-[#22C55E] rounded-xl flex items-center justify-center w-20 h-20 mb-4">
          <Logo style={{ width: '100%', height: '100%' }} />
        </div>
        <h1 className="text-2xl font-bold text-black mb-2">GAY Pet Feeder</h1>
        <p className="text-gray-600 text-sm">Create your account</p>
      </div>
      <form className="w-full flex flex-col gap-4" onSubmit={handleRegister}>
        {error && (
          <div className="bg-red-100 text-red-700 rounded-xl px-4 py-2 mb-2 text-center text-sm font-medium">
            {error}
          </div>
        )}
        <div>
          <label htmlFor="displayName" className="block text-base font-medium text-gray-500 mb-1">Display Name (Optional)</label>
          <input
            id="displayName"
            name="displayName"
            type="text"
            autoComplete="name"
            placeholder="Your Name"
            className="block w-full rounded-xl bg-[#B0BAC3]/40 px-4 py-3 text-base text-gray-700 placeholder:text-gray-500 focus:outline-none"
            value={displayName}
            onChange={e => setDisplayName(e.target.value)}
            disabled={registerMutation.isPending}
          />
        </div>
        <div>
          <label htmlFor="secretCode" className="block text-base font-medium text-gray-500 mb-1">Product Secret Code</label>
          <input
            id="secretCode"
            name="secretCode"
            type="text"
            required
            placeholder="Enter your product secret code"
            className="block w-full rounded-xl bg-[#B0BAC3]/40 px-4 py-3 text-base text-gray-700 placeholder:text-gray-500 focus:outline-none"
            value={secretCode}
            onChange={e => setSecretCode(e.target.value)}
            disabled={registerMutation.isPending}
          />
          <div className="mt-1 mb-3 text-xs text-gray-500">
            This code came with your GAY Pet Feeder device
          </div>
        </div>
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
            disabled={registerMutation.isPending}
          />
        </div>
        <div>
          <label htmlFor="password" className="block text-base font-medium text-gray-500 mb-1">Password</label>
          <input
            id="password"
            name="password"
            type="password"
            required
            autoComplete="new-password"
            placeholder="••••••••"
            className="block w-full rounded-xl bg-[#B0BAC3]/40 px-4 py-3 text-base text-gray-700 placeholder:text-gray-500 focus:outline-none"
            value={password}
            onChange={e => setPassword(e.target.value)}
            disabled={registerMutation.isPending}
          />
        </div>
        <div>
          <label htmlFor="confirmPassword" className="block text-base font-medium text-gray-500 mb-1">Confirm Password</label>
          <input
            id="confirmPassword"
            name="confirmPassword"
            type="password"
            required
            autoComplete="new-password"
            placeholder="••••••••"
            className="block w-full rounded-xl bg-[#B0BAC3]/40 px-4 py-3 text-base text-gray-700 placeholder:text-gray-500 focus:outline-none"
            value={confirmPassword}
            onChange={e => setConfirmPassword(e.target.value)}
            disabled={registerMutation.isPending}
          />
          <div className="mt-1 mb-3 text-xs text-gray-500">
            Password must be at least 6 characters long
          </div>
        </div>
        <button
          type="submit"
          className="mt-6 mx-auto w-50 rounded-xl bg-[#F9ED32]/100 py-3 text-lg font-semibold text-black shadow hover:bg-[#f7e600] transition"
          disabled={registerMutation.isPending}
        >
          {registerMutation.isPending ? 'Creating Account...' : 'Create Account'}
        </button>
      </form>
      <div className="flex flex-col items-center w-full mt-8">
        <p className="text-sm text-gray-600">
          Already have an account?{' '}
          <button
            onClick={() => navigate('/login')}
            className="font-medium hover:underline"
            style={{ color: '#22C55E' }}
            disabled={registerMutation.isPending}
          >
            Sign in here
          </button>
        </p>
      </div>
    </div>
  );
};

export default RegisterPage;
