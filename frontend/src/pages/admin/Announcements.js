import React, { useState, useEffect } from 'react';
import api from '../../utils/api';

const Announcements = () => {
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const endpoint = '/announcements';
      const response = await api.get(endpoint);
      setData(response.data);
    } catch (error) {
      console.error('Failed to fetch data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div className="flex items-center justify-center min-h-[60vh]"><div className="spinner"></div></div>;

  return (
    <div className="space-y-6 fade-in" data-testid="announcements-page">
      <h1 className="text-2xl font-bold text-gray-900">Announcements</h1>
      <div className="dashboard-card">
        {data.length > 0 ? (
          <div className="space-y-3">
            {data.map(item => (
              <div key={item.id} className="p-4 bg-gray-50 rounded-lg border border-gray-200">
                <p className="font-semibold text-gray-900">{item.name || item.title || 'Item'}</p>
                <p className="text-sm text-gray-600">ID: {item.id}</p>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-center text-gray-500 py-6">No data available</p>
        )}
      </div>
    </div>
  );
};

export default Announcements;
