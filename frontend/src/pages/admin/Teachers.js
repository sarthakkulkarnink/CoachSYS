import React, { useState, useEffect } from 'react';
import api from '../../utils/api';

const Teachers = () => {
  const [teachers, setTeachers] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchTeachers();
  }, []);

  const fetchTeachers = async () => {
    try {
      const response = await api.get('/teachers');
      setTeachers(response.data);
    } catch (error) {
      console.error('Failed to fetch teachers:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div className="flex items-center justify-center min-h-[60vh]"><div className="spinner"></div></div>;

  return (
    <div className="space-y-6 fade-in" data-testid="teachers-page">
      <h1 className="text-2xl font-bold text-gray-900">Teachers</h1>
      <div className="dashboard-card">
        {teachers.length > 0 ? (
          <div className="grid md:grid-cols-2 gap-4">
            {teachers.map(teacher => (
              <div key={teacher.id} className="p-4 bg-gray-50 rounded-lg border border-gray-200">
                <h3 className="font-bold text-gray-900">{teacher.name}</h3>
                <p className="text-sm text-gray-600">Subject: {teacher.subject}</p>
                <p className="text-sm text-gray-600">Mobile: {teacher.mobile}</p>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-center text-gray-500 py-6">No teachers found</p>
        )}
      </div>
    </div>
  );
};

export default Teachers;
