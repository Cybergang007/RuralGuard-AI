import React, { useState } from 'react';
import { NavLink, Outlet } from 'react-router-dom';
import {
  BarChart3,
  Bell,
  FileText,
  Gauge,
  Map,
  Menu,
  PanelLeftClose,
  PanelLeftOpen,
  Radar,
  Settings,
  ShieldAlert,
  User,
  Video,
  X,
} from 'lucide-react';
import type { AlertItem, HealthStatus } from '../types';
import { AlertDrawer } from '../components/AlertDrawer';

interface AppLayoutProps {
  health: HealthStatus | null;
  alerts: AlertItem[];
  onAcknowledgeAlert: (alertId: number) => void;
}

const NAV_GROUPS = [
  {
    heading: 'Operations',
    items: [
      { to: '/', label: 'Overview', icon: Gauge, end: true },
      { to: '/live', label: 'Zone Board', icon: Radar },
      { to: '/videos', label: 'Video Analysis', icon: Video },
      { to: '/violations', label: 'Violations', icon: ShieldAlert },
    ],
  },
  {
    heading: 'Intelligence',
    items: [
      { to: '/risk-zones', label: 'Risk Zones', icon: Map },
      { to: '/analytics', label: 'Analytics', icon: BarChart3 },
      { to: '/reports', label: 'Reports', icon: FileText },
      { to: '/settings', label: 'Settings', icon: Settings },
    ],
  },
];

/** Institutional geospatial survey mark — crisp road-corridor crosshair. */
const BrandMark: React.FC = () => (
  <svg width="26" height="26" viewBox="0 0 26 26" fill="none" aria-hidden="true" className="shrink-0">
    <rect x="1" y="1" width="24" height="24" rx="2" fill="#315B48" stroke="#537765" strokeWidth="1" />
    <path d="M8 20L10.9 6M18 20L15.1 6" stroke="#F4F5F1" strokeWidth="1.5" strokeLinecap="square" />
    <path d="M13 8V10.5M13 13V15.5M13 18V20" stroke="#D69B42" strokeWidth="1.6" strokeLinecap="square" />
  </svg>
);

