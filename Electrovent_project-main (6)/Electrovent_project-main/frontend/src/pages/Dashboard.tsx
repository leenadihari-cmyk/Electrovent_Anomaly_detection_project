import { useState, useEffect } from 'react';
import { StatCard } from '@/components/dashboard/StatCard';
import { MotorsTable } from '@/components/dashboard/MotorsTable';
import { motorsApi, dashboardApi, alertsApi } from '@/services/api';
import type { Motor, DashboardStats, Alert } from '@/types/motor';
import {
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  LineChart,
  Line,
} from 'recharts';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';

export default function Dashboard() {
  const [motors, setMotors] = useState<Motor[]>([]);
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        setError(null);
        const [motorsData, statsData, alertsData] = await Promise.all([
          motorsApi.getAll(),
          dashboardApi.getStats(),
          alertsApi.getAll(),
        ]);
        setMotors(motorsData);
        setStats(statsData);
        setAlerts(alertsData.slice(0, 5)); // Top 5 alerts
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load dashboard');
        console.error('Dashboard fetch error:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (error) {
    return (
      <div className="space-y-6">
        <h1 className="text-2xl font-bold text-foreground">Dashboard</h1>
        <p className="text-red-500">{error}</p>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="space-y-6">
        <h1 className="text-2xl font-bold text-foreground">Dashboard</h1>
        <p className="text-muted-foreground">Loading...</p>
      </div>
    );
  }

  // Prepare chart data
  const sensorData = motors.map(motor => ({
    name: motor.name.split(' ')[1],
    temperature: Math.round(motor.temperature * 10) / 10,
    vibration: Math.round(motor.vibration * 100) / 100 * 10, // Scale for visibility
    torque: Math.round(motor.torque),
  }));

  const fleetData = [
    { name: 'Healthy', value: stats?.healthy || 0, color: '#10b981' },
    { name: 'Warning', value: stats?.warning || 0, color: '#f59e0b' },
    { name: 'Critical', value: stats?.critical || 0, color: '#ef4444' },
  ];

  const filteredMotors = motors.filter(m =>
    m.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    m.location.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const activeAlerts = alerts.filter(a => a.ticketStatus === 'open');

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-foreground">Dashboard</h1>
        <p className="text-muted-foreground mt-1">
          Monitor your motor fleet health status
        </p>
      </div>

      {/* Stats Grid */}
      {stats && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard title="Total Motors" value={stats.total} />
          <StatCard title="Healthy" value={stats.healthy} variant="normal" />
          <StatCard title="Warning" value={stats.warning} variant="warning" />
          <StatCard title="Critical" value={stats.critical} variant="critical" />
        </div>
      )}

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Sensor Overview - 2 columns */}
        <div className="lg:col-span-2">
          <Card>
            <CardHeader>
              <CardTitle>Sensor Overview</CardTitle>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={sensorData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="temperature" fill="#ef4444" name="Temperature" />
                  <Bar dataKey="vibration" fill="#f59e0b" name="Vibration" />
                  <Bar dataKey="torque" fill="#3b82f6" name="Torque" />
                </BarChart>
              </ResponsiveContainer>
              <p className="text-xs text-muted-foreground mt-2">
                * Vibration values scaled ×10 for visibility
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Fleet Status - 1 column */}
        <div>
          <Card>
            <CardHeader>
              <CardTitle>Fleet Status</CardTitle>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={250}>
                <PieChart>
                  <Pie
                    data={fleetData}
                    cx="50%"
                    cy="50%"
                    innerRadius={60}
                    outerRadius={90}
                    paddingAngle={2}
                    dataKey="value"
                  >
                    {fleetData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
              <div className="mt-4 space-y-2 text-sm">
                <div className="flex items-center justify-between">
                  <span className="flex items-center gap-2">
                    <span className="w-3 h-3 bg-green-500 rounded-full"></span>
                    Healthy
                  </span>
                  <span className="font-semibold">{stats?.healthy || 0}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="flex items-center gap-2">
                    <span className="w-3 h-3 bg-amber-500 rounded-full"></span>
                    Warning
                  </span>
                  <span className="font-semibold">{stats?.warning || 0}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="flex items-center gap-2">
                    <span className="w-3 h-3 bg-red-500 rounded-full"></span>
                    Critical
                  </span>
                  <span className="font-semibold">{stats?.critical || 0}</span>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Motors Table and Active Alerts */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Motors Table - 2 columns */}
        <div className="lg:col-span-2">
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold">Motor Status</h2>
            </div>
            <div className="relative">
              <input
                type="text"
                placeholder="Search motors..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full px-4 py-2 border border-input rounded-lg bg-background"
              />
            </div>
            <MotorsTable motors={filteredMotors} />
          </div>
        </div>

        {/* Active Alerts - 1 column */}
        <div>
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <CardTitle>Active Alerts</CardTitle>
              <button className="text-sm text-primary hover:underline">
                View all
              </button>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {activeAlerts.length > 0 ? (
                  activeAlerts.map(alert => (
                    <div
                      key={alert.id}
                      className="p-3 border border-input rounded-lg bg-muted/50"
                    >
                      <p className="text-sm font-medium text-foreground">
                        {alert.alertType}
                      </p>
                      <p className="text-xs text-muted-foreground mt-1">
                        {alert.motorName}
                      </p>
                      <div className="flex items-center justify-between mt-2">
                        <span className="text-xs text-muted-foreground">
                          {new Date(alert.timestamp).toLocaleDateString()}
                        </span>
                        <span
                          className={`px-2 py-1 text-xs font-semibold rounded-full text-white ${
                            alert.severity === 'critical'
                              ? 'bg-red-500'
                              : alert.severity === 'warning'
                              ? 'bg-amber-500'
                              : 'bg-green-500'
                          }`}
                        >
                          {alert.severity}
                        </span>
                      </div>
                    </div>
                  ))
                ) : (
                  <p className="text-sm text-muted-foreground text-center py-4">
                    No active alerts
                  </p>
                )}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
