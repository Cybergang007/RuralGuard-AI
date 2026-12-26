import React from 'react';
import { riskBarHex, statusDotColor, statusPillClasses, statusTextColor } from '../utils/format';

export const StatusIndicator: React.FC<{
  label: string;
  variant?: string;
  pill?: boolean;
}> = ({ label, variant, pill = false }) => {
  const key = variant ?? label;
  if (pill) {
    return (
      <span
        className={`inline-flex items-center gap-1.5 rounded-sm px-1.5 py-0.5 font-mono text-[10px] font-semibold uppercase tracking-wider ${statusPillClasses(key)}`}
      >
        <span className={`h-1.5 w-1.5 rounded-full ${statusDotColor(key)}`} />
        {label}
      </span>
    );
  }
  return (
    <span className={`inline-flex items-center gap-1.5 text-xs font-medium capitalize ${statusTextColor(key)}`}>
      <span className={`h-1.5 w-1.5 rounded-full ${statusDotColor(key)}`} />
      {label}
    </span>
  );
};

export const OriginTag: React.FC<{ isDemo: boolean; compact?: boolean }> = ({ isDemo, compact = false }) => {
  if (isDemo) {
    return (
      <span
        className="inline-flex items-center rounded-sm border border-warn-border bg-warn-tint px-1.5 py-0.5 font-mono text-[10px] font-semibold uppercase tracking-wider text-warn-text"
        title="Seeded demonstration dataset — not real-time camera measurements"
      >
        {compact ? 'DEMO' : 'DEMO DATASET'}
      </span>
    );
  }
  return (
    <span
      className="inline-flex items-center rounded-sm border border-safe-border bg-safe-tint px-1.5 py-0.5 font-mono text-[10px] font-semibold uppercase tracking-wider text-safe-text"
      title="Processed with YOLOv8 and ByteTrack from uploaded road video"
    >
      {compact ? 'LIVE AI' : 'MEASURED'}
    </span>
  );
};

/** 10-segment technical risk instrument meter — distinct from generic rounded progress bars. */
export const RiskMeter: React.FC<{ score: number; level: string }> = ({ score, level }) => {
  const filled = Math.max(0, Math.min(10, Math.round(score / 10)));
  const color = riskBarHex(level);
  return (
    <div className="flex items-center gap-[2px]" aria-label={`Risk score ${score} out of 100`}>
      {Array.from({ length: 10 }).map((_, idx) => (
        <span
          key={idx}
          className="h-2.5 flex-1 rounded-[1px]"
          style={{ backgroundColor: idx < filled ? color : '#E4E7E1' }}
        />
      ))}
    </div>
  );
};

export const NoticeLine: React.FC<{ children: React.ReactNode; tone?: 'neutral' | 'warn' | 'error' | 'ok' }> = ({
  children,
  tone = 'neutral',
}) => {
  const styles = {
    neutral: 'border-line bg-subtle text-ink-secondary',
    warn: 'border-warn-border bg-warn-tint text-warn-text',
    error: 'border-danger-border bg-danger-tint text-danger-text',
    ok: 'border-safe-border bg-safe-tint text-safe-text',
  }[tone];

  return (
    <div className={`rounded-sm border px-3.5 py-2 text-xs leading-relaxed ${styles}`}>
      {children}
    </div>
  );
};

export const PrototypeBanner: React.FC<{ message?: string }> = ({ message }) => (
  <div className="flex items-start gap-2.5 border-t border-line pt-3 text-[11px] text-ink-muted leading-relaxed">
    <span className="font-mono text-[10px] font-semibold uppercase tracking-wider text-ink-secondary shrink-0 mt-px">
      Note
    </span>
    <p>
      {message ??
        'Decision-support prototype: displayed speeds are calibrated video estimates and do not constitute certified enforcement measurements. Field calibration and validation are required before operational deployment.'}
    </p>
  </div>
);
