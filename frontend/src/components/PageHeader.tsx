import React from 'react';

interface PageHeaderProps {
  index?: string;
  title: string;
  description?: string;
  badge?: React.ReactNode;
  actions?: React.ReactNode;
}

export const PageHeader: React.FC<PageHeaderProps> = ({ index, title, description, badge, actions }) => (
  <div className="flex flex-col gap-3 border-b border-line pb-3.5 sm:flex-row sm:items-end sm:justify-between">
    <div className="min-w-0">
      {index && (
        <p className="font-mono text-[10px] font-semibold uppercase tracking-[0.12em] text-brand mb-0.5">
          {index}
        </p>
      )}
      <div className="flex flex-wrap items-center gap-2.5">
        <h1 className="text-[19px] leading-[26px] font-semibold tracking-[-0.015em] text-ink">{title}</h1>
        {badge}
      </div>
      {description && <p className="mt-0.5 text-[12.5px] text-ink-muted max-w-2xl">{description}</p>}
    </div>
    {actions && <div className="flex flex-wrap items-center gap-2 shrink-0">{actions}</div>}
  </div>
);

export const SectionHeader: React.FC<{
  index: string;
  title: string;
  subtitle?: string;
  right?: React.ReactNode;
}> = ({ index, title, subtitle, right }) => (
  <div className="rg-section-head">
    <div className="min-w-0 flex items-baseline gap-2.5 flex-wrap">
      <span className="rg-section-index">{index}</span>
      <h2 className="text-[13px] font-semibold text-ink tracking-[-0.005em]">{title}</h2>
      {subtitle && <span className="text-[11px] text-ink-muted hidden sm:inline">· {subtitle}</span>}
    </div>
    {right && <div className="flex items-center gap-2 shrink-0">{right}</div>}
  </div>
);

export const EmptyState: React.FC<{
  title: string;
  description?: string;
  action?: React.ReactNode;
}> = ({ title, description, action }) => (
  <div className="flex flex-col items-center justify-center px-6 py-10 text-center">
    <p className="text-[13px] font-medium text-ink-secondary">{title}</p>
    {description && <p className="mt-1 text-xs text-ink-muted max-w-md">{description}</p>}
    {action && <div className="mt-3.5">{action}</div>}
  </div>
);
