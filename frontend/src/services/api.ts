import axios from 'axios';
import type {
  AlertItem,
  AnalyticsOverview,
  CalibrationConfig,
  DashboardSummary,
  DashboardTrends,
  DataSourceFilter,
  HealthStatus,
  MonitoringZone,
  SettingItem,
  SpeedViolation,
  VideoDetail,
  VideoRecord,
} from '../types';

export const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL as string | undefined) || '/api';

export const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000,
});

export function resolveApiMediaUrl(path: string | null | undefined): string | null {
  if (!path) return null;
  if (path.startsWith('http://') || path.startsWith('https://')) return path;
  if (API_BASE_URL.startsWith('http')) {
    const origin = new URL(API_BASE_URL).origin;
    return `${origin}${path}`;
  }
  return path;
}

export const getHealth = async (): Promise<HealthStatus> => {
  const { data } = await api.get<HealthStatus>('/health');
  return data;
};

export const getDashboardSummary = async (dataSource: DataSourceFilter = 'all'): Promise<DashboardSummary> => {
  const { data } = await api.get<DashboardSummary>('/dashboard/summary', { params: { data_source: dataSource } });
  return data;
};

export const getDashboardTrends = async (dataSource: DataSourceFilter = 'all'): Promise<DashboardTrends> => {
  const { data } = await api.get<DashboardTrends>('/dashboard/trends', { params: { data_source: dataSource } });
  return data;
};

export const listVideos = async (includeDemo = true): Promise<VideoRecord[]> => {
  const { data } = await api.get<VideoRecord[]>('/videos', { params: { include_demo: includeDemo } });
  return data;
};

export const uploadVideo = async (formData: FormData): Promise<VideoRecord> => {
  const { data } = await api.post<VideoRecord>('/videos/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return data;
};

export const getVideoDetail = async (videoId: number): Promise<VideoDetail> => {
  const { data } = await api.get<VideoDetail>(`/videos/${videoId}`);
  return data;
};

export const startVideoProcessing = async (
  videoId: number,
  payload: {
    zone_id?: number | null;
    speed_limit_kmh?: number;
    confidence_threshold?: number;
    target_fps?: number;
    calibration?: CalibrationConfig;
  },
) => {
  const { data } = await api.post(`/videos/${videoId}/process`, payload);
  return data;
};

export const getVideoStatus = async (videoId: number) => {
  const { data } = await api.get(`/videos/${videoId}/status`);
  return data;
};

export const deleteVideo = async (videoId: number) => {
  const { data } = await api.delete(`/videos/${videoId}`);
  return data;
};

export const listViolations = async (params?: {
  zone_id?: number;
  severity?: string;
  vehicle_class?: string;
  data_source?: DataSourceFilter;
}): Promise<SpeedViolation[]> => {
  const { data } = await api.get<SpeedViolation[]>('/violations', { params });
  return data;
};

export const getViolation = async (violationId: number): Promise<SpeedViolation> => {
  const { data } = await api.get<SpeedViolation>(`/violations/${violationId}`);
  return data;
};

export const listRiskZones = async (): Promise<MonitoringZone[]> => {
  const { data } = await api.get<MonitoringZone[]>('/risk-zones');
  return data;
};

export const createRiskZone = async (payload: Partial<MonitoringZone>): Promise<MonitoringZone> => {
  const { data } = await api.post<MonitoringZone>('/risk-zones', payload);
  return data;
};

export const updateRiskZone = async (zoneId: number, payload: Partial<MonitoringZone>): Promise<MonitoringZone> => {
  const { data } = await api.put<MonitoringZone>(`/risk-zones/${zoneId}`, payload);
  return data;
};

export const deleteRiskZone = async (zoneId: number) => {
  const { data } = await api.delete(`/risk-zones/${zoneId}`);
  return data;
};

export const getAnalyticsOverview = async (params?: {
  zone_id?: number;
  start_date?: string;
  end_date?: string;
  data_source?: DataSourceFilter;
}): Promise<AnalyticsOverview> => {
  const { data } = await api.get<AnalyticsOverview>('/analytics/overview', { params });
  return data;
};

export const listAlerts = async (unreadOnly = false): Promise<AlertItem[]> => {
  const { data } = await api.get<AlertItem[]>('/alerts', { params: { unread_only: unreadOnly } });
  return data;
};

export const acknowledgeAlert = async (alertId: number): Promise<AlertItem> => {
  const { data } = await api.put<AlertItem>(`/alerts/${alertId}/acknowledge`);
  return data;
};

export const markAlertRead = async (alertId: number) => {
  const { data } = await api.put(`/alerts/${alertId}/read`);
  return data;
};

export const getSettings = async (): Promise<SettingItem[]> => {
  const { data } = await api.get<SettingItem[]>('/settings');
  return data;
};

export const updateSettings = async (settingsMap: Record<string, string | number | boolean>): Promise<SettingItem[]> => {
  const { data } = await api.put<SettingItem[]>('/settings', { settings: settingsMap });
  return data;
};

export const reseedDemoData = async () => {
  const { data } = await api.post('/settings/demo-data/reseed');
  return data;
};

export const clearDemoData = async () => {
  const { data } = await api.delete('/settings/demo-data/clear');
  return data;
};
