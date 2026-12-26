import React, { useEffect, useMemo, useState } from 'react';
import { ArrowRight, RefreshCw, Search } from 'lucide-react';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  LabelList,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { Link } from 'react-router-dom';
import {
  NoticeLine,
  OriginTag,
  PrototypeBanner,
  RiskMeter,
  StatusIndicator,
} from '../components/Badges';
import { EmptyState, PageHeader, SectionHeader } from '../components/PageHeader';
import { ViolationModal } from '../components/ViolationModal';
import { getDashboardSummary, getDashboardTrends } from '../services/api';
import type { DashboardSummary, DashboardTrends, DataSourceFilter, SpeedViolation } from '../types';
import { formatApiError, formatTimestamp, riskStripeClass, vehicleClassColor } from '../utils/format';

const CHART_TOOLTIP_STYLE = {
  backgroundColor: '#FFFFFF',
  border: '1px solid #C9CFC6',
  borderRadius: '3px',
  fontSize: '12px',
  color: '#252C28',
  boxShadow: '0 8px 20px -6px rgba(32,43,39,0.16)',
};

export const OverviewPage: React.FC = () => {
  const [source, setSource] = useState<DataSourceFilter>('all');
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [trends, setTrends] = useState<DashboardTrends | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedViolation, setSelectedViolation] = useState<SpeedViolation | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadData = async (src: DataSourceFilter) => {
    setLoading(true);
    setError(null);
    try {
      const [s, t] = await Promise.all([getDashboardSummary(src), getDashboardTrends(src)]);
      setSummary(s);
      setTrends(t);
    } catch (err) {
      setError(formatApiError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData(source);
  }, [source]);

  const filteredViolations = useMemo(() => {
    const rows = summary?.recent_violations ?? [];
    const q = searchQuery.trim().toLowerCase();
    if (!q) return rows;
    return rows.filter(
      (v) =>
        String(v.tracking_id).includes(q) ||
        v.vehicle_class.toLowerCase().includes(q) ||
        (v.zone_name ?? '').toLowerCase().includes(q) ||
        v.severity.toLowerCase().includes(q),
    );
  }, [summary, searchQuery]);

  const allSameOrigin =
    filteredViolations.length > 0 && filteredViolations.every((r) => r.is_demo === filteredViolations[0].is_demo);
  const totalClasses = (trends?.vehicle_breakdown ?? []).reduce((sum, c) => sum + c.count, 0);

  return (
    <div className="space-y-5">
      <PageHeader
        index="00 // RURAL CORRIDOR BRIEFING"
        title="Operations Overview"
        description="Consolidated vehicle detection counts, calibrated speed estimates, zone risk priority, and violation events."
        badge={summary?.contains_demo_data ? <OriginTag isDemo /> : undefined}
        actions={
          <>
            <div className="inline-flex rounded-sm border border-line-strong bg-recessed p-0.5">
              {(['all', 'real', 'demo'] as DataSourceFilter[]).map((opt) => (
                <button
                  key={opt}
                  onClick={() => setSource(opt)}
                  className={`rounded-sm px-2.5 py-1 text-xs font-medium transition-colors ${
                    source === opt
                      ? 'bg-surface text-ink border border-line'
                      : 'text-ink-muted hover:text-ink border border-transparent'
                  }`}
                >
                  {opt === 'real' ? 'Measured' : opt === 'demo' ? 'Demo' : 'All'}
                </button>
              ))}
            </div>
            <button onClick={() => loadData(source)} className="rg-btn-secondary" title="Refresh overview">
              <RefreshCw className={`h-3.5 w-3.5 ${loading ? 'animate-spin' : ''}`} />
              <span className="hidden sm:inline">Refresh</span>
            </button>
          </>
        }
      />

      {error && <NoticeLine tone="error">{error}</NoticeLine>}

      {/* SECTION A — 01 Operational Overview Metric Strip */}
      <section className="rg-panel overflow-hidden" aria-label="Operational overview metrics">
        <SectionHeader
          index="01"
          title="Operational Overview"
          subtitle="Current database aggregates across configured corridors"
        />
        <div className="grid grid-cols-2 lg:grid-cols-5">
          <MetricCell
            code="M-01"
            label="Vehicles Detected"
            value={summary ? summary.kpis.vehicles_detected.toLocaleString() : '—'}
            detail="Tracked unique objects"
            className="border-r border-b lg:border-b-0 border-line"
          />
          <MetricCell
            code="M-02"
            label="Speed Violations"
            value={summary ? summary.kpis.speed_violations.toLocaleString() : '—'}
            detail={`${summary ? summary.kpis.violation_rate_pct.toFixed(1) : '0.0'}% exceedance rate`}
            tone={summary && summary.kpis.speed_violations > 0 ? 'danger' : 'default'}
            className="border-b lg:border-b-0 lg:border-r border-line"
          />
          <MetricCell
            code="M-03"
            label="Avg Estimated Speed"
            value={summary ? summary.kpis.average_estimated_speed_kmh.toFixed(1) : '—'}
            unit={summary ? 'km/h' : undefined}
            detail="Calibrated video estimate"
            className="border-r border-b lg:border-b-0 border-line"
          />
          <MetricCell
            code="M-04"
            label="High-Risk Zones"
            value={summary ? summary.kpis.high_risk_locations : '—'}
            detail="High or critical index"
            tone={summary && summary.kpis.high_risk_locations > 0 ? 'warn' : 'default'}
            className="border-b lg:border-b-0 lg:border-r border-line"
          />
          <MetricCell
            code="M-05"
            label="Videos Processed"
            value={summary ? summary.kpis.videos_processed : '—'}
            detail={`${summary?.kpis.real_videos_processed ?? 0} real YOLO runs`}
            className="col-span-2 lg:col-span-1"
          />
        </div>
      </section>

      {/* SECTION B & C — Detection Intelligence + Zone Risk Priority Panel */}
      <div className="grid grid-cols-1 gap-5 xl:grid-cols-12 items-start">
        <section className="rg-panel xl:col-span-8 flex flex-col overflow-hidden">
          <SectionHeader
            index="02"
            title="Detection Intelligence"
            subtitle="Daily tracked vehicles vs speed-limit violations"
            right={
              <div className="flex items-center gap-3.5 font-mono text-[10px] uppercase tracking-wider text-ink-muted">
                <span className="inline-flex items-center gap-1.5">
                  <span className="h-0.5 w-3.5 bg-brand inline-block" /> Detections
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <span className="h-0.5 w-3.5 bg-danger inline-block border-b border-dashed border-danger" /> Violations
                </span>
              </div>
            }
          />
          <div className="p-4 h-[290px]">
            {trends && trends.over_time.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={trends.over_time} margin={{ top: 10, right: 16, left: -10, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="2 3" stroke="#E6E9E3" vertical={false} />
                  <XAxis
                    dataKey="date"
                    stroke="#737D76"
                    fontSize={10.5}
                    fontFamily="IBM Plex Mono"
                    tickLine={false}
                    axisLine={{ stroke: '#C9CFC6' }}
                  />
                  <YAxis
                    stroke="#737D76"
                    fontSize={10.5}
                    fontFamily="IBM Plex Mono"
                    tickLine={false}
                    axisLine={false}
                    allowDecimals={false}
                  />
                  <Tooltip contentStyle={CHART_TOOLTIP_STYLE} />
                  <Area
                    type="linear"
                    dataKey="detections"
                    stroke="#315B48"
                    strokeWidth={2}
                    fill="#315B48"
                    fillOpacity={0.07}
                    name="Vehicles detected"
                    dot={{ r: 3, fill: '#315B48', strokeWidth: 0 }}
                    isAnimationActive={false}
                  />
                  <Area
                    type="linear"
                    dataKey="violations"
                    stroke="#B94C46"
                    strokeWidth={1.8}
                    strokeDasharray="4 3"
                    fill="#B94C46"
                    fillOpacity={0.09}
                    name="Speed violations"
                    dot={{ r: 3, fill: '#B94C46', strokeWidth: 0 }}
                    isAnimationActive={false}
                  />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <EmptyState title="No trend data for selected filter" description="Upload a video in Video Analysis or switch to All." />
            )}
          </div>
        </section>

        <section className="rg-panel xl:col-span-4 flex flex-col overflow-hidden">
          <SectionHeader
            index="03"
            title="Zone Risk Priority"
            right={
              <Link to="/risk-zones" className="inline-flex items-center gap-1 text-xs font-medium text-brand hover:text-brand-hover">
                Manage <ArrowRight className="h-3 w-3" />
              </Link>
            }
          />
          <div className="divide-y divide-line">
            {trends && trends.high_risk_zones.length > 0 ? (
              trends.high_risk_zones.map((z, idx) => (
                <Link
                  key={z.id}
                  to="/risk-zones"
                  className={`block border-l-[3px] px-4 py-3 hover:bg-subtle transition-colors ${riskStripeClass(z.risk_level)}`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-[10px] font-semibold text-ink-muted">
                          P{idx + 1}
                        </span>
                        <span className="text-[12.5px] font-semibold text-ink truncate">{z.name}</span>
                      </div>
                      <div className="mt-1 flex items-center gap-2 text-[11px] font-mono text-ink-muted">
                        <span>LIMIT {z.speed_limit_kmh} km/h</span>
                        <span>·</span>
                        <StatusIndicator label={z.risk_level} />
                      </div>
                    </div>
                    <span className="font-mono text-base font-semibold tabular-nums text-ink shrink-0">
                      {z.risk_score.toFixed(1)}
                    </span>
                  </div>
                  <div className="mt-2">
                    <RiskMeter score={z.risk_score} level={z.risk_level} />
                  </div>
                </Link>
              ))
            ) : (
              <EmptyState title="No zones configured" />
            )}
          </div>
        </section>
      </div>

      {/* SECTION D — Additional Analytics */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
        <section className="rg-panel lg:col-span-7 flex flex-col overflow-hidden">
          <SectionHeader
            index="04A"
            title="Speed Distribution (km/h)"
            subtitle="Calibrated vehicle speed bands"
            right={
              <div className="flex items-center gap-3 font-mono text-[10px] text-ink-muted">
                <span className="inline-flex items-center gap-1"><span className="h-2 w-2 bg-brand-secondary inline-block" /> ≤45</span>
                <span className="inline-flex items-center gap-1"><span className="h-2 w-2 bg-warn inline-block" /> 46–60</span>
                <span className="inline-flex items-center gap-1"><span className="h-2 w-2 bg-danger inline-block" /> 60+</span>
              </div>
            }
          />
          <div className="p-4 h-[230px]">
            {trends && trends.speed_distribution.some((b) => b.count > 0) ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={trends.speed_distribution} margin={{ top: 18, right: 12, left: -12, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="2 3" stroke="#E6E9E3" vertical={false} />
                  <XAxis
                    dataKey="range"
                    stroke="#737D76"
                    fontSize={10.5}
                    fontFamily="IBM Plex Mono"
                    tickLine={false}
                    axisLine={{ stroke: '#C9CFC6' }}
                  />
                  <YAxis
                    stroke="#737D76"
                    fontSize={10.5}
                    fontFamily="IBM Plex Mono"
                    tickLine={false}
                    axisLine={false}
                    allowDecimals={false}
                  />
                  <Tooltip contentStyle={CHART_TOOLTIP_STYLE} cursor={{ fill: 'rgba(49,91,72,0.04)' }} />
                  <Bar dataKey="count" radius={[1, 1, 0, 0]} name="Vehicles" maxBarSize={44} isAnimationActive={false}>
                    {trends.speed_distribution.map((bin, i) => (
                      <Cell key={bin.range} fill={i >= 3 ? '#B94C46' : i === 2 ? '#D69B42' : '#537765'} />
                    ))}
                    <LabelList dataKey="count" position="top" fontSize={10.5} fill="#252C28" fontFamily="IBM Plex Mono" />
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <EmptyState title="No speed measurements yet" />
            )}
          </div>
        </section>

        <section className="rg-panel lg:col-span-5 flex flex-col overflow-hidden">
          <SectionHeader index="04B" title="Vehicle Classification" subtitle="Observed class breakdown" />
          <div className="p-5 flex-1 flex flex-col justify-center gap-3.5">
            {trends && trends.vehicle_breakdown.length > 0 ? (
              trends.vehicle_breakdown.map((item, idx) => {
                const pct = totalClasses > 0 ? (item.count / totalClasses) * 100 : 0;
                return (
                  <div key={item.vehicle_class} className="space-y-1.5">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-medium text-ink">{item.vehicle_class}</span>
                      <span className="font-mono text-ink-secondary tabular-nums">
                        {item.count} <span className="text-ink-muted">({pct.toFixed(1)}%)</span>
                      </span>
                    </div>
                    <div className="h-2 w-full bg-recessed overflow-hidden">
                      <div
                        className="h-full"
                        style={{
                          width: `${pct}%`,
                          backgroundColor: vehicleClassColor(item.vehicle_class, idx),
                        }}
                      />
                    </div>
                  </div>
                );
              })
            ) : (
              <EmptyState title="No detections recorded" />
            )}
          </div>
        </section>
      </div>

      {/* SECTION E — Recent Violation Ledger */}
      <section className="rg-panel overflow-hidden">
        <SectionHeader
          index="05"
          title="Recent Speed Violations"
          subtitle="Select a record to inspect evidence & calibration metadata"
          right={
            <div className="flex items-center gap-2">
              <div className="relative">
                <Search className="pointer-events-none absolute left-2.5 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-ink-faint" />
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search track, class, zone..."
                  className="rg-input pl-8 py-1 text-xs w-44 sm:w-52"
                />
              </div>
              <Link to="/violations" className="text-xs font-medium text-brand hover:text-brand-hover whitespace-nowrap">
                Full log →
              </Link>
            </div>
          }
        />

        <div className="hidden md:block overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead className="bg-recessed/70 border-b border-line">
              <tr>
                <th className="rg-th">Track ID</th>
                <th className="rg-th">Class</th>
                <th className="rg-th text-right">Speed (km/h)</th>
                <th className="rg-th text-right">Limit</th>
                <th className="rg-th text-right">Excess</th>
                <th className="rg-th pl-6">Location</th>
                <th className="rg-th">Detected</th>
                <th className="rg-th">Severity</th>
                {!allSameOrigin && <th className="rg-th">Origin</th>}
              </tr>
            </thead>
            <tbody className="divide-y divide-line">
              {filteredViolations.length > 0 ? (
                filteredViolations.map((v) => (
                  <tr
                    key={v.id}
                    onClick={() => setSelectedViolation(v)}
                    className="cursor-pointer hover:bg-subtle transition-colors"
                  >
                    <td className="rg-td font-mono font-medium text-ink tabular-nums">TRK-{v.tracking_id}</td>
                    <td className="rg-td capitalize text-ink">{v.vehicle_class}</td>
                    <td className="rg-td text-right font-mono font-semibold text-ink tabular-nums">
                      {v.estimated_speed_kmh.toFixed(1)}
                    </td>
                    <td className="rg-td text-right font-mono text-ink-muted tabular-nums">
                      {v.speed_limit_kmh.toFixed(0)}
                    </td>
                    <td className="rg-td text-right font-mono font-semibold tabular-nums">
                      <span className={v.severity === 'critical' ? 'text-danger-text' : 'text-warn-text'}>
                        +{v.excess_speed_kmh.toFixed(1)}
                      </span>
                    </td>
                    <td className="rg-td pl-6 max-w-[220px] truncate text-ink-secondary">{v.zone_name}</td>
                    <td className="rg-td font-mono text-xs text-ink-muted tabular-nums">
                      {formatTimestamp(v.detection_timestamp)}
                    </td>
                    <td className="rg-td"><StatusIndicator label={v.severity} /></td>
                    {!allSameOrigin && <td className="rg-td"><OriginTag isDemo={v.is_demo} compact /></td>}
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={allSameOrigin ? 8 : 9}>
                    <EmptyState title="No matching violations" />
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {/* Mobile Card Stack */}
        <div className="md:hidden divide-y divide-line">
          {filteredViolations.length > 0 ? (
            filteredViolations.map((v) => (
              <button
                key={v.id}
                type="button"
                onClick={() => setSelectedViolation(v)}
                className="w-full text-left px-4 py-3 hover:bg-subtle transition-colors"
              >
                <div className="flex items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-xs font-semibold text-ink">TRK-{v.tracking_id}</span>
                    <span className="text-xs capitalize text-ink-secondary">{v.vehicle_class}</span>
                  </div>
                  <StatusIndicator label={v.severity} />
                </div>
                <div className="mt-1.5 flex items-baseline justify-between gap-2 text-xs">
                  <span className="text-ink-secondary truncate">{v.zone_name}</span>
                  <span className="font-mono font-semibold tabular-nums shrink-0 text-ink">
                    {v.estimated_speed_kmh.toFixed(1)}{' '}
                    <span className="text-ink-muted font-normal">/ {v.speed_limit_kmh.toFixed(0)} km/h</span>
                  </span>
                </div>
                <p className="mt-1 font-mono text-[10px] text-ink-muted">
                  {formatTimestamp(v.detection_timestamp)} · +{v.excess_speed_kmh.toFixed(1)} km/h excess
                </p>
              </button>
            ))
          ) : (
            <EmptyState title="No matching violations" />
          )}
        </div>
      </section>

      <PrototypeBanner />

      <ViolationModal violation={selectedViolation} onClose={() => setSelectedViolation(null)} />
    </div>
  );
};

const MetricCell: React.FC<{
  code: string;
  label: string;
  value: string | number;
  unit?: string;
  detail: string;
  tone?: 'default' | 'warn' | 'danger';
  className?: string;
}> = ({ code, label, value, unit, detail, tone = 'default', className = '' }) => {
  const color = tone === 'danger' ? 'text-danger-text' : tone === 'warn' ? 'text-warn-text' : 'text-ink';
  return (
    <div className={`px-4 py-3.5 ${className}`}>
      <div className="flex items-center justify-between gap-2">
        <p className="text-[11px] font-medium text-ink-secondary truncate">{label}</p>
        <span className="font-mono text-[9.5px] text-ink-faint shrink-0">{code}</span>
      </div>
      <p className={`mt-1.5 font-mono text-[25px] leading-[28px] font-semibold tabular-nums ${color}`}>
        {value}
        {unit && <span className="ml-1 text-[11px] font-normal text-ink-muted">{unit}</span>}
      </p>
      <p className="mt-1 text-[11px] text-ink-muted truncate">{detail}</p>
    </div>
  );
};
