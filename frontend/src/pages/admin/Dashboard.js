import React, { useState, useEffect } from 'react';
import api from '../../utils/api';
import { Bar, Doughnut } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
} from 'chart.js';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
);

const AdminDashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await api.get('/dashboard/stats');
      setStats(response.data);
    } catch (error) {
      console.error('Failed to fetch stats:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="spinner"></div>
      </div>
    );
  }

  const revenueData = {
    labels: ['Collected', 'Pending'],
    datasets: [
      {
        data: [stats?.collectedRevenue || 0, stats?.pendingRevenue || 0],
        backgroundColor: ['#10b981', '#f59e0b'],
        borderWidth: 0,
      },
    ],
  };

  return (
    <div className="space-y-6 fade-in" data-testid="admin-dashboard">
      {/* Stats Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatCard
          icon="fa-user-graduate"
          label="Total Students"
          value={stats?.totalStudents || 0}
          color="blue"
        />
        <StatCard
          icon="fa-chalkboard-user"
          label="Teachers"
          value={stats?.totalTeachers || 0}
          color="purple"
        />
        <StatCard
          icon="fa-users"
          label="Batches"
          value={stats?.totalBatches || 0}
          color="teal"
        />
        <StatCard
          icon="fa-book"
          label="Courses"
          value={stats?.totalCourses || 0}
          color="orange"
        />
      </div>

      {/* Revenue Section */}
      <div className="grid md:grid-cols-3 gap-4">
        <div className="dashboard-card bg-gradient-to-br from-green-50 to-emerald-50 border border-green-100" data-testid="total-revenue-card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600 mb-1">Total Revenue</p>
              <p className="text-2xl md:text-3xl font-bold text-gray-900">
                ₹{(stats?.totalRevenue || 0).toLocaleString()}
              </p>
            </div>
            <div className="w-12 h-12 bg-green-500 rounded-xl flex items-center justify-center">
              <i className="fas fa-indian-rupee-sign text-white text-xl"></i>
            </div>
          </div>
        </div>

        <div className="dashboard-card bg-gradient-to-br from-emerald-50 to-green-50 border border-emerald-100" data-testid="collected-revenue-card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600 mb-1">Collected</p>
              <p className="text-2xl md:text-3xl font-bold text-emerald-700">
                ₹{(stats?.collectedRevenue || 0).toLocaleString()}
              </p>
            </div>
            <div className="w-12 h-12 bg-emerald-500 rounded-xl flex items-center justify-center">
              <i className="fas fa-check-circle text-white text-xl"></i>
            </div>
          </div>
        </div>

        <div className="dashboard-card bg-gradient-to-br from-orange-50 to-amber-50 border border-orange-100" data-testid="pending-revenue-card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600 mb-1">Pending</p>
              <p className="text-2xl md:text-3xl font-bold text-orange-700">
                ₹{(stats?.pendingRevenue || 0).toLocaleString()}
              </p>
            </div>
            <div className="w-12 h-12 bg-orange-500 rounded-xl flex items-center justify-center">
              <i className="fas fa-clock text-white text-xl"></i>
            </div>
          </div>
        </div>
      </div>

      {/* Chart */}
      <div className="dashboard-card">
        <h3 className="text-lg font-bold text-gray-900 mb-4">Revenue Overview</h3>
        <div className="max-w-xs mx-auto">
          <Doughnut data={revenueData} options={{ maintainAspectRatio: true }} />
        </div>
      </div>

      {/* Quick Actions */}
      <div className="dashboard-card">
        <h3 className="text-lg font-bold text-gray-900 mb-4">Quick Actions</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          <QuickAction icon="fa-user-plus" label="Add Student" to="/admin/students" />
          <QuickAction icon="fa-calendar-check" label="Mark Attendance" to="/admin/attendance" />
          <QuickAction icon="fa-indian-rupee-sign" label="Record Payment" to="/admin/fees" />
          <QuickAction icon="fa-bullhorn" label="New Announcement" to="/admin/announcements" />
        </div>
      </div>
    </div>
  );
};

const StatCard = ({ icon, label, value, color }) => {
  const colorClasses = {
    blue: 'from-blue-500 to-blue-600',
    purple: 'from-purple-500 to-purple-600',
    teal: 'from-teal-500 to-teal-600',
    orange: 'from-orange-500 to-orange-600',
  };

  return (
    <div className="dashboard-card card-hover" data-testid={`stat-${label.toLowerCase().replace(' ', '-')}`}>
      <div className="flex items-center gap-3">
        <div className={`w-12 h-12 bg-gradient-to-br ${colorClasses[color]} rounded-xl flex items-center justify-center flex-shrink-0`}>
          <i className={`fas ${icon} text-white text-lg`}></i>
        </div>
        <div className="flex-1 min-w-0">
          <p className="text-xs text-gray-600 mb-1 truncate">{label}</p>
          <p className="text-2xl font-bold text-gray-900">{value}</p>
        </div>
      </div>
    </div>
  );
};

const QuickAction = ({ icon, label, to }) => {
  return (
    <a
      href={to}
      className="p-4 bg-gradient-to-br from-gray-50 to-gray-100 hover:from-blue-50 hover:to-blue-100 border border-gray-200 hover:border-blue-300 rounded-lg transition-smooth text-center"
      data-testid={`quick-action-${label.toLowerCase().replace(' ', '-')}`}
    >
      <i className={`fas ${icon} text-2xl text-gray-700 mb-2`}></i>
      <p className="text-xs font-semibold text-gray-700">{label}</p>
    </a>
  );
};

export default AdminDashboard;