export const AppLayout: React.FC<AppLayoutProps> = ({ health, alerts, onAcknowledgeAlert }) => {
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [drawerOpen, setDrawerOpen] = useState(false);

  const openAlerts = alerts.filter((a) => !a.is_acknowledged).length;
  const backendOnline = health?.database_connected ?? false;
  const yoloReady = Boolean(health?.ai_model.ultralytics_installed && health?.ai_model.weights_present);
  const realVideos = health?.data_summary.real_videos_count ?? 0;

  const renderNav = (onItemClick?: () => void, isCollapsed = false) => (
    <nav className="flex-1 overflow-y-auto px-2 py-4 space-y-5" aria-label="Primary navigation">
      {NAV_GROUPS.map((group) => (
        <div key={group.heading}>
          {!isCollapsed && (
            <p className="px-2.5 mb-1.5 font-mono text-[9.5px] font-semibold uppercase tracking-[0.14em] text-rail-muted/65">
              {group.heading}
            </p>
          )}
          <div className="space-y-px">
            {group.items.map(({ to, label, icon: Icon, end }) => (
              <NavLink
                key={to}
                to={to}
                end={end}
                onClick={onItemClick}
                title={isCollapsed ? label : undefined}
                className={({ isActive }) =>
                  `relative flex items-center gap-2.5 rounded-sm px-2.5 py-2 text-[12.5px] font-medium transition-colors ${
                    isActive
                      ? 'bg-rail-active text-white'
                      : 'text-rail-muted hover:bg-rail-hover hover:text-rail-ink'
                  }`
                }
              >
                {({ isActive }) => (
                  <>
                    {isActive && (
                      <span
                        className="absolute left-0 top-0 bottom-0 w-[3px] bg-warn"
                        aria-hidden="true"
                      />
                    )}
                    <Icon className={`h-[15px] w-[15px] shrink-0 ${isActive ? 'text-warn' : 'text-rail-muted/75'}`} />
                    {!isCollapsed && <span className="truncate">{label}</span>}
                  </>
                )}
              </NavLink>
            ))}
          </div>
        </div>
      ))}
    </nav>
  );

  return (
    <div className="flex h-screen overflow-hidden bg-canvas text-ink">
      {/* Institutional Forest-Slate Sidebar */}
      <aside
        className={`no-print hidden lg:flex flex-col shrink-0 bg-rail border-r border-rail-border transition-[width] duration-150 ${
          collapsed ? 'w-[60px]' : 'w-[228px]'
        }`}
      >
        <div className="flex h-[52px] items-center justify-between border-b border-rail-border px-3.5">
          <div className="flex items-center gap-2.5 min-w-0 overflow-hidden">
            <BrandMark />
            {!collapsed && (
              <div className="min-w-0">
                <p className="truncate text-[13px] font-semibold tracking-tight text-white leading-tight">
                  RuralGuard AI
                </p>
                <p className="truncate font-mono text-[9.5px] uppercase tracking-wider text-rail-muted leading-tight">
                  Road Safety Ops
                </p>
              </div>
            )}
          </div>
          {!collapsed && (
            <button
              onClick={() => setCollapsed(true)}
              className="rounded-sm p-1 text-rail-muted hover:bg-rail-hover hover:text-white transition-colors"
              title="Collapse sidebar"
              aria-label="Collapse sidebar"
            >
              <PanelLeftClose className="h-3.5 w-3.5" />
            </button>
          )}
        </div>

        {renderNav(undefined, collapsed)}

        <div className="border-t border-rail-border px-3.5 py-2.5">
          {collapsed ? (
            <button
              onClick={() => setCollapsed(false)}
              className="flex w-full items-center justify-center rounded-sm p-1 text-rail-muted hover:bg-rail-hover hover:text-white transition-colors"
              title="Expand sidebar"
              aria-label="Expand sidebar"
            >
              <PanelLeftOpen className="h-3.5 w-3.5" />
            </button>
          ) : (
            <div className="space-y-0.5 font-mono text-[10px] text-rail-muted">
              <p className="text-rail-ink/85">Rural Road Division</p>
              <p>v{health?.version ?? '1.0.0'} · Prototype</p>
            </div>
          )}
        </div>
      </aside>

      {/* Mobile Navigation Drawer */}
      {mobileOpen && (
        <div className="no-print fixed inset-0 z-50 flex lg:hidden">
          <div className="absolute inset-0 bg-rail/60" onClick={() => setMobileOpen(false)} />
          <aside className="relative flex h-full w-64 max-w-[82vw] flex-col bg-rail border-r border-rail-border shadow-popover">
            <div className="flex h-[52px] items-center justify-between border-b border-rail-border px-4">
              <div className="flex items-center gap-2.5">
                <BrandMark />
                <span className="text-sm font-semibold text-white">RuralGuard AI</span>
              </div>
              <button
                onClick={() => setMobileOpen(false)}
                className="rounded-sm p-1 text-rail-muted hover:bg-rail-hover hover:text-white"
                aria-label="Close navigation menu"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            {renderNav(() => setMobileOpen(false), false)}
          </aside>
        </div>
      )}

      {/* Main Content Area */}
      <div className="flex flex-1 flex-col min-w-0 overflow-hidden">
        <header className="no-print flex h-[52px] shrink-0 items-center justify-between gap-3 border-b border-line bg-surface px-4 sm:px-6">
          <div className="flex items-center gap-3 min-w-0">
            <button
              onClick={() => setMobileOpen(true)}
              className="lg:hidden rounded-sm border border-line-strong bg-surface p-1.5 text-ink-secondary hover:bg-recessed"
              aria-label="Open navigation menu"
            >
              <Menu className="h-4 w-4" />
            </button>

            <div className="flex items-center gap-3 text-[11px] font-mono min-w-0">
              <span className="inline-flex items-center gap-1.5 text-ink whitespace-nowrap">
                <span className={`h-2 w-2 rounded-full ${backendOnline ? 'bg-safe' : 'bg-danger'}`} />
                <span>{backendOnline ? 'SYS ONLINE' : 'SYS OFFLINE'}</span>
              </span>
              <span className="hidden sm:inline-block h-3.5 w-px bg-line" aria-hidden="true" />
              <span className="hidden sm:inline-flex items-center gap-1.5 text-ink-secondary whitespace-nowrap">
                <span className={`h-1.5 w-1.5 rounded-full ${yoloReady ? 'bg-safe' : 'bg-warn'}`} />
                <span>{yoloReady ? `${health?.ai_model.model_name} READY` : 'MODEL PENDING'}</span>
              </span>
              <span className="hidden md:inline-block h-3.5 w-px bg-line" aria-hidden="true" />
              <span className="hidden md:inline-flex items-center rounded-sm border border-warn-border bg-warn-tint px-1.5 py-0.5 text-[10px] font-semibold text-warn-text whitespace-nowrap">
                {realVideos > 0 ? `LIVE (${realVideos}) + DEMO` : 'MODE: DEMO DATASET'}
              </span>
            </div>
          </div>

          <div className="flex items-center gap-2.5">
            <button
              onClick={() => setDrawerOpen(true)}
              className="inline-flex items-center gap-1.5 rounded-sm border border-line-strong bg-surface hover:bg-recessed px-2.5 py-1 text-xs font-medium text-ink transition-colors"
              aria-label={`${openAlerts} unacknowledged safety alerts`}
              title={`${openAlerts} unacknowledged notifications`}
            >
              <Bell className="h-3.5 w-3.5 text-ink-secondary" />
              <span className="hidden sm:inline">Alerts</span>
              {openAlerts > 0 && (
                <span className="rounded-sm bg-danger px-1.5 py-px font-mono text-[10px] font-semibold text-white tabular-nums">
                  {openAlerts > 99 ? '99+' : openAlerts}
                </span>
              )}
            </button>

            <span className="hidden md:inline-flex items-center gap-1.5 border-l border-line pl-3 text-[11px] font-mono text-ink-muted whitespace-nowrap">
              <User className="h-3.5 w-3.5 text-ink-faint" />
              <span>HWY-UNIT</span>
            </span>
          </div>
        </header>

        <main className="flex-1 overflow-y-auto bg-canvas">
          <div className="mx-auto max-w-[1440px] px-4 py-5 sm:px-6 sm:py-5 space-y-5">
            <Outlet />
          </div>
        </main>
      </div>

      <AlertDrawer
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
        alerts={alerts}
        onAcknowledge={onAcknowledgeAlert}
      />
    </div>
  );
};
