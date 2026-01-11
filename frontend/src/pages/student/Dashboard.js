import React, { useState, useEffect } from 'react';
import api from '../../utils/api';

const StudentDashboard = () => {
  const [stats, setStats] = useState({});
  const [announcements, setAnnouncements] = useState([]);
  const [materials, setMaterials] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [announcementsRes, materialsRes] = await Promise.all([
        api.get('/announcements'),
        api.get('/materials'),
      ]);

      setAnnouncements(announcementsRes.data.slice(0, 5));
      setMaterials(materialsRes.data.slice(0, 5));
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
    <div className="space-y-6 fade-in" data-testid="student-dashboard">
      {/* Welcome Message */}
      <div className="dashboard-card bg-gradient-to-br from-blue-50 to-purple-50 border border-blue-200">
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Welcome to Your Dashboard!</h2>
        <p className="text-gray-600">Access your study materials, view announcements, and track your progress.</p>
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

      {/* Study Materials */}
      <div className="dashboard-card">
        <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2">
          <i className="fas fa-folder-open"></i>
          Study Materials
        </h3>
        {materials.length > 0 ? (
          <div className="space-y-3">
            {materials.map((material) => (
              <a
                key={material.id}
                href={`${process.env.REACT_APP_BACKEND_URL}${material.fileUrl}`}
                target="_blank"
                rel="noopener noreferrer"
                className="block p-4 bg-gray-50 rounded-lg border border-gray-200 hover:border-blue-300 hover:shadow-md transition-smooth"
              >
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center">
                    <i className="fas fa-file-pdf text-blue-600"></i>
                  </div>
                  <div className="flex-1">
                    <h4 className="font-semibold text-gray-900">{material.title}</h4>
                    <p className="text-sm text-gray-600">{material.description || 'No description'}</p>
                  </div>
                  <i className="fas fa-download text-blue-600"></i>
                </div>
              </a>
            ))}
          </div>
        ) : (
          <p className="text-center text-gray-500 py-6">No materials available</p>
        )}
      </div>
    </div>
  );
};

export default StudentDashboard;
