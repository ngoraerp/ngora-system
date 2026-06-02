import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { toast } from 'react-toastify';

const Login = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [showReset, setShowReset] = useState(false);
  const [resetEmail, setResetEmail] = useState('');
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      await login(email, password);
      toast.success('Login successful!');
      navigate('/dashboard');
    } catch (error) {
      toast.error(error.response?.data?.error || 'Login failed. Please check your credentials.');
    } finally {
      setLoading(false);
    }
  };

  const handleResetRequest = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      // API call would go here
      toast.success('Password reset instructions sent to your email');
      setShowReset(false);
    } catch (error) {
      toast.error('Failed to send reset request');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-page">
      <div className="login-card">
        <div className="logo">
          <i className="fas fa-building fs-1 text-primary mb-3"></i>
          <h2>NGORA System</h2>
          <p className="text-muted">Enterprise Management Platform</p>
        </div>

        {!showReset ? (
          <form onSubmit={handleSubmit}>
            <div className="mb-3">
              <label className="form-label fw-medium">Email Address</label>
              <div className="input-group">
                <span className="input-group-text"><i className="fas fa-envelope"></i></span>
                <input
                  type="email"
                  className="form-control"
                  placeholder="Enter your email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                />
              </div>
            </div>

            <div className="mb-4">
              <label className="form-label fw-medium">Password</label>
              <div className="input-group">
                <span className="input-group-text"><i className="fas fa-lock"></i></span>
                <input
                  type="password"
                  className="form-control"
                  placeholder="Enter your password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />
              </div>
            </div>

            <button 
              type="submit" 
              className="btn btn-primary w-100 py-2 fw-medium"
              disabled={loading}
            >
              {loading ? (
                <><span className="loading-spinner me-2"></span>Signing in...</>
              ) : (
                <><i className="fas fa-sign-in-alt me-2"></i>Sign In</>
              )}
            </button>

            <div className="text-center mt-3">
              <button 
                type="button" 
                className="btn btn-link text-decoration-none"
                onClick={() => setShowReset(true)}
              >
                Forgot password?
              </button>
            </div>
          </form>
        ) : (
          <form onSubmit={handleResetRequest}>
            <div className="mb-3">
              <label className="form-label fw-medium">Email Address</label>
              <input
                type="email"
                className="form-control"
                placeholder="Enter your email"
                value={resetEmail}
                onChange={(e) => setResetEmail(e.target.value)}
                required
              />
            </div>

            <button 
              type="submit" 
              className="btn btn-primary w-100 py-2 fw-medium"
              disabled={loading}
            >
              {loading ? 'Sending...' : 'Send Reset Link'}
            </button>

            <div className="text-center mt-3">
              <button 
                type="button" 
                className="btn btn-link text-decoration-none"
                onClick={() => setShowReset(false)}
              >
                Back to login
              </button>
            </div>
          </form>
        )}

        <div className="text-center mt-4">
          <small className="text-muted">
            <i className="fas fa-shield-alt me-1"></i>
            Secured with JWT Authentication
          </small>
        </div>
      </div>
    </div>
  );
};

export default Login;
