import React, { useEffect } from 'react';
import { Bell, Check, X } from 'lucide-react';
import type { AlertItem } from '../types';
import { formatTimestamp } from '../utils/format';
import { OriginTag, StatusIndicator } from './Badges';

interface AlertDrawerProps {
  open: boolean;
  onClose: () => void;
  alerts: AlertItem[];
  onAcknowledge: (alertId: number) => void;
}

export const AlertDrawer: React.FC<AlertDrawerProps> = ({ open, onClose, alerts, onAcknowledge }) => {
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [open, onClose]);

  if (!open) return null;

  const openCount = alerts.filter((a) => !a.is_acknowledged).length;

  return (
    <div className="fixed inset-0 z-50 flex justify-end" role="dialog" aria-modal="true" aria-label="Safety alerts">
      <div className="absolute inset-0 bg-rail/45" onClick={onClose} />
      <aside className="relative flex h-full w-full max-w-md flex-col border-l border-line-strong bg-surface shadow-popover">
        <div className="flex items-center justify-between border-b border-line bg-subtle px-5 py-3">
          <div className="flex items-center gap-2">
            <Bell className="h-4 w-4 text-brand" />
            <h2 className="text-sm font-semibold text-ink">Safety Alerts</h2>
            <span className="rounded-sm bg-recessed border border-line px-1.5 py-0.5 font-mono text-[10px] font-semibold text-ink-secondary tabular-nums">
              {openCount} open
            </span>
          </div>
          <button
            onClick={onClose}
            className="rounded p-1 text-ink-muted hover:bg-recessed hover:text-ink transition-colors"
            aria-label="Close alerts panel"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="border-b border-line bg-canvas px-5 py-2 text-[11px] text-ink-muted">
          Dashboard notifications only. External SMS, WhatsApp, or police dispatch are not integrated.
        </div>

        <div className="flex-1 overflow-y-auto divide-y divide-line">
          {alerts.length === 0 ? (
            <div className="px-6 py-16 text-center text-xs text-ink-muted">No alerts recorded yet.</div>
          ) : (
            alerts.map((alert) => (
              <div
                key={alert.id}
                className={`border-l-[3px] px-4 py-3 transition-colors ${
                  alert.severity === 'critical'
                    ? 'border-l-danger'
                    : alert.severity === 'warning'
                      ? 'border-l-warn'
                      : 'border-l-brand-secondary'
                } ${alert.is_acknowledged ? 'opacity-60 bg-canvas/70' : 'bg-surface hover:bg-subtle'}`}
              >
                <div className="flex items-center justify-between gap-2">
                  <StatusIndicator label={alert.severity} pill />
                  <div className="flex items-center gap-2">
                    {alert.is_demo && <OriginTag isDemo compact />}
                    <span className="font-mono text-[10px] text-ink-muted tabular-nums">
                      {formatTimestamp(alert.created_at)}
                    </span>
                  </div>
                </div>
                <p className="mt-1.5 text-[12.5px] font-semibold text-ink">{alert.title}</p>
                <p className="mt-0.5 text-xs leading-relaxed text-ink-secondary">{alert.message}</p>
                <div className="mt-2.5 flex items-center justify-between gap-2">
                  <span className="text-[11px] text-ink-muted truncate">{alert.zone_name ?? 'System'}</span>
                  {alert.is_acknowledged ? (
                    <span className="inline-flex items-center gap-1 text-[11px] font-medium text-safe-text">
                      <Check className="h-3 w-3" /> Acknowledged
                    </span>
                  ) : (
                    <button
                      onClick={() => onAcknowledge(alert.id)}
                      className="rg-btn-secondary px-2.5 py-1 text-[11px]"
                    >
                      Acknowledge
                    </button>
                  )}
                </div>
              </div>
            ))
          )}
        </div>
      </aside>
    </div>
  );
};
