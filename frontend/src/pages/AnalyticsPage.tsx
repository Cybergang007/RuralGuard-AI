import React, { useEffect, useState } from 'react';
import { RotateCcw } from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  LabelList,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { OriginTag, PrototypeBanner } from '../components/Badges';
import { PageHeader, SectionHeader } from '../components/PageHeader';
import { getAnalyticsOverview, listRiskZones } from '../services/api';
import type { AnalyticsOverview, DataSourceFilter, MonitoringZone } from '../types';
import { vehicleClassColor } from '../utils/format';

const TOOLTIP_STYLE = {
  backgroundColor: '#FFFFFF',
  border: '1px solid #C9CFC6',
  borderRadius: '3px',
  fontSize: '12px',
  color: '#252C28',
  boxShadow: '0 8px 20px -6px rgba(32,43,39,0.16)',
};

export const AnalyticsPage: React.FC = () => {
  const [zones, setZones] = useState<MonitoringZone[]>([]);
  const [zoneId, setZoneId] = useState('');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [source, setSource] = useState<DataSourceFilter>('all');
  const [data, setData] = useState<AnalyticsOverview | null>(null);

  useEffect(() => {
    listRiskZones().then(setZones).catch(() => {});
  }, []);

  useEffect(() => {
    getAnalyticsOverview({
      zone_id: zoneId ? Number(zoneId) : undefined,
      start_date: startDate || undefined,
      end_date: endDate || undefined,
      data_source: source,
    })
      .then(setData)
      .catch(() => {});
  }, [zoneId, startDate, endDate, source]);

  const hasFilters = Boolean(zoneId || startDate || endDate || source !== 'all');
  const resetFilters = () => {
    setZoneId('');
    setStartDate('');
    setEndDate('');
    setSource('all');
  };

  const trendData = (data?.historical_trends ?? []).map((pt) => {
    const d = new Date(`${pt.date}T00:00:00`);
    const label = Number.isNaN(d.getTime())
      ? pt.date
      : d.toLocaleDateString(undefined, { month: 'short', day: '2-digit' });
    return { ...pt, shortDate: label };
  });

  const allSameOrigin =
    data !== null &&
    data.zone_comparison.length > 0 &&
    data.zone_comparison.every((z) => z.is_demo === data.zone_comparison[0].is_demo);

  return (
    <div className="space-y-5">
      <PageHeader
        index="05 // STATISTICAL TRAFFIC INTELLIGENCE"
        title="Analytics"
        description="Historical volume, hourly violation profiles, speed bands, and comparative zone metrics."
        badge={
          data?.contains_demo_data ? (
            <OriginTag isDemo />
          ) : data && data.real_records_count > 0 ? (
            <OriginTag isDemo={false} />
          ) : undefined
        }
        actions={
          data && (
            <span className="font-mono text-[11px] text-ink-muted tabular-nums">
              MEASURED: <strong className="text-safe-text">{data.real_records_count}</strong> · DEMO:{' '}
              <strong className="text-warn-text">{data.demo_records_count}</strong>
            </span>
          )
        }
      />

      <div className="rg-panel px-4 py-2.5 flex flex-wrap items-center gap-2.5 bg-subtle">
        <select className="rg-select" value={zoneId} onChange={(e) => setZoneId(e.target.value)} aria-label="Filter by zone">
          <option value="">All monitoring zones</option>
          {zones.map((z) => (
            <option key={z.id} value={z.id}>{z.name}</option>
          ))}
        </select>

        <div className="flex items-center gap-1.5">
          <input
            type="date"
            className="rg-select font-mono pr-2.5"
            style={{ backgroundImage: 'none' }}
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
            aria-label="Start date"
          />
          <span className="font-mono text-[11px] text-ink-muted">to</span>
          <input
            type="date"
            className="rg-select font-mono pr-2.5"
            style={{ backgroundImage: 'none' }}
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
            aria-label="End date"
          />
        </div>

        <select
          className="rg-select"
          value={source}
          onChange={(e) => setSource(e.target.value as DataSourceFilter)}
          aria-label="Data source"
        >
          <option value="all">All sources</option>
          <option value="real">Measured only</option>
          <option value="demo">Demo only</option>
        </select>

        {hasFilters && (
          <button type="button" onClick={resetFilters} className="rg-btn-tertiary ml-auto">
            <RotateCcw className="h-3.5 w-3.5" /> Reset
          </button>
        )}
      </div>

      <section className="rg-panel overflow-hidden">
        <div className="grid grid-cols-2 lg:grid-cols-4">
          <SummaryCell code="A-01" label="Total Vehicles" value={data?.summary.total_vehicles_detected ?? '—'} className="border-r border-b lg:border-b-0 border-line" />
          <SummaryCell code="A-02" label="Violation Rate" value={data ? `${data.summary.speed_violation_pct.toFixed(1)}%` : '—'} sub={`${data?.summary.total_violations ?? 0} total events`} danger className="border-b lg:border-b-0 lg:border-r border-line" />
          <SummaryCell code="A-03" label="Avg Est. Speed" value={data ? `${data.summary.average_estimated_speed_kmh.toFixed(1)} km/h` : '—'} className="border-r border-line" />
          <SummaryCell code="A-04" label="Peak Est. Speed" value={data ? `${data.summary.max_estimated_speed_kmh.toFixed(1)} km/h` : '—'} />
        </div>
      </section>

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        <section className="rg-panel overflow-hidden">
          <SectionHeader index="01" title="Violations by Hour" subtitle="24h UTC warning vs critical" />
          <div className="p-4 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.violations_by_hour ?? []} margin={{ top: 8, right: 20, left: -14, bottom: 0 }}>
                <CartesianGrid strokeDasharray="2 3" stroke="#E6E9E3" vertical={false} />
                <XAxis dataKey="hour" stroke="#737D76" fontSize={10} fontFamily="IBM Plex Mono" interval={2} tickLine={false} axisLine={{ stroke: '#C9CFC6' }} />
                <YAxis stroke="#737D76" fontSize={10.5} fontFamily="IBM Plex Mono" tickLine={false} axisLine={false} allowDecimals={false} />
                <Tooltip contentStyle={TOOLTIP_STYLE} cursor={{ fill: 'rgba(49,91,72,0.04)' }} />
                <Legend wrapperStyle={{ fontSize: '11px' }} />
                <Bar dataKey="warning" stackId="a" fill="#D69B42" name="Warning" isAnimationActive={false} />
                <Bar dataKey="critical" stackId="a" fill="#B94C46" name="Critical" radius={[1, 1, 0, 0]} isAnimationActive={false} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="rg-panel overflow-hidden">
          <SectionHeader index="02" title="Historical Monitoring Trend" subtitle="Volume (L) vs Avg Speed km/h (R)" />
          <div className="p-4 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={trendData} margin={{ top: 8, right: 8, left: -14, bottom: 0 }}>
                <CartesianGrid strokeDasharray="2 3" stroke="#E6E9E3" vertical={false} />
                <XAxis dataKey="shortDate" stroke="#737D76" fontSize={10} fontFamily="IBM Plex Mono" interval={0} tickLine={false} axisLine={{ stroke: '#C9CFC6' }} />
                <YAxis yAxisId="count" stroke="#537765" fontSize={10.5} fontFamily="IBM Plex Mono" tickLine={false} axisLine={false} allowDecimals={false} />
                <YAxis yAxisId="speed" orientation="right" stroke="#315B48" fontSize={10.5} fontFamily="IBM Plex Mono" tickLine={false} axisLine={false} />
                <Tooltip contentStyle={TOOLTIP_STYLE} />
                <Legend wrapperStyle={{ fontSize: '11px' }} />
                <Line yAxisId="count" type="linear" dataKey="vehicles" stroke="#537765" strokeWidth={2} dot={{ r: 3, fill: '#537765', strokeWidth: 0 }} name="Vehicles" isAnimationActive={false} />
                <Line yAxisId="count" type="linear" dataKey="violations" stroke="#B94C46" strokeWidth={2} dot={{ r: 3, fill: '#B94C46', strokeWidth: 0 }} name="Violations" isAnimationActive={false} />
                <Line yAxisId="speed" type="linear" dataKey="avg_speed_kmh" stroke="#315B48" strokeWidth={2} strokeDasharray="4 3" dot={{ r: 3, fill: '#315B48', strokeWidth: 0 }} name="Avg Speed (km/h)" isAnimationActive={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="rg-panel overflow-hidden">
          <SectionHeader index="03" title="Vehicle Class Distribution" subtitle="Detected road vehicle categories" />
          <div className="p-4 h-60">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.class_distribution ?? []} margin={{ top: 18, right: 12, left: -14, bottom: 0 }}>
                <CartesianGrid strokeDasharray="2 3" stroke="#E6E9E3" vertical={false} />
                <XAxis dataKey="vehicle_class" stroke="#737D76" fontSize={11} tickLine={false} axisLine={{ stroke: '#C9CFC6' }} />
                <YAxis stroke="#737D76" fontSize={10.5} fontFamily="IBM Plex Mono" tickLine={false} axisLine={false} allowDecimals={false} />
                <Tooltip contentStyle={TOOLTIP_STYLE} cursor={{ fill: 'rgba(49,91,72,0.04)' }} />
                <Bar dataKey="count" radius={[1, 1, 0, 0]} maxBarSize={52} name="Vehicles" isAnimationActive={false}>
                  {(data?.class_distribution ?? []).map((entry, idx) => (
                    <Cell key={entry.vehicle_class} fill={vehicleClassColor(entry.vehicle_class, idx)} />
                  ))}
                  <LabelList dataKey="count" position="top" fontSize={10.5} fill="#252C28" fontFamily="IBM Plex Mono" />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="rg-panel overflow-hidden">
          <SectionHeader index="04" title="Speed Distribution (km/h)" subtitle="Aligned with Overview bands" />
          <div className="p-4 h-60">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.speed_distribution ?? []} margin={{ top: 18, right: 12, left: -14, bottom: 0 }}>
                <CartesianGrid strokeDasharray="2 3" stroke="#E6E9E3" vertical={false} />
                <XAxis dataKey="range" stroke="#737D76" fontSize={10.5} fontFamily="IBM Plex Mono" tickLine={false} axisLine={{ stroke: '#C9CFC6' }} />
                <YAxis stroke="#737D76" fontSize={10.5} fontFamily="IBM Plex Mono" tickLine={false} axisLine={false} allowDecimals={false} />
                <Tooltip contentStyle={TOOLTIP_STYLE} cursor={{ fill: 'rgba(49,91,72,0.04)' }} />
                <Bar dataKey="count" radius={[1, 1, 0, 0]} maxBarSize={44} name="Vehicles" isAnimationActive={false}>
                  {(data?.speed_distribution ?? []).map((bin, i) => (
                    <Cell key={bin.range} fill={i >= 3 ? '#B94C46' : i === 2 ? '#D69B42' : '#537765'} />
                  ))}
                  <LabelList dataKey="count" position="top" fontSize={10.5} fill="#252C28" fontFamily="IBM Plex Mono" />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      </div>

      <section className="rg-panel overflow-hidden">
        <SectionHeader index="05" title="Zone Safety Comparison" />
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead className="bg-recessed/70 border-b border-line">
              <tr>
                <th className="rg-th">Zone</th>
                <th className="rg-th text-right">Limit (km/h)</th>
                <th className="rg-th text-right">Vehicles</th>
                <th className="rg-th text-right">Violations</th>
                <th className="rg-th text-right">Rate</th>
                <th className="rg-th text-right">Avg (km/h)</th>
                <th className="rg-th text-right">Risk Score</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-line">
              {(data?.zone_comparison ?? []).map((z) => (
                <tr key={z.zone_id} className="hover:bg-subtle">
                  <td className="rg-td">
                    <div className="flex items-center gap-2">
                      <span className="font-medium text-ink">{z.zone_name}</span>
                      {!allSameOrigin && z.is_demo && <OriginTag isDemo compact />}
                    </div>
                  </td>
                  <td className="rg-td text-right font-mono tabular-nums text-ink-muted">{z.speed_limit_kmh}</td>
                  <td className="rg-td text-right font-mono tabular-nums text-ink">{z.vehicles}</td>
                  <td className={`rg-td text-right font-mono tabular-nums ${z.violation_rate_pct >= 30 ? 'font-semibold text-danger-text' : 'text-ink'}`}>
                    {z.violations}
                  </td>
                  <td className="rg-td text-right font-mono tabular-nums">{z.violation_rate_pct.toFixed(1)}%</td>
                  <td className="rg-td text-right font-mono tabular-nums text-ink">{z.avg_speed_kmh.toFixed(1)}</td>
                  <td className="rg-td text-right font-mono font-semibold tabular-nums text-ink">{z.risk_score.toFixed(1)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <PrototypeBanner />
    </div>
  );
};

const SummaryCell: React.FC<{
  code: string;
  label: string;
  value: string | number;
  sub?: string;
  danger?: boolean;
  className?: string;
}> = ({ code, label, value, sub, danger, className = '' }) => (
  <div className={`px-4 py-3.5 ${className}`}>
    <div className="flex items-center justify-between gap-2">
      <p className="text-[11px] font-medium text-ink-secondary">{label}</p>
      <span className="font-mono text-[9.5px] text-ink-faint">{code}</span>
    </div>
    <p className={`mt-1.5 font-mono text-[25px] leading-[28px] font-semibold tabular-nums ${danger ? 'text-danger-text' : 'text-ink'}`}>
      {value}
    </p>
    {sub && <p className="mt-1 text-[11px] text-ink-muted">{sub}</p>}
  </div>
);
