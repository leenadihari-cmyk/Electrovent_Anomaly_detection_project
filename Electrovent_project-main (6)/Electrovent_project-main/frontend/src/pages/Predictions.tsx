import { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { AlertCircle, CheckCircle, Zap } from 'lucide-react';
import { cn } from '@/lib/utils';

interface PredictionResult {
  status: 'NORMAL' | 'ANOMALY';
  severity?: 'HIGH' | 'MEDIUM';
}

export default function Predictions() {
  const [motorTemp, setMotorTemp] = useState<string>('');
  const [motorVib, setMotorVib] = useState<string>('');
  const [motorTorque, setMotorTorque] = useState<string>('');
  const [batteryTemp, setBatteryTemp] = useState<string>('');
  const [result, setResult] = useState<PredictionResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handlePredict = async () => {
    if (!motorTemp || !motorVib || !motorTorque || !batteryTemp) {
      setError('Please fill in all fields');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const response = await fetch('http://127.0.0.1:5000/api/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          Motor_Temperature: parseFloat(motorTemp),
          Motor_Vibration: parseFloat(motorVib),
          Motor_Torque: parseFloat(motorTorque),
          Battery_Temperature: parseFloat(batteryTemp),
        }),
      });

      if (!response.ok) {
        throw new Error('Prediction failed');
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Prediction error');
      console.error('Prediction error:', err);
    } finally {
      setLoading(false);
    }
  };

  const isNormal = result?.status === 'NORMAL';
  const isAnomalyHigh = result?.status === 'ANOMALY' && result?.severity === 'HIGH';
  const isAnomalyMedium = result?.status === 'ANOMALY' && result?.severity === 'MEDIUM';

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-foreground">ML Anomaly Prediction</h1>
        <p className="text-muted-foreground mt-1">
          Predict motor anomalies using machine learning
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Input Form */}
        <Card className="shadow-card">
          <CardHeader>
            <CardTitle>Motor Parameters</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <label className="block text-sm font-medium mb-2">Motor Temperature (°C)</label>
              <Input
                type="number"
                placeholder="e.g., 45.5"
                value={motorTemp}
                onChange={(e) => setMotorTemp(e.target.value)}
                disabled={loading}
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">Motor Vibration (mm/s)</label>
              <Input
                type="number"
                placeholder="e.g., 2.5"
                value={motorVib}
                onChange={(e) => setMotorVib(e.target.value)}
                disabled={loading}
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">Motor Torque (Nm)</label>
              <Input
                type="number"
                placeholder="e.g., 125.0"
                value={motorTorque}
                onChange={(e) => setMotorTorque(e.target.value)}
                disabled={loading}
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">Battery Temperature (°C)</label>
              <Input
                type="number"
                placeholder="e.g., 35.0"
                value={batteryTemp}
                onChange={(e) => setBatteryTemp(e.target.value)}
                disabled={loading}
              />
            </div>

            {error && (
              <div className="p-3 rounded-lg bg-red-50 text-red-700 text-sm">
                {error}
              </div>
            )}

            <Button
              onClick={handlePredict}
              disabled={loading}
              className="w-full"
            >
              {loading ? 'Analyzing...' : 'Predict Anomaly'}
            </Button>
          </CardContent>
        </Card>

        {/* Results */}
        <div className="space-y-4">
          {result ? (
            <>
              <Card className={cn(
                'shadow-card border-2',
                isNormal ? 'border-green-500' : isAnomalyHigh ? 'border-red-500' : 'border-yellow-500'
              )}>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    {isNormal && <CheckCircle className="h-5 w-5 text-green-500" />}
                    {isAnomalyHigh && <AlertCircle className="h-5 w-5 text-red-500" />}
                    {isAnomalyMedium && <Zap className="h-5 w-5 text-yellow-500" />}
                    {result.status === 'NORMAL' ? 'Normal Operation' : 'Anomaly Detected'}
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-muted-foreground">Status:</span>
                    <Badge className={cn(
                      isNormal ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                    )}>
                      {result.status}
                    </Badge>
                  </div>

                  {result.severity && (
                    <div className="flex items-center justify-between">
                      <span className="text-muted-foreground">Severity:</span>
                      <Badge className={cn(
                        isAnomalyHigh ? 'bg-red-100 text-red-800' : 'bg-yellow-100 text-yellow-800'
                      )}>
                        {result.severity}
                      </Badge>
                    </div>
                  )}

                  <div className="pt-3 border-t space-y-2 text-sm">
                    {isNormal && (
                      <p className="text-green-700">
                        ✓ Motor is operating within normal parameters. No anomalies detected.
                      </p>
                    )}
                    {isAnomalyHigh && (
                      <p className="text-red-700 font-medium">
                        ⚠ Critical anomaly detected! Immediate maintenance recommended.
                      </p>
                    )}
                    {isAnomalyMedium && (
                      <p className="text-yellow-700">
                        ! Warning: Anomaly detected. Monitor closely and schedule maintenance.
                      </p>
                    )}
                  </div>
                </CardContent>
              </Card>

              <Card className="shadow-card">
                <CardHeader>
                  <CardTitle className="text-base">Input Summary</CardTitle>
                </CardHeader>
                <CardContent className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Motor Temperature:</span>
                    <span className="font-medium">{motorTemp}°C</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Motor Vibration:</span>
                    <span className="font-medium">{motorVib} mm/s</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Motor Torque:</span>
                    <span className="font-medium">{motorTorque} Nm</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Battery Temperature:</span>
                    <span className="font-medium">{batteryTemp}°C</span>
                  </div>
                </CardContent>
              </Card>
            </>
          ) : (
            <Card className="shadow-card">
              <CardContent className="p-8 text-center">
                <Zap className="h-12 w-12 mx-auto text-muted-foreground mb-3 opacity-50" />
                <p className="text-muted-foreground">
                  Enter motor parameters and click "Predict Anomaly" to analyze
                </p>
              </CardContent>
            </Card>
          )}
        </div>
      </div>

      {/* Info Section */}
      <Card className="shadow-card">
        <CardHeader>
          <CardTitle className="text-base">How it Works</CardTitle>
        </CardHeader>
        <CardContent className="space-y-2 text-sm text-muted-foreground">
          <p>
            This page uses machine learning (Isolation Forest algorithm) to predict motor anomalies based on real-time sensor data.
          </p>
          <ul className="list-disc list-inside space-y-1 mt-2">
            <li>Model analyzes temperature, vibration, and torque patterns</li>
            <li>HIGH severity triggers automatic SMS alerts and ticket creation</li>
            <li>MEDIUM severity suggests monitoring and maintenance planning</li>
            <li>NORMAL indicates healthy motor operation</li>
          </ul>
        </CardContent>
      </Card>
    </div>
  );
}
