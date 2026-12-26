import React, { useEffect } from 'react';
import { ChevronLeft, ChevronRight, X } from 'lucide-react';
import { resolveApiMediaUrl } from '../services/api';
import type { SpeedViolation } from '../types';
import { formatCalibrationMethod, formatTimestamp } from '../utils/format';
import { OriginTag, StatusIndicator } from './Badges';

interface ViolationModalProps {
  violation: SpeedViolation | null;
  onClose: () => void;
  onPrev?: () => void;
  onNext?: () => void;
  indexLabel?: string;
}

export const ViolationModal: React.FC<ViolationModalProps> = ({
  violation,
  onClose,
  onPrev,
  onNext,
  indexLabel,
}) => {
  useEffect(() => {
    if (!violation) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
      if (e.key === 'ArrowLeft' && onPrev) onPrev();
      if (e.key === 'ArrowRight' && onNext) onNext();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [violation, onClose, onPrev, onNext]);

  if (!violation) return null;

  const isCritical = violation.severity === 'critical';
  const speedTone = isCritical ? 'text-danger-text' : 'text-warn-text';

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-rail/55 p-4"
      role="dialog"
      aria-modal="true"
      aria-label={`Violation record ${violation.tracking_id}`}
      onClick={onClose}
    >
      <div
        className="w-full max-w-xl rounded-md border border-line-strong bg-surface shadow-popover overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between border-b border-line bg-subtle px-5 py-3">
          <div className="flex items-center gap-2.5 min-w-0">
            <h3 className="font-mono text-sm font-semibold text-ink truncate">
              TRK-{violation.tracking_id}
            </h3>
            <StatusIndicator label={violation.severity} pill />
            {violation.is_demo && <OriginTag isDemo compact />}
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded p-1 text-ink-muted hover:bg-recessed hover:text-ink"
            aria-label="Close modal"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="p-5 space-y-4">
          {violation.evidence_frame_url ? (
            <div className="rounded-sm bg-stage p-1.5 border border-rail-border">
              <img
                src={resolveApiMediaUrl(violation.evidence_frame_url) ?? ''}
                alt={`Evidence snapshot for track ${violation.tracking_id}`}
                className="w-full rounded-[2px]"
              />
            </div>
          ) : (
            <div className="rounded-sm border border-dashed border-line-strong bg-canvas px-4 py-5 text-center text-xs text-ink-muted">
              {violation.is_demo
                ? 'Demonstration record — no video evidence frame exists. Upload real footage in Video Analysis to capture annotated evidence.'
                : 'No evidence frame image captured for this tracking event.'}
            </div>
          )}

          <dl className="grid grid-cols-2 sm:grid-cols-3 gap-x-5 gap-y-3.5 border-t border-line pt-4">
            <div>
              <dt className="font-mono text-[10px] font-semibold uppercase tracking-wider text-ink-muted">Est. Speed</dt>
              <dd className={`mt-0.5 font-mono text-sm font-semibold tabular-nums ${speedTone}`}>
                {violation.estimated_speed_kmh.toFixed(1)} <span className="text-xs font-normal text-ink-muted">km/h</span>
              </dd>
            </div>
            <div>
              <dt className="font-mono text-[10px] font-semibold uppercase tracking-wider text-ink-muted">Speed Limit</dt>
              <dd className="mt-0.5 font-mono text-sm font-medium text-ink tabular-nums">
                {violation.speed_limit_kmh.toFixed(0)} <span className="text-xs font-normal text-ink-muted">km/h</span>
              </dd>
            </div>
            <div>
              <dt className="font-mono text-[10px] font-semibold uppercase tracking-wider text-ink-muted">Excess</dt>
              <dd className={`mt-0.5 font-mono text-sm font-semibold tabular-nums ${speedTone}`}>
                +{violation.excess_speed_kmh.toFixed(1)} <span className="text-xs font-normal text-ink-muted">km/h</span>
              </dd>
            </div>
            <div>
              <dt className="font-mono text-[10px] font-semibold uppercase tracking-wider text-ink-muted">Vehicle Class</dt>
              <dd className="mt-0.5 text-[13px] font-medium text-ink capitalize">{violation.vehicle_class}</dd>
            </div>
            <div>
              <dt className="font-mono text-[10px] font-semibold uppercase tracking-wider text-ink-muted">Calibration</dt>
              <dd className="mt-0.5 text-[13px] text-ink">{formatCalibrationMethod(violation.calibration_method)}</dd>
            </div>
            <div>
              <dt className="font-mono text-[10px] font-semibold uppercase tracking-wider text-ink-muted">Quality</dt>
              <dd className="mt-0.5 text-[13px] text-ink">{violation.is_reliable ? 'Reliable' : 'Flagged'}</dd>
            </div>
            <div className="col-span-2">
              <dt className="font-mono text-[10px] font-semibold uppercase tracking-wider text-ink-muted">Monitoring Zone</dt>
              <dd className="mt-0.5 text-[13px] text-ink">{violation.zone_name ?? 'General Rural Road'}</dd>
            </div>
            <div>
              <dt className="font-mono text-[10px] font-semibold uppercase tracking-wider text-ink-muted">Detected</dt>
              <dd className="mt-0.5 font-mono text-xs text-ink tabular-nums">
                {formatTimestamp(violation.detection_timestamp)}
              </dd>
            </div>
          </dl>
        </div>

        {(onPrev || onNext) && (
          <div className="flex items-center justify-between border-t border-line bg-subtle px-5 py-2.5 text-xs">
            <button type="button" onClick={onPrev} disabled={!onPrev} className="rg-btn-secondary py-1">
              <ChevronLeft className="h-3.5 w-3.5" /> Previous
            </button>
            {indexLabel && <span className="font-mono text-[11px] text-ink-muted tabular-nums">{indexLabel}</span>}
            <button type="button" onClick={onNext} disabled={!onNext} className="rg-btn-secondary py-1">
              Next <ChevronRight className="h-3.5 w-3.5" />
            </button>
          </div>
        )}
      </div>
    </div>
  );
};
