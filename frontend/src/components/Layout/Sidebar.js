import React from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';

const Sidebar = ({ collapsed }) => {
  const { hasRole } = useAuth();
  const location = useLocation();

  const menuItems = [
    { section: 'Main', items: [
      { path: '/dashboard', label: 'Dashboard', icon: 'fa-tachometer-alt', roles: [] },
    ]},
    { section: 'HR', items: [
      { path: '/employees', label: 'Employees', icon: 'fa-users', roles: ['hr_officer', 'hr_manager', 'admin'] },
    ]},
    { section: 'Attendance', items: [
      { path: '/attendance/check-in', label: 'Check In/Out', icon: 'fa-clock', roles: [] },
      { path: '/attendance/logs', label: 'Attendance Logs', icon: 'fa-list-alt', roles: ['supervisor', 'director', 'hr_manager', 'admin'] },
      { path: '/attendance/offices', label: 'Office Map', icon: 'fa-map-marker-alt', roles: [] },
    ]},
    { section: 'Reports', items: [
      { path: '/reports', label: 'Reports', icon: 'fa-file-alt', roles: [] },
    ]},
    { section: 'Activities', items: [
      { path: '/activities', label: 'Activities', icon: 'fa-tasks', roles: [] },
    ]},
    { section: 'Finance', items: [
      { path: '/payments', label: 'Payments', icon: 'fa-money-bill-wave', roles: ['finance_manager', 'director', 'ceo', 'admin'] },
      { path: '/budget', label: 'Budget', icon: 'fa-chart-pie', roles: ['finance_manager', 'director', 'ceo', 'admin'] },
    ]},
    { section: 'Vehicles', items: [
      { path: '/vehicles', label: 'Fleet', icon: 'fa-car', roles: [] },
      { path: '/vehicles/assign', label: 'Assignments', icon: 'fa-route', roles: ['supervisor', 'admin'] },
    ]},
  ];

  const isActive = (path) => location.pathname.startsWith(path);

  return (
    <aside className={`sidebar ${collapsed ? 'collapsed' : ''}`}>
      <div className="sidebar-header d-flex align-items-center gap-2">
        <i className="fas fa-building logo-icon fs-4"></i>
        {!collapsed && <h4 className="mb-0">NGORA</h4>}
      </div>

      <nav className="sidebar-menu">
        {menuItems.map((section, idx) => {
          const visibleItems = section.items.filter(item => 
            item.roles.length === 0 || item.roles.some(role => hasRole(role))
          );

          if (visibleItems.length === 0) return null;

          return (
            <React.Fragment key={idx}>
              {!collapsed && (
                <div className="menu-section">{section.section}</div>
              )}
              {visibleItems.map((item, itemIdx) => (
                <NavLink
                  key={itemIdx}
                  to={item.path}
                  className={`menu-item ${isActive(item.path) ? 'active' : ''}`}
                  title={collapsed ? item.label : ''}
                >
                  <i className={`fas ${item.icon}`}></i>
                  {!collapsed && <span>{item.label}</span>}
                </NavLink>
              ))}
            </React.Fragment>
          );
        })}
      </nav>
    </aside>
  );
};

export default Sidebar;
