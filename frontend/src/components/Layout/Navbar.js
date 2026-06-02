import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useNotifications } from '../../context/NotificationContext';

const Navbar = ({ onToggleSidebar, sidebarCollapsed }) => {
  const { user, logout } = useAuth();
  const { unreadCount } = useNotifications();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  return (
    <header className={`top-header ${sidebarCollapsed ? 'expanded' : ''}`}>
      <div className="d-flex align-items-center">
        <button 
          className="btn btn-link text-dark me-3 p-0" 
          onClick={onToggleSidebar}
          style={{ fontSize: '1.25rem' }}
        >
          <i className={`fas ${sidebarCollapsed ? 'fa-bars' : 'fa-bars'}`}></i>
        </button>
        <h5 className="mb-0 fw-bold text-primary">NGORA</h5>
      </div>

      <div className="d-flex align-items-center gap-3">
        {/* Notifications */}
        <div className="position-relative">
          <button className="btn btn-link text-dark position-relative p-0">
            <i className="fas fa-bell fs-5"></i>
            {unreadCount > 0 && (
              <span className="position-absolute top-0 start-100 translate-middle badge rounded-pill bg-danger">
                {unreadCount > 99 ? '99+' : unreadCount}
              </span>
            )}
          </button>
        </div>

        {/* User Profile */}
        <div className="dropdown">
          <button 
            className="btn btn-link text-dark dropdown-toggle d-flex align-items-center gap-2 text-decoration-none"
            data-bs-toggle="dropdown"
          >
            <div 
              className="rounded-circle bg-primary text-white d-flex align-items-center justify-content-center"
              style={{ width: 35, height: 35, fontSize: '0.875rem', fontWeight: 600 }}
            >
              {user?.first_name?.[0]}{user?.last_name?.[0]}
            </div>
            <span className="d-none d-md-block fw-medium">{user?.first_name} {user?.last_name}</span>
          </button>
          <ul className="dropdown-menu dropdown-menu-end">
            <li><Link className="dropdown-item" to="/dashboard"><i className="fas fa-user me-2"></i>Profile</Link></li>
            <li><Link className="dropdown-item" to="/dashboard"><i className="fas fa-cog me-2"></i>Settings</Link></li>
            <li><hr className="dropdown-divider" /></li>
            <li><button className="dropdown-item text-danger" onClick={handleLogout}><i className="fas fa-sign-out-alt me-2"></i>Logout</button></li>
          </ul>
        </div>
      </div>
    </header>
  );
};

export default Navbar;
