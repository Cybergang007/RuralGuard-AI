import React, { useEffect, useMemo, useState } from 'react';
import { LayoutGrid, List, Search, Video } from 'lucide-react';
import { Link } from 'react-router-dom';
import { OriginTag, PrototypeBanner, RiskMeter, StatusIndicator } from '../components/Badges';
import { EmptyState, PageHeader, SectionHeader } from '../components/PageHeader';
import { listAlerts, listRiskZones } from '../services/api';
import type { AlertItem, MonitoringZone } from '../types';
import { formatCalibrationMethod, formatTimestamp, riskStripeClass } from '../utils/format';

export const LiveMonitoringPage: React.FC = () => {
  const [zones, setZones] = useState<MonitoringZone[]>([]);
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [viewMode, setViewMode] = useState<'table' | 'grid'>('table');
  const [search, setSearch] = useState('');
  const [riskFilter, setRiskFilter] = useState('');
  const [sortBy, setSortBy] = useState<'risk_score' | 'total_violations' | 'speed_limit_kmh'>('risk_score');

  useEffect(() => {
    const fetchAll = async () => {
      try {
        const [z, a] = await Promise.all([listRiskZones(), listAlerts(false)]);
        setZones(z);
        setAlerts(a.slice(0, 15));
      } catch {
        // retain current snapshot on transient error
      }
    };
    fetchAll();
    const timer = window.setInterval(fetchAll, 10000);
    return () => window.clearInterval(timer);
  }, []);

  const filteredZones = useMemo(() => {
    const q = search.trim().toLowerCase();
    return zones
      .filter((z) => {
        if (riskFilter && z.risk_level !== riskFilter) return false;
        if (q && !z.name.toLowerCase().includes(q) && !z.road_category.toLowerCase().includes(q)) return false;
        return true;
      })
      .sort((a, b) => b[sortBy] - a[sortBy]);
  }, [zones, search, riskFilter, sortBy]);

  return (
    <div className="space-y-5">
      <PageHeader
        index="01 // CHECKPOINT OPERATIONS"
        title="Zone Board"
        description="Operational status, calibration profile, and alert stream per rural monitoring checkpoint."
        actions={
          <>
            <div className="inline-flex rounded-sm border border-line-strong bg-recessed p-0.5">
              <button
                onClick={() => setViewMode('table')}
                className={`rounded-sm px-2 py-1 text-xs font-medium inline-flex items-center gap-1 transition-colors ${
                  viewMode === 'table'
                    ? 'bg-surface text-ink border border-line'
                    : 'text-ink-muted hover:text-ink border border-transparent'
                }`}
              >
                <List className="h-3.5 w-3.5" /> Table
              </button>
              <button
                onClick={() => setViewMode('grid')}
                className={`rounded-sm px-2 py-1 text-xs font-medium inline-flex items-center gap-1 transition-colors ${
                  viewMode === 'grid'
                    ? 'bg-surface text-ink border border-line'
                    : 'text-ink-muted hover:text-ink border border-transparent'
                }`}
              >
                <LayoutGrid className="h-3.5 w-3.5" /> Grid
              </button>
            </div>
            <Link to="/videos" className="rg-btn-primary">
              <Video className="h-3.5 w-3.5" /> Analyze video
            </Link>
          </>
        }
      />

      {/* Filter & Sort Toolbar */}
      <div className="rg-panel px-4 py-2.5 flex flex-wrap items-center gap-2.5 bg-subtle">
        <div className="relative flex-1 min-w-[180px] max-w-xs">
          <Search className="pointer-events-none absolute left-2.5 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-ink-faint" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Filter zone or road category..."
            className="rg-input pl-8 py-1 text-xs"
          />
        </div>
        <select className="rg-select" value={riskFilter} onChange={(e) => setRiskFilter(e.target.value)} aria-label="Filter by risk level">
          <option value="">All risk levels</option>
          <option value="critical">Critical</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </select>
        <select
          className="rg-select"
          value={sortBy}
          onChange={(e) => setSortBy(e.target.value as typeof sortBy)}
          aria-label="Sort zones"
        >
          <option value="risk_score">Sort: Risk score</option>
          <option value="total_violations">Sort: Violations</option>
          <option value="speed_limit_kmh">Sort: Speed limit</option>
        </select>
        <span className="ml-auto font-mono text-[11px] text-ink-muted tabular-nums">
          {filteredZones.length} of {zones.length}
        </span>
      </div>

      <div className="grid grid-cols-1 gap-5 xl:grid-cols-12 items-start">
        <div className="xl:col-span-8 min-w-0">
          {viewMode === 'table' ? (
            <div className="rg-panel overflow-hidden">
              <SectionHeader index="01" title="Monitoring Checkpoints" subtitle="Standby / recorded video input" />
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse">
                  <thead className="bg-recessed/70 border-b border-line">
                    <tr>
                      <th className="rg-th">Channel</th>
                      <th className="rg-th">Zone & Calibration</th>
                      <th className="rg-th text-right">Limit</th>
                      <th className="rg-th text-right">Veh.</th>
                      <th className="rg-th text-right">Viol.</th>
                      <th className="rg-th text-right">Avg (km/h)</th>
                      <th className="rg-th">Risk</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-line">
                    {filteredZones.length > 0 ? (
                      filteredZones.map((zone) => (
                        <tr key={zone.id} className={`border-l-[3px] hover:bg-subtle transition-colors ${riskStripeClass(zone.risk_level)}`}>
                          <td className="rg-td font-mono text-xs text-ink-muted">CAM-{String(zone.id).padStart(2, '0')}</td>
                          <td className="rg-td whitespace-normal min-w-[200px]">
                            <Link to={`/violations?zone_id=${zone.id}`} className="font-medium text-ink hover:text-brand">
                              {zone.name}
                            </Link>
                            <p className="text-[11px] text-ink-muted">
                              {zone.road_category} · {formatCalibrationMethod(zone.calibration?.method)}
                            </p>
                          </td>
                          <td className="rg-td text-right font-mono tabular-nums text-ink-muted">{zone.speed_limit_kmh}</td>
                          <td className="rg-td text-right font-mono tabular-nums text-ink">{zone.total_vehicles}</td>
                          <td className="rg-td text-right font-mono font-semibold tabular-nums text-danger-text">{zone.total_violations}</td>
                          <td className="rg-td text-right font-mono tabular-nums text-ink">
                            {zone.avg_speed_kmh !== null ? zone.avg_speed_kmh.toFixed(1) : '—'}
                          </td>
                          <td className="rg-td"><StatusIndicator label={zone.risk_level} /></td>
                        </tr>
                      ))
                    ) : (
                      <tr><td colSpan={7}><EmptyState title="No checkpoints match filter" /></td></tr>
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              {filteredZones.map((zone) => (
                <Link
                  key={zone.id}
                  to={`/violations?zone_id=${zone.id}`}
                  className={`rg-panel border-l-[3px] overflow-hidden block hover:border-line-focus transition-colors ${riskStripeClass(zone.risk_level)}`}
                >
                  <div className="flex items-center justify-between border-b border-line bg-subtle px-4 py-2">
                    <span className="font-mono text-[10.5px] text-ink-secondary">
                      CAM-{String(zone.id).padStart(2, '0')} · STANDBY
                    </span>
                    <StatusIndicator label={zone.risk_level} pill />
                  </div>
                  <div className="p-4 space-y-3">
                    <div className="flex items-start justify-between gap-2">
                      <div className="min-w-0">
                        <p className="text-[13px] font-semibold text-ink truncate">{zone.name}</p>
                        <p className="text-[11px] text-ink-muted mt-0.5">
                          {zone.road_category} · {formatCalibrationMethod(zone.calibration?.method)}
                        </p>
                      </div>
                      {zone.is_demo && <OriginTag isDemo compact />}
                    </div>
                    <RiskMeter score={zone.risk_score} level={zone.risk_level} />
                    <dl className="grid grid-cols-4 gap-2 pt-2 border-t border-line text-xs">
                      <div>
                        <dt className="font-mono text-[9.5px] uppercase text-ink-muted">Limit</dt>
                        <dd className="font-mono font-semibold text-warn-text tabular-nums">{zone.speed_limit_kmh}</dd>
                      </div>
                      <div>
                        <dt className="font-mono text-[9.5px] uppercase text-ink-muted">Veh.</dt>
                        <dd className="font-mono font-semibold text-ink tabular-nums">{zone.total_vehicles}</dd>
                      </div>
                      <div>
                        <dt className="font-mono text-[9.5px] uppercase text-ink-muted">Viol.</dt>
                        <dd className="font-mono font-semibold text-danger-text tabular-nums">{zone.total_violations}</dd>
                      </div>
                      <div>
                        <dt className="font-mono text-[9.5px] uppercase text-ink-muted">Avg</dt>
                        <dd className="font-mono font-semibold text-ink tabular-nums">
                          {zone.avg_speed_kmh !== null ? zone.avg_speed_kmh.toFixed(0) : '—'}
                        </dd>
                      </div>
                    </dl>
                  </div>
                </Link>
              ))}
              {filteredZones.length % 2 === 1 && (
                <Link
                  to="/risk-zones"
                  className="hidden sm:flex flex-col items-center justify-center rounded-md border border-dashed border-line-strong bg-canvas px-5 py-8 text-center hover:border-brand hover:bg-brand-tint/40 transition-colors"
                >
                  <p className="text-xs font-semibold text-ink">+ Register another zone</p>
                  <p className="mt-1 text-[11px] text-ink-muted">Configure speed limit & calibration profile</p>
                </Link>
              )}
            </div>
          )}
        </div>

        <aside className="rg-panel xl:col-span-4 flex flex-col max-h-[470px] overflow-hidden">
          <SectionHeader
            index="02"
            title="Event Stream"
            right={<span className="font-mono text-[10px] text-ink-muted tabular-nums">{alerts.length} recent</span>}
          />
          <div className="flex-1 overflow-y-auto divide-y divide-line">
            {alerts.length === 0 ? (
              <EmptyState title="No events logged" />
            ) : (
              alerts.map((a) => (
                <div key={a.id} className="px-4 py-3 text-xs hover:bg-subtle transition-colors">
                  <div className="flex items-center justify-between gap-2">
                    <StatusIndicator label={a.severity} />
                    <span className="font-mono text-[10px] text-ink-muted tabular-nums">
                      {formatTimestamp(a.created_at)}
                    </span>
                  </div>
                  <p className="mt-1 font-medium text-ink">{a.title}</p>
                  <p className="mt-0.5 text-ink-secondary leading-relaxed line-clamp-2">{a.message}</p>
                </div>
              ))
            )}
          </div>
        </aside>
      </div>

      <PrototypeBanner message="No physical RTSP roadside cameras are connected in prototype mode. Checkpoint cards display stored database telemetry and configured calibration profiles." />
    </div>
  );
};
