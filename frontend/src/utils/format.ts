export const VEHICLE_CLASS_COLORS: Record<string, string> = {
  Car: '#315B48',
  Motorcycle: '#537765',
  Truck: '#737D76',
  Bus: '#D69B42',
};

export function vehicleClassColor(cls: string, fallbackIdx = 0): string {
  const key = cls.charAt(0).toUpperCase() + cls.slice(1).toLowerCase();
  if (VEHICLE_CLASS_COLORS[key]) return VEHICLE_CLASS_COLORS[key];
  const palette = ['#315B48', '#537765', '#D69B42', '#737D76', '#252C28'];
  return palette[fallbackIdx % palette.length];
}

export function riskBarHex(level: string): string {
  switch (level.toLowerCase()) {
    case 'critical':
      return '#B94C46';
    case 'high':
      return '#C76D2E';
    case 'medium':
      return '#D69B42';
    default:
      return '#438267';
  }
}

export function riskStripeClass(level: string): string {
  switch (level.toLowerCase()) {
    case 'critical':
      return 'border-l-danger';
    case 'high':
      return 'border-l-[#C76D2E]';
    case 'medium':
      return 'border-l-warn';
    default:
      return 'border-l-safe';
  }
}

export function formatCalibrationMethod(method?: string | null): string {
  if (!method) return 'Not configured';
  if (method === 'homography') return '4-point homography';
  if (method === 'linear_ppm') return 'Linear px/m';
  return method.replace(/_/g, ' ');
}

export function formatTimestamp(iso: string | null | undefined): string {
  if (!iso) return '—';
  try {
    const dt = new Date(iso);
    return dt.toLocaleString(undefined, {
      month: 'short',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
    });
  } catch {
    return iso;
  }
}

export function formatBytes(bytes: number): string {
  if (!bytes || bytes <= 0) return '0 B';
  const units = ['B', 'KB', 'MB', 'GB'];
  const idx = Math.min(units.length - 1, Math.floor(Math.log(bytes) / Math.log(1024)));
  return `${(bytes / Math.pow(1024, idx)).toFixed(idx === 0 ? 0 : 1)} ${units[idx]}`;
}

export function cleanFilename(name: string): string {
  if (!name) return 'Unnamed video';
  if (name.startsWith('DEMO_DATASET_')) {
    return name
      .replace('DEMO_DATASET_', '')
      .replace(/\.mp4$/i, '')
      .replace(/_/g, ' ')
      .replace(/\b(nh|sh|mdr)\s+(\d+)\b/gi, (_m, code: string, num: string) => `${code.toUpperCase()}-${num}`)
      .replace(/\b(?!NH|SH|MDR)([a-z]+)\b/g, (w) => w.charAt(0).toUpperCase() + w.slice(1));
  }
  return name;
}

export function statusDotColor(status: string): string {
  switch (status.toLowerCase()) {
    case 'critical':
    case 'failed':
      return 'bg-danger';
    case 'high':
      return 'bg-[#C76D2E]';
    case 'warning':
    case 'medium':
    case 'demo_seeded':
    case 'demo seeded':
      return 'bg-warn';
    case 'low':
    case 'normal':
    case 'active':
    case 'completed':
    case 'yes':
    case 'ready':
    case 'reliable':
      return 'bg-safe';
    case 'processing':
    case 'queued':
      return 'bg-brand-secondary';
    default:
      return 'bg-ink-faint';
  }
}

export function statusTextColor(status: string): string {
  switch (status.toLowerCase()) {
    case 'critical':
    case 'failed':
      return 'text-danger-text';
    case 'high':
      return 'text-[#9E4F1B]';
    case 'warning':
    case 'medium':
    case 'demo_seeded':
    case 'demo seeded':
      return 'text-warn-text';
    case 'low':
    case 'normal':
    case 'active':
    case 'completed':
    case 'yes':
    case 'ready':
    case 'reliable':
      return 'text-safe-text';
    case 'processing':
    case 'queued':
      return 'text-brand';
    default:
      return 'text-ink-muted';
  }
}

export function statusPillClasses(status: string): string {
  switch (status.toLowerCase()) {
    case 'critical':
    case 'failed':
      return 'bg-danger-tint text-danger-text border border-danger-border';
    case 'high':
      return 'bg-[#FAEDE4] text-[#9E4F1B] border border-[#E7C2A6]';
    case 'warning':
    case 'medium':
    case 'demo_seeded':
    case 'demo seeded':
      return 'bg-warn-tint text-warn-text border border-warn-border';
    case 'low':
    case 'normal':
    case 'active':
    case 'completed':
    case 'yes':
    case 'ready':
    case 'reliable':
      return 'bg-safe-tint text-safe-text border border-safe-border';
    case 'processing':
    case 'queued':
      return 'bg-brand-tint text-brand border border-brand-border';
    default:
      return 'bg-recessed text-ink-secondary border border-line-strong';
  }
}

export function formatApiError(err: unknown): string {
  if (typeof err === 'object' && err !== null && 'response' in err) {
    const resp = (err as { response?: { data?: { detail?: string } } }).response;
    if (resp?.data?.detail) return resp.data.detail;
  }
  if (err instanceof Error) return err.message;
  return 'Request failed. Verify the backend server is reachable on port 8000.';
}
