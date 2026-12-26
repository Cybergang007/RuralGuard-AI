import React, { useEffect, useMemo, useState } from 'react';
import { RefreshCw, Save, Trash2 } from 'lucide-react';
import { NoticeLine, PrototypeBanner } from '../components/Badges';
import { ConfirmDialog } from '../components/ConfirmDialog';
import { PageHeader, SectionHeader } from '../components/PageHeader';
import { clearDemoData, getHealth, getSettings, reseedDemoData, updateSettings } from '../services/api';
import type { HealthStatus, SettingItem } from '../types';
import { formatApiError } from '../utils/format';

interface SettingMeta {
  label: string;
  description: string;
  unit?: string;
}

const SETTING_GROUPS: Array<{ index: string; title: string; keys: string[] }> = [
  {
    index: '01',
    title: 'Speed Limits & Severity Thresholds',
    keys: ['default_speed_limit_kmh', 'warning_excess_kmh', 'critical_excess_kmh'],
  },
  {
    index: '02',
    title: 'AI Detection & Calibration',
    keys: ['yolo_model_name', 'detection_confidence', 'processing_fps', 'default_pixels_per_meter'],
  },
  {
    index: '03',
    title: 'Workspace Display',
    keys: ['demo_mode_enabled'],
  },
];

const SETTING_META: Record<string, SettingMeta> = {
  default_speed_limit_kmh: {
    label: 'Default speed limit',
    description: 'Applied to newly uploaded videos without a zone-specific speed limit.',
    unit: 'km/h',
  },
  warning_excess_kmh: {
    label: 'Warning excess threshold',
    description: 'Speed above the configured limit classified as warning severity.',
    unit: 'km/h',
  },
  critical_excess_kmh: {
    label: 'Critical excess threshold',
    description: 'Speed above the configured limit classified as critical severity.',
    unit: 'km/h',
  },
  yolo_model_name: {
    label: 'YOLO model weights',
    description: 'Ultralytics model filename stored locally or auto-downloaded on first run.',
  },
  detection_confidence: {
    label: 'Detection confidence',
    description: 'Minimum model confidence required to keep a vehicle detection (0.10–0.95).',
    unit: 'score',
  },
  processing_fps: {
    label: 'Processing sample rate',
    description: 'Target frames per second analyzed when running video detection jobs.',
    unit: 'FPS',
  },
  default_pixels_per_meter: {
    label: 'Default linear scale',
    description: 'Fallback pixels-per-meter ratio when a zone lacks custom calibration.',
    unit: 'px/m',
  },
  demo_mode_enabled: {
    label: 'Show demonstration data',
    description: 'Include clearly labeled seeded records alongside real video-processing results.',
  },
};

