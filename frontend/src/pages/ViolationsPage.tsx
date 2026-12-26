import React, { useEffect, useMemo, useState } from 'react';
import { ArrowUpDown, ChevronLeft, ChevronRight, Search } from 'lucide-react';
import { useSearchParams } from 'react-router-dom';
import { OriginTag, PrototypeBanner, StatusIndicator } from '../components/Badges';
import { EmptyState, PageHeader } from '../components/PageHeader';
import { ViolationModal } from '../components/ViolationModal';
import { listRiskZones, listViolations } from '../services/api';
import type { DataSourceFilter, MonitoringZone, SpeedViolation } from '../types';
import { formatTimestamp } from '../utils/format';

type SortKey = 'detection_timestamp' | 'estimated_speed_kmh' | 'excess_speed_kmh';
const PAGE_SIZE = 15;

export const ViolationsPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const [violations, setViolations] = useState<SpeedViolation[]>([]);
  const [zones, setZones] = useState<MonitoringZone[]>([]);
  const [severity, setSeverity] = useState('');
  const [vehicleClass, setVehicleClass] = useState('');
  const [zoneId, setZoneId] = useState(searchParams.get('zone_id') ?? '');
  const [source, setSource] = useState<DataSourceFilter>('all');
  const [search, setSearch] = useState('');
  const [sortKey, setSortKey] = useState<SortKey>('detection_timestamp');
  const [sortDesc, setSortDesc] = useState(true);
  const [page, setPage] = useState(1);
  const [activeId, setActiveId] = useState<number | null>(null);

  useEffect(() => {
    listRiskZones().then(setZones).catch(() => {});
  }, []);

  useEffect(() => {
    listViolations({
      severity: severity || undefined,
      vehicle_class: vehicleClass || undefined,
      zone_id: zoneId ? Number(zoneId) : undefined,
      data_source: source,
    })
      .then((rows) => {
        setViolations(rows);
        setPage(1);
      })
      .catch(() => {});
  }, [severity, vehicleClass, zoneId, source]);

  const toggleSort = (key: SortKey) => {
    if (sortKey === key) setSortDesc((d) => !d);
    else {
      setSortKey(key);
      setSortDesc(true);
    }
    setPage(1);
  };

  const rows = useMemo(() => {
    const q = search.trim().toLowerCase();
    const filtered = q
      ? violations.filter(
          (v) =>
            String(v.tracking_id).includes(q) ||
            v.vehicle_class.toLowerCase().includes(q) ||
            (v.zone_name ?? '').toLowerCase().includes(q),
        )
      : violations;

    return [...filtered].sort((a, b) => {
      const av = sortKey === 'detection_timestamp' ? new Date(a.detection_timestamp).getTime() : a[sortKey];
      const bv = sortKey === 'detection_timestamp' ? new Date(b.detection_timestamp).getTime() : b[sortKey];
      return sortDesc ? bv - av : av - bv;
    });
  }, [violations, search, sortKey, sortDesc]);

  const totalPages = Math.max(1, Math.ceil(rows.length / PAGE_SIZE));
  const safePage = Math.min(page, totalPages);
  const pageRows = rows.slice((safePage - 1) * PAGE_SIZE, safePage * PAGE_SIZE);

  const activeIdx = activeId !== null ? rows.findIndex((r) => r.id === activeId) : -1;
  const activeViolation = activeIdx >= 0 ? rows[activeIdx] : null;
  const allSameOrigin = rows.length > 0 && rows.every((r) => r.is_demo === rows[0].is_demo);

  return (
    <div className="space-y-5">
      <PageHeader
        index="03 // VIOLATION INVESTIGATION LEDGER"
        title="Speed Violations"
        description="Deduplicated speed-limit exceedance log with calibration metadata and evidence review."
        badge={allSameOrigin && rows[0]?.is_demo ? <OriginTag isDemo /> : undefined}
      />

      <div className="rg-panel overflow-hidden">
        <div className="border-b border-line bg-subtle px-4 py-3 space-y-2.5 sm:space-y-0 sm:flex sm:flex-wrap sm:items-center sm:gap-2">
          <div className="relative w-full sm:w-60">
            <Search className="pointer-events-none absolute left-2.5 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-ink-faint" />
            <input
              type="text"
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setPage(1);
              }}
              placeholder="Search track ID, class, zone..."
              className="rg-input pl-8 py-1.5 text-xs"
            />
          </div>

          <div className="grid grid-cols-2 sm:flex sm:flex-wrap items-center gap-2">
            <select className="rg-select w-full sm:w-auto" value={zoneId} onChange={(e) => setZoneId(e.target.value)} aria-label="Filter by zone">
              <option value="">All zones</option>
              {zones.map((z) => (
                <option key={z.id} value={z.id}>{z.name}</option>
              ))}
            </select>

            <select className="rg-select w-full sm:w-auto" value={severity} onChange={(e) => setSeverity(e.target.value)} aria-label="Filter by severity">
              <option value="">All severities</option>
              <option value="warning">Warning</option>
              <option value="critical">Critical</option>
            </select>

            <select className="rg-select w-full sm:w-auto" value={vehicleClass} onChange={(e) => setVehicleClass(e.target.value)} aria-label="Filter by class">
              <option value="">All classes</option>
              <option value="car">Car</option>
              <option value="motorcycle">Motorcycle</option>
              <option value="bus">Bus</option>
              <option value="truck">Truck</option>
            </select>

            <select className="rg-select w-full sm:w-auto" value={source} onChange={(e) => setSource(e.target.value as DataSourceFilter)} aria-label="Filter by data source">
              <option value="all">All sources</option>
              <option value="real">Measured only</option>
              <option value="demo">Demo only</option>
            </select>
          </div>

          <span className="block sm:ml-auto font-mono text-[11px] text-ink-muted tabular-nums">
            {rows.length} record{rows.length === 1 ? '' : 's'}
          </span>
        </div>

        <div className="hidden md:block overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead className="bg-recessed/70 border-b border-line">
              <tr>
                <th className="rg-th">Track ID</th>
                <th className="rg-th">Class</th>
                <th className="rg-th text-right">
                  <button type="button" onClick={() => toggleSort('estimated_speed_kmh')} className="inline-flex items-center gap-1 hover:text-ink uppercase">
                    Speed (km/h) <ArrowUpDown className="h-3 w-3" />
                  </button>
                </th>
                <th className="rg-th text-right">Limit</th>
                <th className="rg-th text-right">
                  <button type="button" onClick={() => toggleSort('excess_speed_kmh')} className="inline-flex items-center gap-1 hover:text-ink uppercase">
                    Excess <ArrowUpDown className="h-3 w-3" />
                  </button>
                </th>
                <th className="rg-th pl-6">Location</th>
                <th className="rg-th">
                  <button type="button" onClick={() => toggleSort('detection_timestamp')} className="inline-flex items-center gap-1 hover:text-ink uppercase">
                    Detected <ArrowUpDown className="h-3 w-3" />
                  </button>
                </th>
                <th className="rg-th">Severity</th>
                {!allSameOrigin && <th className="rg-th">Origin</th>}
                <th className="rg-th text-right">Detail</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-line">
              {pageRows.length > 0 ? (
                pageRows.map((v) => (
                  <tr key={v.id} onClick={() => setActiveId(v.id)} className="cursor-pointer hover:bg-subtle transition-colors">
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
                    <td className="rg-td text-right">
                      <button
                        type="button"
                        onClick={(e) => {
                          e.stopPropagation();
                          setActiveId(v.id);
                        }}
                        className="text-xs font-medium text-brand hover:text-brand-hover"
                      >
                        Inspect
                      </button>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={allSameOrigin ? 9 : 10}>
                    <EmptyState title="No violations match filters" description="Adjust search terms, zone selection, or severity filters." />
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        <div className="md:hidden divide-y divide-line">
          {pageRows.length > 0 ? (
            pageRows.map((v) => (
              <button
                key={v.id}
                type="button"
                onClick={() => setActiveId(v.id)}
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
                <div className="mt-1 flex items-center justify-between text-[10px] font-mono text-ink-muted">
                  <span>{formatTimestamp(v.detection_timestamp)}</span>
                  <span className={v.severity === 'critical' ? 'text-danger-text font-semibold' : 'text-warn-text font-semibold'}>
                    +{v.excess_speed_kmh.toFixed(1)} km/h
                  </span>
                </div>
              </button>
            ))
          ) : (
            <EmptyState title="No violations match filters" />
          )}
        </div>

        {totalPages > 1 && (
          <div className="flex items-center justify-between border-t border-line bg-subtle px-4 py-2.5 text-xs">
            <span className="font-mono text-[11px] text-ink-muted tabular-nums">
              Page {safePage} of {totalPages} · {(safePage - 1) * PAGE_SIZE + 1}–
              {Math.min(safePage * PAGE_SIZE, rows.length)} of {rows.length}
            </span>
            <div className="flex items-center gap-1.5">
              <button
                type="button"
                disabled={safePage <= 1}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                className="rg-btn-secondary py-1 px-2"
              >
                <ChevronLeft className="h-3.5 w-3.5" /> Prev
              </button>
              <button
                type="button"
                disabled={safePage >= totalPages}
                onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                className="rg-btn-secondary py-1 px-2"
              >
                Next <ChevronRight className="h-3.5 w-3.5" />
              </button>
            </div>
          </div>
        )}
      </div>

      <PrototypeBanner />

      <ViolationModal
        violation={activeViolation}
        onClose={() => setActiveId(null)}
        onPrev={activeIdx > 0 ? () => setActiveId(rows[activeIdx - 1].id) : undefined}
        onNext={activeIdx >= 0 && activeIdx < rows.length - 1 ? () => setActiveId(rows[activeIdx + 1].id) : undefined}
        indexLabel={activeIdx >= 0 ? `${activeIdx + 1} of ${rows.length}` : undefined}
      />
    </div>
  );
};
