import React, { useCallback, useEffect, useState } from 'react';
import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { AppLayout } from './layouts/AppLayout';
import { AnalyticsPage } from './pages/AnalyticsPage';
import { LiveMonitoringPage } from './pages/LiveMonitoringPage';
import { OverviewPage } from './pages/OverviewPage';
import { ReportsPage } from './pages/ReportsPage';
import { RiskZonesPage } from './pages/RiskZonesPage';
import { SettingsPage } from './pages/SettingsPage';
import { VideoAnalysisPage } from './pages/VideoAnalysisPage';
import { ViolationsPage } from './pages/ViolationsPage';
import { acknowledgeAlert, getHealth, listAlerts } from './services/api';
import type { AlertItem, HealthStatus } from './types';

export const App: React.FC = () => {
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [alerts, setAlerts] = useState<AlertItem[]>([]);

  const refreshGlobal = useCallback(async () => {
    try {
      const [h, a] = await Promise.all([getHealth(), listAlerts(false)]);
      setHealth(h);
      setAlerts(a);
    } catch {
      setHealth(null);
    }
  }, []);

  useEffect(() => {
    refreshGlobal();
    const timer = window.setInterval(refreshGlobal, 15000);
    return () => window.clearInterval(timer);
  }, [refreshGlobal]);

  const handleAcknowledge = async (alertId: number) => {
    try {
      const updated = await acknowledgeAlert(alertId);
      setAlerts((prev) => prev.map((a) => (a.id === alertId ? updated : a)));
    } catch {
      // ignore transient error
    }
  };

  return (
    <BrowserRouter>
      <Routes>
        <Route
          element={
            <AppLayout
              health={health}
              alerts={alerts}
              onAcknowledgeAlert={handleAcknowledge}
            />
          }
        >
          <Route path="/" element={<OverviewPage />} />
          <Route path="/live" element={<LiveMonitoringPage />} />
          <Route path="/videos" element={<VideoAnalysisPage />} />
          <Route path="/violations" element={<ViolationsPage />} />
          <Route path="/risk-zones" element={<RiskZonesPage />} />
          <Route path="/analytics" element={<AnalyticsPage />} />
          <Route path="/reports" element={<ReportsPage />} />
          <Route path="/settings" element={<SettingsPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
};

export default App;
