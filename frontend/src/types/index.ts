export type DataSourceFilter = 'all' | 'real' | 'demo';

export interface Point2D {
  x: number;
  y: number;
}

export interface CalibrationConfig {
  method: 'linear_ppm' | 'homography';
  pixels_per_meter?: number | null;
  ref_point_1?: Point2D | null;
  ref_point_2?: Point2D | null;
  ref_distance_meters?: number | null;
  src_points?: Point2D[] | null;
  road_width_meters?: number | null;
  road_length_meters?: number | null;
  note?: string;
}

export interface HealthStatus {
  status: string;
  app_name: string;
  version: string;
  environment: string;
  database_connected: boolean;
  ai_model: {
    available: boolean;
    model_name: string;
    model_path: string | null;
    weights_present: boolean;
    ultralytics_installed: boolean;
    device: string;
    tracker: string;
    message: string;
  };
  data_summary: {
    real_videos_count: number;
    demo_videos_count: number;
    unread_alerts_count: number;
  };
  prototype_notice: string;
}

export interface DashboardSummary {
  data_source: string;
  contains_demo_data: boolean;
  kpis: {
    vehicles_detected: number;
    speed_violations: number;
    average_estimated_speed_kmh: number;
    high_risk_locations: number;
    videos_processed: number;
    real_videos_processed: number;
    violation_rate_pct: number;
    unread_alerts: number;
  };
  recent_violations: SpeedViolation[];
}

export interface DashboardTrends {
  data_source: string;
  over_time: Array<{ date: string; detections: number; violations: number }>;
  speed_distribution: Array<{ range: string; count: number }>;
  vehicle_breakdown: Array<{ vehicle_class: string; count: number }>;
  high_risk_zones: Array<{
    id: number;
    name: string;
    risk_score: number;
    risk_level: string;
    speed_limit_kmh: number;
    is_demo: boolean;
  }>;
}

export interface MonitoringZone {
  id: number;
  name: string;
  description: string;
  road_category: string;
  speed_limit_kmh: number;
  status: 'active' | 'maintenance' | 'inactive';
  pedestrian_activity: 'low' | 'medium' | 'high' | 'very_high';
  historical_incidents: number | null;
  calibration: CalibrationConfig | null;
  risk_score: number;
  risk_level: 'low' | 'medium' | 'high' | 'critical';
  risk_factors: {
    components: Record<string, number>;
    weights: Record<string, number>;
    raw_indicators: Record<string, string | number | boolean | null>;
    disclaimer: string;
  } | null;
  total_vehicles: number;
  total_violations: number;
  avg_speed_kmh: number | null;
  is_demo: boolean;
  created_at: string;
  updated_at: string;
}

export interface VideoRecord {
  id: number;
  original_filename: string;
  stored_filename: string;
  processed_filename: string | null;
  zone_id: number | null;
  zone_name: string | null;
  file_size_bytes: number;
  duration_seconds: number | null;
  fps: number | null;
  width: number | null;
  height: number | null;
  total_frames: number;
  processed_frames: number;
  status: string;
  progress_pct: number;
  detection_mode: string;
  model_name: string | null;
  speed_limit_kmh: number;
  confidence_threshold: number;
  calibration: CalibrationConfig | null;
  vehicles_count: number;
  violations_count: number;
  avg_speed_kmh: number | null;
  error_message: string | null;
  is_demo: boolean;
  created_at: string;
  completed_at: string | null;
  raw_video_url: string | null;
  processed_video_url: string | null;
}

export interface VideoDetail {
  video: VideoRecord;
  class_breakdown: Array<{ vehicle_class: string; count: number }>;
  measurements: Array<{
    id: number;
    tracking_id: number;
    vehicle_class: string;
    estimated_speed_kmh: number;
    distance_meters: number;
    duration_seconds: number;
    sample_count: number;
    calibration_method: string;
    confidence_score: number;
    is_reliable: boolean;
    reliability_note: string;
  }>;
  violations: Array<{
    id: number;
    tracking_id: number;
    vehicle_class: string;
    estimated_speed_kmh: number;
    speed_limit_kmh: number;
    excess_speed_kmh: number;
    severity: string;
    is_reliable: boolean;
    evidence_frame_url: string | null;
  }>;
}

export interface SpeedViolation {
  id: number;
  video_id: number;
  zone_id: number | null;
  zone_name: string | null;
  tracking_id: number;
  vehicle_class: string;
  estimated_speed_kmh: number;
  speed_limit_kmh: number;
  excess_speed_kmh: number;
  severity: 'warning' | 'critical' | 'normal';
  calibration_method?: string;
  calibration?: CalibrationConfig | null;
  is_reliable: boolean;
  evidence_frame_filename?: string | null;
  evidence_frame_url: string | null;
  detection_timestamp: string;
  is_demo: boolean;
  created_at?: string;
}

export interface AlertItem {
  id: number;
  alert_type: string;
  severity: 'info' | 'warning' | 'critical';
  title: string;
  message: string;
  zone_id: number | null;
  zone_name: string | null;
  video_id: number | null;
  tracking_id: number | null;
  is_read: boolean;
  is_acknowledged: boolean;
  acknowledged_at: string | null;
  is_demo: boolean;
  created_at: string;
}

export interface AnalyticsOverview {
  data_source: string;
  contains_demo_data: boolean;
  real_records_count: number;
  demo_records_count: number;
  summary: {
    total_vehicles_detected: number;
    total_violations: number;
    average_estimated_speed_kmh: number;
    max_estimated_speed_kmh: number;
    speed_violation_pct: number;
  };
  class_distribution: Array<{ vehicle_class: string; count: number; percentage: number }>;
  violations_by_hour: Array<{ hour: string; warning: number; critical: number; total: number }>;
  speed_distribution: Array<{ range: string; count: number }>;
  zone_comparison: Array<{
    zone_id: number;
    zone_name: string;
    speed_limit_kmh: number;
    risk_score: number;
    risk_level: string;
    vehicles: number;
    violations: number;
    violation_rate_pct: number;
    avg_speed_kmh: number;
    is_demo: boolean;
  }>;
  historical_trends: Array<{
    date: string;
    vehicles: number;
    violations: number;
    avg_speed_kmh: number;
  }>;
}

export interface SettingItem {
  key: string;
  value: string | number | boolean;
  raw_value: string;
  value_type: string;
  description: string;
  updated_at: string;
}