export const SettingsPage: React.FC = () => {
  const [items, setItems] = useState<SettingItem[]>([]);
  const [initial, setInitial] = useState<Record<string, string | number | boolean>>({});
  const [draft, setDraft] = useState<Record<string, string | number | boolean>>({});
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [saving, setSaving] = useState(false);
  const [confirmClearOpen, setConfirmClearOpen] = useState(false);
  const [notice, setNotice] = useState<{ tone: 'ok' | 'error'; text: string } | null>(null);

  const load = async () => {
    const [s, h] = await Promise.all([getSettings(), getHealth()]);
    setItems(s);
    setHealth(h);
    const map: Record<string, string | number | boolean> = {};
    s.forEach((item) => {
      map[item.key] = item.value;
    });
    setInitial(map);
    setDraft(map);
  };

  useEffect(() => {
    load().catch((err) => setNotice({ tone: 'error', text: formatApiError(err) }));
  }, []);

  const itemMap = useMemo(() => {
    const rec: Record<string, SettingItem> = {};
    items.forEach((it) => {
      rec[it.key] = it;
    });
    return rec;
  }, [items]);

  const isDirty = useMemo(
    () => items.some((it) => String(draft[it.key]) !== String(initial[it.key])),
    [items, draft, initial],
  );

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setNotice(null);
    try {
      const updated = await updateSettings(draft);
      setItems(updated);
      const next: Record<string, string | number | boolean> = {};
      updated.forEach((it) => {
        next[it.key] = it.value;
      });
      setInitial(next);
      setDraft(next);
      setNotice({
        tone: 'ok',
        text: 'Settings saved. New speed limits and thresholds apply to subsequent video analyses.',
      });
    } catch (err) {
      setNotice({ tone: 'error', text: formatApiError(err) });
    } finally {
      setSaving(false);
    }
  };

  const handleReseed = async () => {
    try {
      const res = await reseedDemoData();
      setNotice({ tone: 'ok', text: res.message });
      await load();
    } catch (err) {
      setNotice({ tone: 'error', text: formatApiError(err) });
    }
  };

  const handleClearDemo = async () => {
    try {
      const res = await clearDemoData();
      setConfirmClearOpen(false);
      setNotice({ tone: 'ok', text: res.message });
      await load();
    } catch (err) {
      setNotice({ tone: 'error', text: formatApiError(err) });
    }
  };

  return (
    <div className="space-y-5">
      <PageHeader
        index="07 // SYSTEM CONFIGURATION"
        title="Settings"
        description="Configure speed thresholds, detector sensitivity, frame sampling, and demonstration records."
        actions={
          isDirty ? (
            <span className="rounded-sm border border-warn-border bg-warn-tint px-2 py-1 font-mono text-[10.5px] font-semibold text-warn-text">
              UNSAVED CHANGES
            </span>
          ) : undefined
        }
      />

      {notice && <NoticeLine tone={notice.tone}>{notice.text}</NoticeLine>}

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-12 items-start">
        <form onSubmit={handleSave} className="xl:col-span-8 space-y-5">
          {SETTING_GROUPS.map((group) => (
            <section key={group.title} className="rg-panel overflow-hidden">
              <SectionHeader index={group.index} title={group.title} />
              <div className="divide-y divide-line">
                {group.keys.map((key) => {
                  const item = itemMap[key];
                  if (!item) return null;
                  const meta = SETTING_META[key] ?? { label: key.replace(/_/g, ' '), description: item.description };
                  return (
                    <div
                      key={key}
                      className="flex flex-col gap-2 px-5 py-3.5 sm:flex-row sm:items-center sm:justify-between sm:gap-6"
                    >
                      <div className="min-w-0">
                        <label htmlFor={`set-${key}`} className="block text-[13px] font-medium text-ink">
                          {meta.label}
                        </label>
                        <p className="mt-0.5 text-xs text-ink-muted">{meta.description}</p>
                      </div>

                      <div className="shrink-0 sm:w-44">
                        {item.value_type === 'bool' ? (
                          <label className="flex items-center sm:justify-end gap-2 text-xs font-medium text-ink-secondary cursor-pointer h-8">
                            <input
                              id={`set-${key}`}
                              type="checkbox"
                              checked={Boolean(draft[key])}
                              onChange={(e) => setDraft({ ...draft, [key]: e.target.checked })}
                              className="h-4 w-4 rounded-sm border-line-strong accent-brand"
                            />
                            <span>{draft[key] ? 'Enabled' : 'Disabled'}</span>
                          </label>
                        ) : (
                          <div className="relative flex items-center">
                            <input
                              id={`set-${key}`}
                              type={item.value_type === 'string' ? 'text' : 'number'}
                              step={item.value_type === 'float' ? 'any' : '1'}
                              className={`rg-input font-mono text-xs tabular-nums ${meta.unit ? 'pr-12' : ''}`}
                              value={String(draft[key] ?? '')}
                              onChange={(e) => setDraft({ ...draft, [key]: e.target.value })}
                            />
                            {meta.unit && (
                              <span className="pointer-events-none absolute right-2.5 font-mono text-[10px] text-ink-muted">
                                {meta.unit}
                              </span>
                            )}
                          </div>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            </section>
          ))}

          <div className="flex items-center justify-end gap-2.5 pt-1">
            {isDirty && (
              <button type="button" onClick={() => setDraft(initial)} className="rg-btn-secondary">
                Discard changes
              </button>
            )}
            <button type="submit" disabled={saving || !isDirty} className="rg-btn-primary">
              <Save className="h-3.5 w-3.5" /> {saving ? 'Saving...' : 'Save changes'}
            </button>
          </div>
        </form>

        <div className="space-y-5 xl:col-span-4">
          <section className="rg-panel overflow-hidden">
            <SectionHeader index="D-1" title="AI Model Diagnostics" />
            <dl className="divide-y divide-line px-5 text-xs">
              <DiagRow label="Ultralytics installed" value={health?.ai_model.ultralytics_installed ? 'Yes' : 'No'} />
              <DiagRow label="Model filename" value={health?.ai_model.model_name ?? '—'} />
              <DiagRow label="Weights cached" value={health?.ai_model.weights_present ? 'Yes' : 'Pending'} />
              <DiagRow label="Compute device" value={health?.ai_model.device.toUpperCase() ?? 'CPU'} />
              <DiagRow label="Tracker config" value={health?.ai_model.tracker ?? 'bytetrack.yaml'} />
            </dl>
            <div className="border-t border-line bg-subtle px-5 py-3 text-[11px] text-ink-muted leading-relaxed">
              {health?.ai_model.message}
            </div>
          </section>

          <section className="rg-panel overflow-hidden">
            <SectionHeader index="D-2" title="Demonstration Dataset" />
            <div className="p-5 space-y-3">
              <p className="text-xs text-ink-secondary leading-relaxed">
                Regenerate or clear seeded demonstration records. Uploaded road videos and real YOLOv8 results are
                never deleted by these actions.
              </p>
              <div className="flex flex-col gap-2">
                <button onClick={handleReseed} className="rg-btn-secondary w-full justify-center">
                  <RefreshCw className="h-3.5 w-3.5" /> Regenerate demo data
                </button>
                <button onClick={() => setConfirmClearOpen(true)} className="rg-btn-danger w-full justify-center">
                  <Trash2 className="h-3.5 w-3.5" /> Clear demo data
                </button>
              </div>
            </div>
          </section>
        </div>
      </div>

      <PrototypeBanner />

      <ConfirmDialog
        open={confirmClearOpen}
        title="Clear demonstration dataset"
        description="This deletes all seeded DEMO DATA zones, measurements, violations, and alerts. Real uploaded videos and YOLO results will be preserved."
        confirmLabel="Clear demo data"
        destructive
        onConfirm={handleClearDemo}
        onCancel={() => setConfirmClearOpen(false)}
      />
    </div>
  );
};

const DiagRow: React.FC<{ label: string; value: string }> = ({ label, value }) => (
  <div className="flex items-center justify-between py-2.5">
    <dt className="text-ink-muted">{label}</dt>
    <dd className="font-mono font-medium text-ink">{value}</dd>
  </div>
);
