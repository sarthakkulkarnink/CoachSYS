import React from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const Sidebar = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const getMenuItems = () => {
    const baseRole = user.role === 'coaching_admin' ? 'admin' : user.role;
    
    const menus = {
      admin: [
        { path: '/admin/dashboard', icon: 'fa-home', label: 'Dashboard' },
        { path: '/admin/students', icon: 'fa-user-graduate', label: 'Students' },
        { path: '/admin/teachers', icon: 'fa-chalkboard-user', label: 'Teachers' },
        { path: '/admin/courses', icon: 'fa-book', label: 'Courses' },
        { path: '/admin/batches', icon: 'fa-users', label: 'Batches' },
        { path: '/admin/attendance', icon: 'fa-calendar-check', label: 'Attendance' },
        { path: '/admin/fees', icon: 'fa-indian-rupee-sign', label: 'Fees' },
        { path: '/admin/tests', icon: 'fa-file-pen', label: 'Tests' },
        { path: '/admin/announcements', icon: 'fa-bullhorn', label: 'Announcements' },
        { path: '/admin/materials', icon: 'fa-folder-open', label: 'Materials' },
      ],
      teacher: [
        { path: '/teacher/dashboard', icon: 'fa-home', label: 'Dashboard' },
        { path: '/teacher/students', icon: 'fa-user-graduate', label: 'Students' },
        { path: '/teacher/batches', icon: 'fa-users', label: 'Batches' },
        { path: '/teacher/attendance', icon: 'fa-calendar-check', label: 'Attendance' },
        { path: '/teacher/tests', icon: 'fa-file-pen', label: 'Tests' },
        { path: '/teacher/materials', icon: 'fa-folder-open', label: 'Materials' },
      ],
      student: [
        { path: '/student/dashboard', icon: 'fa-home', label: 'Dashboard' },
      ],
      parent: [
        { path: '/parent/dashboard', icon: 'fa-home', label: 'Dashboard' },
      ],
    };

    return menus[baseRole] || [];
  };

  return (
    <div className="sidebar hide-mobile">
      <div className="p-6 border-b border-gray-200">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gradient-to-br from-blue-600 to-purple-600 rounded-lg flex items-center justify-center">
            <i className="fas fa-graduation-cap text-white text-lg"></i>
          </div>
          <div>
            <h1 className="text-lg font-bold text-gray-900">Excellence</h1>
            <p className="text-xs text-gray-500">Coaching System</p>
          </div>
        </div>
      </div>

      <div className="p-4">
        <div className="mb-4 p-3 bg-gradient-to-r from-blue-50 to-purple-50 rounded-lg border border-blue-100">
          <p className="text-xs text-gray-600 mb-1">Logged in as</p>
          <p className="font-semibold text-gray-900 text-sm">{user?.name}</p>
          <p className="text-xs text-gray-500 mt-1 capitalize">
            {user?.role?.replace('_', ' ')}
          </p>
        </div>

        <nav className="space-y-1">
          {getMenuItems().map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                `flex items-center gap-3 px-4 py-3 rounded-lg transition-smooth ${isActive
                  ? 'bg-blue-600 text-white'
                  : 'text-gray-700 hover:bg-gray-100'
                }`
              }
              data-testid={`sidebar-${item.label.toLowerCase().replace(' ', '-')}`}
            >
              <i className={`fas ${item.icon} w-5`}></i>
              <span className="font-medium text-sm">{item.label}</span>
            </NavLink>
          ))}
        </nav>
      </div>

      <div className="mt-auto p-4 border-t border-gray-200">
        <button
          onClick={handleLogout}
          className="w-full flex items-center gap-3 px-4 py-3 text-red-600 hover:bg-red-50 rounded-lg transition-smooth"
          data-testid="logout-button"
        >
          <i className="fas fa-right-from-bracket w-5"></i>
          <span className="font-medium text-sm">Logout</span>
        </button>
      </div>
    </div>
  );
};

export default Sidebar;
