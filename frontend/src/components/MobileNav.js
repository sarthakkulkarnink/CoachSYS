import React from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const MobileNav = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const getNavItems = () => {
    const baseRole = user.role === 'coaching_admin' ? 'admin' : user.role;
    
    const navs = {
      admin: [
        { path: '/admin/dashboard', icon: 'fa-home', label: 'Home' },
        { path: '/admin/students', icon: 'fa-user-graduate', label: 'Students' },
        { path: '/admin/fees', icon: 'fa-indian-rupee-sign', label: 'Fees' },
        { path: '/admin/tests', icon: 'fa-file-pen', label: 'Tests' },
      ],
      teacher: [
        { path: '/teacher/dashboard', icon: 'fa-home', label: 'Home' },
        { path: '/teacher/students', icon: 'fa-user-graduate', label: 'Students' },
        { path: '/teacher/attendance', icon: 'fa-calendar-check', label: 'Attendance' },
        { path: '/teacher/tests', icon: 'fa-file-pen', label: 'Tests' },
      ],
      student: [
        { path: '/student/dashboard', icon: 'fa-home', label: 'Home' },
      ],
      parent: [
        { path: '/parent/dashboard', icon: 'fa-home', label: 'Home' },
      ],
    };

    return navs[baseRole] || [];
  };

  return (
    <div className="hide-desktop fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 mobile-nav z-40">
      <div className="flex justify-around items-center h-16">
        {getNavItems().map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) =>
              `flex flex-col items-center justify-center flex-1 h-full transition-smooth ${isActive ? 'text-blue-600' : 'text-gray-600'
              }`
            }
            data-testid={`mobile-nav-${item.label.toLowerCase()}`}
          >
            <i className={`fas ${item.icon} text-lg mb-1`}></i>
            <span className="text-xs font-medium">{item.label}</span>
          </NavLink>
        ))}
        <button
          onClick={handleLogout}
          className="flex flex-col items-center justify-center flex-1 h-full text-red-600 transition-smooth"
          data-testid="mobile-nav-logout"
        >
          <i className="fas fa-right-from-bracket text-lg mb-1"></i>
          <span className="text-xs font-medium">Logout</span>
        </button>
      </div>
    </div>
  );
};

export default MobileNav;
