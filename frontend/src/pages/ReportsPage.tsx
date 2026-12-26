import React, { useEffect, useState } from 'react';
import { Download, Printer } from 'lucide-react';
import { OriginTag } from '../components/Badges';
import { PageHeader } from '../components/PageHeader';
import { API_BASE_URL, getAnalyticsOverview } from '../services/api';
import type { AnalyticsOverview, DataSourceFilter } from '../types';

export const ReportsPage: React.FC = () => {
  const [source, setSource] = useState<DataSourceFilter>('all');
  const [overview, setOverview] = useState<AnalyticsOverview | null>(null);

  useEffect(() => {
    getAnalyticsOverview({ data_source: source }).then(setOverview).catch(() => {});
  }, [source]);

  const downloadUrl = (format: 'csv' | 'json') =>
    `${API_BASE_URL}/reports/export?format=${format}&data_source=${source}`;

  const allSameOrigin =
    overview !== null &&
    overview.zone_comparison.length > 0 &&
    overview.zone_comparison.every((z) => z.is_demo === overview.zone_comparison[0].is_demo);

  return (
    <div className="space-y-5">
      <div className="no-print">
        <PageHeader
          index="06 // BRIEFINGS & DATA EXPORT"
          title="Reports"
          description="Generate printable briefings or export structured speed-violation datasets."
          actions={
            <>
              <select
                className="rg-select"
                value={source}
                onChange={(e) => setSource(e.target.value as DataSourceFilter)}
                aria-label="Report data source"
              >
                <option value="all">All sources</option>
                <option value="real">Measured only</option>
                <option value="demo">Demo only</option>
              </select>
              <a href={downloadUrl('csv')} className="rg-btn-primary">
                <Download className="h-3.5 w-3.5" /> Export CSV
              </a>
              <a href={downloadUrl('json')} target="_blank" rel="noreferrer" className="rg-btn-secondary">
                <Download className="h-3.5 w-3.5" /> Export JSON
              </a>
              <button onClick={() => window.print()} className="rg-btn-secondary">
                <Printer className="h-3.5 w-3.5" /> Print Briefing
              </button>
            </>
          }
        />
      </div>

      <article className="rg-panel mx-auto max-w-[880px] overflow-hidden">
        <div className="flex flex-wrap items-start justify-between gap-4 border-b border-line bg-subtle px-7 py-5">
          <div>
            <p className="font-mono text-[10px] font-semibold uppercase tracking-[0.14em] text-brand">
              RuralGuard AI // Technical Safety Briefing
            </p>
            <h2 className="mt-1 text-xl font-semibold text-ink tracking-[-0.015em]">
              Rural Road Speed Safety Summary
            </h2>
            <p className="mt-1 font-mono text-[11px] text-ink-muted">
              Generated {new Date().toLocaleString()} · Scope: {source.toUpperCase()}
            </p>
          </div>
          {overview?.contains_demo_data && <OriginTag isDemo />}
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 border-b border-line">
          <ReportMetric label="Vehicles Observed" value={overview?.summary.total_vehicles_detected ?? 0} className="border-r border-b sm:border-b-0 border-line" />
          <ReportMetric label="Speed Violations" value={overview?.summary.total_violations ?? 0} className="border-b sm:border-b-0 sm:border-r border-line" />
          <ReportMetric label="Violation Rate" value={`${(overview?.summary.speed_violation_pct ?? 0).toFixed(1)}%`} className="border-r border-line" />
          <ReportMetric label="Avg Est. Speed" value={`${(overview?.summary.average_estimated_speed_kmh ?? 0).toFixed(1)} km/h`} />
        </div>

        <div className="pt-5">
          <h3 className="px-7 pb-3 font-mono text-[10.5px] font-semibold uppercase tracking-wider text-ink-muted">
            Priority Monitoring Zones
          </h3>
          <div className="overflow-x-auto border-t border-line">
            <table className="w-full text-left border-collapse">
              <thead className="bg-recessed/70 border-b border-line">
                <tr>
                  <th className="rg-th pl-7">Zone Name</th>
                  <th className="rg-th text-right">Limit (km/h)</th>
                  <th className="rg-th text-right">Vehicles</th>
                  <th className="rg-th text-right">Violations</th>
                  <th className="rg-th text-right pr-7">Risk Score</th>
                  {!allSameOrigin && <th className="rg-th pr-7">Origin</th>}
                </tr>
              </thead>
              <tbody className="divide-y divide-line">
                {(overview?.zone_comparison ?? []).map((z) => (
                  <tr key={z.zone_id}>
                    <td className="rg-td pl-7 font-medium text-ink">{z.zone_name}</td>
                    <td className="rg-td text-right font-mono tabular-nums text-ink-muted">{z.speed_limit_kmh}</td>
                    <td className="rg-td text-right font-mono tabular-nums text-ink">{z.vehicles}</td>
                    <td className="rg-td text-right font-mono font-medium tabular-nums text-danger-text">{z.violations}</td>
                    <td className="rg-td text-right pr-7 font-mono font-semibold tabular-nums text-ink">
                      {z.risk_score.toFixed(1)}
                    </td>
                    {!allSameOrigin && (
                      <td className="rg-td pr-7 font-mono text-[11px] text-ink-muted">
                        {z.is_demo ? 'DEMO' : 'MEASURED'}
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="border-t border-line bg-subtle px-7 py-3.5 text-[11px] text-ink-muted leading-relaxed">
          <strong className="font-semibold text-ink">Prototype disclaimer:</strong> Speed values in this briefing are
          calibrated monocular video estimates for decision-support only and do not constitute certified enforcement
          measurements. Field calibration and validation are required before real-world deployment.
        </div>
      </article>
    </div>
  );
};

const ReportMetric: React.FC<{ label: string; value: string | number; className?: string }> = ({
  label,
  value,
  className = '',
}) => (
  <div className={`px-6 py-4 ${className}`}>
    <p className="font-mono text-[10px] font-semibold uppercase tracking-wider text-ink-muted">{label}</p>
    <p className="mt-1 font-mono text-2xl font-semibold text-ink tabular-nums">{value}</p>
  </div>
);
