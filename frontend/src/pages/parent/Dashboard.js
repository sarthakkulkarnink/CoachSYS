import React, { useState, useEffect } from 'react';
import api from '../../utils/api';

const ParentDashboard = () => {
  const [stats, setStats] = useState(null);
  const [student, setStudent] = useState(null);
  const [attendance, setAttendance] = useState([]);
  const [fees, setFees] = useState([]);
  const [testResults, setTestResults] = useState([]);
  const [announcements, setAnnouncements] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [statsRes, studentsRes, feesRes, testsRes, announcementsRes] = await Promise.all([
        api.get('/dashboard/stats'),
        api.get('/students'),
        api.get('/fees'),
        api.get('/tests/results/student/' + JSON.parse(localStorage.getItem('user')).linkedStudentId),
        api.get('/announcements'),
      ]);

      setStats(statsRes.data);
      setStudent(studentsRes.data[0]);
      setFees(feesRes.data);
      setTestResults(testsRes.data.slice(0, 5));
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

  const totalFee = fees.reduce((sum, f) => sum + f.totalAmount, 0);
  const paidFee = fees.reduce((sum, f) => sum + f.paidAmount, 0);
  const pendingFee = fees.reduce((sum, f) => sum + f.pendingAmount, 0);

  return (
    <div className="space-y-6 fade-in" data-testid="parent-dashboard">
      {/* Student Info Card */}
      <div className="dashboard-card bg-gradient-to-br from-blue-50 to-purple-50 border border-blue-200">
        <div className="flex items-center gap-4">
          <div className="w-16 h-16 bg-gradient-to-br from-blue-600 to-purple-600 rounded-full flex items-center justify-center text-white text-2xl font-bold">
            {student?.name?.charAt(0).toUpperCase()}
          </div>
          <div className="flex-1">
            <h2 className="text-xl font-bold text-gray-900">{student?.name}</h2>
            <p className="text-sm text-gray-600">Mobile: {student?.mobile}</p>
            <p className="text-sm text-gray-600">Email: {student?.email || 'N/A'}</p>
          </div>
          <span className={`badge status-${student?.status}`}>
            <i className="fas fa-circle text-xs"></i>
            {student?.status}
          </span>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="dashboard-card bg-gradient-to-br from-emerald-50 to-green-50 border border-emerald-200" data-testid="attendance-card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600 mb-1">Attendance</p>
              <p className="text-3xl font-bold text-emerald-700">
                {stats?.attendancePercentage || 0}%
              </p>
            </div>
            <div className="w-14 h-14 bg-emerald-500 rounded-xl flex items-center justify-center">
              <i className="fas fa-calendar-check text-white text-2xl"></i>
            </div>
          </div>
        </div>

        <div className="dashboard-card bg-gradient-to-br from-orange-50 to-amber-50 border border-orange-200" data-testid="pending-fee-card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600 mb-1">Pending Fee</p>
              <p className="text-3xl font-bold text-orange-700">
                ₹{pendingFee.toLocaleString()}
              </p>
            </div>
            <div className="w-14 h-14 bg-orange-500 rounded-xl flex items-center justify-center">
              <i className="fas fa-indian-rupee-sign text-white text-2xl"></i>
            </div>
          </div>
        </div>
      </div>

      {/* Fee Details */}
      <div className="dashboard-card">
        <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2">
          <i className="fas fa-wallet"></i>
          Fee Details
        </h3>
        <div className="space-y-3">
          {fees.map((fee) => (
            <div key={fee.id} className="p-4 bg-gray-50 rounded-lg border border-gray-200">
              <div className="flex items-center justify-between mb-2">
                <span className="font-semibold text-gray-900">Total: ₹{fee.totalAmount}</span>
                <span className={`badge status-${fee.status}`}>
                  {fee.status}
                </span>
              </div>
              <div className="grid grid-cols-2 gap-2 text-sm">
                <div>
                  <p className="text-gray-600">Paid</p>
                  <p className="font-semibold text-green-600">₹{fee.paidAmount}</p>
                </div>
                <div>
                  <p className="text-gray-600">Pending</p>
                  <p className="font-semibold text-orange-600">₹{fee.pendingAmount}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Recent Test Results */}
      <div className="dashboard-card">
        <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2">
          <i className="fas fa-file-pen"></i>
          Recent Test Results
        </h3>
        {testResults.length > 0 ? (
          <div className="space-y-3">
            {testResults.map((result) => (
              <div key={result.id} className="p-4 bg-gray-50 rounded-lg border border-gray-200">
                <div className="flex items-center justify-between mb-2">
                  <span className="font-semibold text-gray-900">{result.testName}</span>
                  <span className="text-sm text-gray-600">{result.testDate}</span>
                </div>
                <div className="grid grid-cols-2 gap-2 text-sm">
                  <div>
                    <p className="text-gray-600">Marks</p>
                    <p className="font-bold text-blue-600">{result.marksObtained}/{result.totalMarks}</p>
                  </div>
                  <div>
                    <p className="text-gray-600">Percentage</p>
                    <p className="font-bold text-blue-600">{result.percentage.toFixed(2)}%</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-center text-gray-500 py-6">No test results available</p>
        )}
      </div>

      {/* Announcements */}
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
                <p className="text-xs text-gray-400 mt-2">
                  {new Date(announcement.createdAt).toLocaleDateString()}
                </p>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-center text-gray-500 py-6">No announcements</p>
        )}
      </div>
    </div>
  );
};

export default ParentDashboard;
