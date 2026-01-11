import React, { useState, useEffect } from 'react';
import api from '../../utils/api';

const TeacherDashboard = () => {
  const [stats, setStats] = useState({ totalStudents: 0, totalBatches: 0 });
  const [batches, setBatches] = useState([]);
  const [announcements, setAnnouncements] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [studentsRes, batchesRes, announcementsRes] = await Promise.all([
        api.get('/students'),
        api.get('/batches'),
        api.get('/announcements'),
      ]);

      setStats({
        totalStudents: studentsRes.data.length,
        totalBatches: batchesRes.data.length,
      });
      setBatches(batchesRes.data.slice(0, 5));
      setAnnouncements(announcementsRes.data.slice(0, 5));
    } catch (error) {
      console.error('Failed to fetch data:', error);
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

  return (
    <div className="space-y-6 fade-in" data-testid="teacher-dashboard">
      {/* Stats Grid */}
      <div className="grid grid-cols-2 gap-4">
        <div className="dashboard-card bg-gradient-to-br from-blue-50 to-blue-100 border border-blue-200">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 bg-blue-600 rounded-xl flex items-center justify-center">
              <i className="fas fa-user-graduate text-white text-xl"></i>
            </div>
            <div>
              <p className="text-sm text-gray-600">Total Students</p>
              <p className="text-2xl font-bold text-gray-900">{stats.totalStudents}</p>
            </div>
          </div>
        </div>

        <div className="dashboard-card bg-gradient-to-br from-purple-50 to-purple-100 border border-purple-200">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 bg-purple-600 rounded-xl flex items-center justify-center">
              <i className="fas fa-users text-white text-xl"></i>
            </div>
            <div>
              <p className="text-sm text-gray-600">My Batches</p>
              <p className="text-2xl font-bold text-gray-900">{stats.totalBatches}</p>
            </div>
          </div>
        </div>
      </div>

      {/* My Batches */}
      <div className="dashboard-card">
        <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2">
          <i className="fas fa-users"></i>
          My Batches
        </h3>
        {batches.length > 0 ? (
          <div className="space-y-3">
            {batches.map((batch) => (
              <div key={batch.id} className="p-4 bg-gray-50 rounded-lg border border-gray-200 hover:border-blue-300 transition-smooth">
                <div className="flex items-center justify-between mb-2">
                  <h4 className="font-semibold text-gray-900">{batch.name}</h4>
                  <span className={`badge status-${batch.status}`}>
                    {batch.status}
                  </span>
                </div>
                <p className="text-sm text-gray-600">Schedule: {batch.schedule}</p>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-center text-gray-500 py-6">No batches assigned</p>
        )}
      </div>

      {/* Recent Announcements */}
      <div className="dashboard-card">
        <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2">
          <i className="fas fa-bullhorn"></i>
          Recent Announcements
        </h3>
        {announcements.length > 0 ? (
          <div className="space-y-3">
            {announcements.map((announcement) => (
              <div key={announcement.id} className="p-4 bg-gray-50 rounded-lg border border-gray-200">
                <div className="flex items-center justify-between mb-2">
                  <h4 className="font-semibold text-gray-900">{announcement.title}</h4>
                  {announcement.priority === 'high' && (
                    <span className="badge bg-red-100 text-red-700 border-red-200">
                      <i className="fas fa-exclamation-circle"></i>
                      High
                    </span>
                  )}
                </div>
                <p className="text-sm text-gray-600">{announcement.message}</p>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-center text-gray-500 py-6">No announcements</p>
        )}
      </div>

      {/* Quick Actions */}
      <div className="dashboard-card">
        <h3 className="text-lg font-bold text-gray-900 mb-4">Quick Actions</h3>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
          <a href="/teacher/attendance" className="p-4 bg-gradient-to-br from-emerald-50 to-green-100 border border-emerald-200 rounded-lg text-center hover:shadow-md transition-smooth">
            <i className="fas fa-calendar-check text-2xl text-emerald-600 mb-2"></i>
            <p className="text-sm font-semibold text-gray-700">Mark Attendance</p>
          </a>
          <a href="/teacher/tests" className="p-4 bg-gradient-to-br from-blue-50 to-blue-100 border border-blue-200 rounded-lg text-center hover:shadow-md transition-smooth">
            <i className="fas fa-file-pen text-2xl text-blue-600 mb-2"></i>
            <p className="text-sm font-semibold text-gray-700">Create Test</p>
          </a>
          <a href="/teacher/materials" className="p-4 bg-gradient-to-br from-purple-50 to-purple-100 border border-purple-200 rounded-lg text-center hover:shadow-md transition-smooth">
            <i className="fas fa-folder-open text-2xl text-purple-600 mb-2"></i>
            <p className="text-sm font-semibold text-gray-700">Upload Material</p>
          </a>
        </div>
      </div>
    </div>
  );
};

export default TeacherDashboard;
