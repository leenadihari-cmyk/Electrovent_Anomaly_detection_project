import { useState, useEffect, useMemo } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { ArrowLeft, Thermometer, Activity, MapPin, Clock, Gauge } from 'lucide-react';
import { MotorChart } from '@/components/motor/MotorChart';
import { AnomalyList } from '@/components/motor/AnomalyList';
import { motorsApi } from '@/services/api';
import { cn } from '@/lib/utils';
import type { Motor, MotorReading, Anomaly, MotorStatus } from '@/types/motor';

const statusConfig: Record<MotorStatus, { label: string; className: string }> = {
  normal: { label: 'Normal', className: 'status-normal' },
  warning: { label: 'Warning', className: 'status-warning' },
  critical: { label: 'Critical', className: 'status-critical' },
};

function formatDate(dateString: string): string {
  return new Date(dateString).toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

export default function MotorDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const [motor, setMotor] = useState<Motor | null>(null);
  const [readings, setReadings] = useState<MotorReading[]>([]);
  const [anomalies, setAnomalies] = useState<Anomaly[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      if (!id) return;
      try {
        setLoading(true);
        setError(null);
        const [motorData, readingsData, anomaliesData] = await Promise.all([
          motorsApi.getById(id),
          motorsApi.getReadings(id),
          motorsApi.getAnomalies(id)
        ]);
        setMotor(motorData);
        setReadings(readingsData);
        setAnomalies(anomaliesData);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load motor details');
        console.error('Motor detail fetch error:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [id]);

  if (error) {
    return (
      <div className="text-center py-12">
        <p className="text-red-500 mb-4">{error}</p>
        <Button variant="outline" onClick={() => navigate('/dashboard')}>
          Back to Dashboard
        </Button>
      </div>
    );
  }

  if (loading || !motor) {
    return (
      <div className="text-center py-12">
        <p className="text-muted-foreground">Loading...</p>
        <Button variant="outline" className="mt-4" onClick={() => navigate('/dashboard')}>
          Back to Dashboard
        </Button>
      </div>
    );
  }

  const status = statusConfig[motor.status];
  const currentReading = readings[readings.length - 1] || {
    timestamp: '',
    temperature: 0,
    vibration: 0,
    torque: 0
  };

  return (
    <div className="space-y-6">
      <Button variant="ghost" onClick={() => navigate('/dashboard')}>
        <ArrowLeft className="h-4 w-4 mr-2" />
        Back to Dashboard
      </Button>

      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">{motor.name}</h1>
          <div className="flex items-center gap-4 mt-2 text-muted-foreground text-sm">
            <span className="flex items-center gap-1">
              <MapPin className="h-4 w-4" />
              {motor.location}
            </span>
            {motor.type && <span>• {motor.type}</span>}
          </div>
        </div>
        <Badge className={cn('text-sm px-3 py-1', status.className)}>
          {status.label}
        </Badge>
      </div>

      {/* Current Readings */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card className="shadow-card">
          <CardContent className="p-4">
            <div className="flex items-center gap-3">
              <div className="h-10 w-10 rounded-lg bg-accent flex items-center justify-center">
                <Thermometer className="h-5 w-5 text-primary" />
              </div>
              <div>
                <p className="text-sm text-muted-foreground">Temperature</p>
                <p className="text-xl font-bold">{currentReading.temperature?.toFixed(1) || '—'}°C</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="shadow-card">
          <CardContent className="p-4">
            <div className="flex items-center gap-3">
              <div className="h-10 w-10 rounded-lg bg-accent flex items-center justify-center">
                <Activity className="h-5 w-5 text-primary" />
              </div>
              <div>
                <p className="text-sm text-muted-foreground">Vibration</p>
                <p className="text-xl font-bold">{currentReading.vibration?.toFixed(2) || '—'} mm/s</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="shadow-card">
          <CardContent className="p-4">
            <div className="flex items-center gap-3">
              <div className="h-10 w-10 rounded-lg bg-accent flex items-center justify-center">
                <Gauge className="h-5 w-5 text-primary" />
              </div>
              <div>
                <p className="text-sm text-muted-foreground">Torque</p>
                <p className="text-xl font-bold">{currentReading.torque?.toFixed(1) || '—'} Nm</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="shadow-card">
          <CardContent className="p-4">
            <div className="flex items-center gap-3">
              <div className="h-10 w-10 rounded-lg bg-accent flex items-center justify-center">
                <Clock className="h-5 w-5 text-primary" />
              </div>
              <div>
                <p className="text-sm text-muted-foreground">Last Updated</p>
                <p className="text-sm font-medium">{currentReading.timestamp ? formatDate(currentReading.timestamp) : '—'}</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <MotorChart
          title="Temperature vs Time"
          data={readings}
          dataKey="temperature"
          unit="°C"
          color="hsl(0, 72%, 51%)"
        />
        <MotorChart
          title="Vibration vs Time"
          data={readings}
          dataKey="vibration"
          unit=" mm/s"
          color="hsl(215, 50%, 23%)"
        />
        <MotorChart
          title="Torque vs Time"
          data={readings}
          dataKey="torque"
          unit=" Nm"
          color="hsl(142, 71%, 45%)"
        />
      </div>

      {/* Anomalies */}
      <AnomalyList anomalies={anomalies} />
    </div>
  );
}
