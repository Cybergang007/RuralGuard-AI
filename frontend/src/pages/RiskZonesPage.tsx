import React, { useEffect, useState } from 'react';
import { ChevronDown, ChevronRight, Edit2, Plus, Trash2, X } from 'lucide-react';
import { Bar, BarChart, CartesianGrid, Cell, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { NoticeLine, OriginTag, PrototypeBanner, RiskMeter, StatusIndicator } from '../components/Badges';
import { ConfirmDialog } from '../components/ConfirmDialog';
import { EmptyState, PageHeader, SectionHeader } from '../components/PageHeader';
import { createRiskZone, deleteRiskZone, listRiskZones, updateRiskZone } from '../services/api';
import type { MonitoringZone } from '../types';
import { formatApiError, riskBarHex, riskStripeClass } from '../utils/format';

interface FormState {
  name: string;
  description: string;
  road_category: string;
  speed_limit_kmh: number;
  status: 'active' | 'maintenance' | 'inactive';
  pedestrian_activity: 'low' | 'medium' | 'high' | 'very_high';
  historical_incidents: string;
}

const DEFAULT_FORM: FormState = {
  name: '',
  description: '',
  road_category: 'School Zone',
  speed_limit_kmh: 50,
  status: 'active',
  pedestrian_activity: 'medium',
  historical_incidents: '',
};

const TOOLTIP_STYLE = {
  backgroundColor: '#FFFFFF',
  border: '1px solid #C9CFC6',
  borderRadius: '3px',
  fontSize: '12px',
  color: '#252C28',
  boxShadow: '0 8px 20px -6px rgba(32,43,39,0.16)',
};

export const RiskZonesPage: React.FC = () => {
  const [zones, setZones] = useState<MonitoringZone[]>([]);
  const [expandedId, setExpandedId] = useState<number | null>(null);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingZone, setEditingZone] = useState<MonitoringZone | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<MonitoringZone | null>(null);
  const [form, setForm] = useState<FormState>(DEFAULT_FORM);
  const [error, setError] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  const loadZones = async () => {
    try {
      setZones(await listRiskZones());
    } catch (err) {
      setError(formatApiError(err));
    }
  };

  useEffect(() => {
    loadZones();
  }, []);

  useEffect(() => {
    if (!modalOpen) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setModalOpen(false);
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [modalOpen]);

  const openCreate = () => {
    setEditingZone(null);
    setForm(DEFAULT_FORM);
    setError(null);
    setModalOpen(true);
  };

  const openEdit = (zone: MonitoringZone) => {
    setEditingZone(zone);
    setForm({
      name: zone.name,
      description: zone.description,
      road_category: zone.road_category,
      speed_limit_kmh: zone.speed_limit_kmh,
      status: zone.status,
      pedestrian_activity: zone.pedestrian_activity,
      historical_incidents: zone.historical_incidents === null ? '' : String(zone.historical_incidents),
    });
    setError(null);
    setModalOpen(true);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    if (form.name.trim().length < 2) {
      setError('Zone name must be at least 2 characters.');
      return;
    }
    setSaving(true);
    try {
      const payload = {
        name: form.name.trim(),
        description: form.description.trim(),
        road_category: form.road_category,
        speed_limit_kmh: Number(form.speed_limit_kmh),
        status: form.status,
        pedestrian_activity: form.pedestrian_activity,
        historical_incidents: form.historical_incidents.trim() === '' ? null : Number(form.historical_incidents),
      };
      if (editingZone) {
        await updateRiskZone(editingZone.id, payload);
        setFeedback(`Updated monitoring zone "${payload.name}".`);
      } else {
        await createRiskZone(payload);
        setFeedback(`Registered monitoring zone "${payload.name}".`);
      }
      setModalOpen(false);
      await loadZones();
    } catch (err) {
      setError(formatApiError(err));
    } finally {
      setSaving(false);
    }
  };

  const confirmDelete = async () => {
    if (!deleteTarget) return;
    try {
      await deleteRiskZone(deleteTarget.id);
      setFeedback(`Removed "${deleteTarget.name}".`);
      setDeleteTarget(null);
      await loadZones();
    } catch (err) {
      setError(formatApiError(err));
    }
  };

  const allDemo = zones.length > 0 && zones.every((z) => z.is_demo);

  return (
    <div className="space-y-5">
      <PageHeader
        index="04 // CORRIDOR RISK REGISTRY"
        title="Risk Zones"
        description="Manage rural monitoring locations, speed limits, and transparent prototype risk scoring factors."
        badge={allDemo ? <OriginTag isDemo /> : undefined}
        actions={
          <button onClick={openCreate} className="rg-btn-primary">
            <Plus className="h-3.5 w-3.5" /> Register zone
          </button>
        }
      />

      {feedback && <NoticeLine tone="ok">{feedback}</NoticeLine>}
      {error && !modalOpen && <NoticeLine tone="error">{error}</NoticeLine>}

      <section className="rg-panel overflow-hidden">
        <SectionHeader
          index="01"
          title="Composite Risk Index Comparison"
          subtitle="0–100 prototype index"
          right={
            <div className="flex items-center gap-3 font-mono text-[10px] text-ink-muted">
              <span className="inline-flex items-center gap-1"><span className="h-2 w-2 bg-danger inline-block" /> Critical</span>
              <span className="inline-flex items-center gap-1"><span className="h-2 w-2 bg-[#C76D2E] inline-block" /> High</span>
              <span className="inline-flex items-center gap-1"><span className="h-2 w-2 bg-warn inline-block" /> Medium</span>
              <span className="inline-flex items-center gap-1"><span className="h-2 w-2 bg-safe inline-block" /> Low</span>
            </div>
          }
        />
        <div className="p-4 h-60">
          {zones.length > 0 ? (
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={zones} layout="vertical" margin={{ left: 0, right: 42, top: 6, bottom: 6 }}>
                <CartesianGrid strokeDasharray="2 3" stroke="#E6E9E3" horizontal={false} />
                <XAxis type="number" domain={[0, 100]} stroke="#737D76" fontSize={10.5} fontFamily="IBM Plex Mono" tickLine={false} />
                <YAxis
                  type="category"
                  dataKey="name"
                  width={185}
                  stroke="#252C28"
                  fontSize={11}
                  tickLine={false}
                  axisLine={{ stroke: '#C9CFC6' }}
                />
                <Tooltip contentStyle={TOOLTIP_STYLE} cursor={{ fill: 'rgba(49,91,72,0.04)' }} />
                <Bar dataKey="risk_score" radius={[0, 2, 2, 0]} maxBarSize={22} name="Risk score" isAnimationActive={false}>
                  {zones.map((z) => (
                    <Cell key={z.id} fill={riskBarHex(z.risk_level)} />
                  ))}
                  <LabelList
                    dataKey="risk_score"
                    position="right"
                    fontSize={11}
                    fill="#252C28"
                    fontFamily="IBM Plex Mono"
                    formatter={(val: number) => val.toFixed(1)}
                  />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <EmptyState title="No zones registered" />
          )}
        </div>
      </section>

      <section className="rg-panel overflow-hidden">
        <SectionHeader index="02" title="Monitoring Zones Ledger" subtitle="Select a row to inspect factor contribution" />
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead className="bg-recessed/70 border-b border-line">
              <tr>
                <th className="rg-th w-8" />
                <th className="rg-th">Zone</th>
                <th className="rg-th">Category</th>
                <th className="rg-th text-right">Limit</th>
                <th className="rg-th">Pedestrians</th>
                <th className="rg-th text-right">Veh.</th>
                <th className="rg-th text-right">Viol.</th>
                <th className="rg-th w-28">Meter</th>
                <th className="rg-th text-right">Score</th>
                <th className="rg-th text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-line">
              {zones.map((zone) => {
                const open = expandedId === zone.id;
                return (
                  <React.Fragment key={zone.id}>
                    <tr
                      onClick={() => setExpandedId(open ? null : zone.id)}
                      className={`border-l-[3px] cursor-pointer transition-colors ${riskStripeClass(zone.risk_level)} ${
                        open ? 'bg-brand-tint/45' : 'hover:bg-subtle'
                      }`}
                    >
                      <td className="pl-3 py-2.5 text-ink-muted">
                        {open ? <ChevronDown className="h-3.5 w-3.5" /> : <ChevronRight className="h-3.5 w-3.5" />}
                      </td>
                      <td className="rg-td">
                        <div className="flex items-center gap-2">
                          <span className="font-medium text-ink">{zone.name}</span>
                          {!allDemo && zone.is_demo && <OriginTag isDemo compact />}
                        </div>
                      </td>
                      <td className="rg-td text-ink-muted">{zone.road_category}</td>
                      <td className="rg-td text-right font-mono tabular-nums">{zone.speed_limit_kmh} km/h</td>
                      <td className="rg-td capitalize text-ink-secondary">{zone.pedestrian_activity.replace('_', ' ')}</td>
                      <td className="rg-td text-right font-mono tabular-nums text-ink">{zone.total_vehicles}</td>
                      <td className="rg-td text-right font-mono font-medium tabular-nums text-danger-text">
                        {zone.total_violations}
                      </td>
                      <td className="rg-td">
                        <RiskMeter score={zone.risk_score} level={zone.risk_level} />
                      </td>
                      <td className="rg-td text-right">
                        <div className="inline-flex items-center gap-2">
                          <span className="font-mono font-semibold tabular-nums text-ink">{zone.risk_score.toFixed(1)}</span>
                          <StatusIndicator label={zone.risk_level} />
                        </div>
                      </td>
                      <td className="rg-td text-right">
                        <div className="inline-flex items-center gap-1" onClick={(e) => e.stopPropagation()}>
                          <button
                            type="button"
                            onClick={() => openEdit(zone)}
                            className="rounded-sm p-1.5 text-ink-muted hover:bg-recessed hover:text-ink"
                            title="Edit zone"
                            aria-label={`Edit ${zone.name}`}
                          >
                            <Edit2 className="h-3.5 w-3.5" />
                          </button>
                          <button
                            type="button"
                            onClick={() => setDeleteTarget(zone)}
                            className="rounded-sm p-1.5 text-ink-muted hover:bg-danger-tint hover:text-danger-text"
                            title="Delete zone"
                            aria-label={`Delete ${zone.name}`}
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        </div>
                      </td>
                    </tr>
                    {open && (
                      <tr className="bg-canvas/70">
                        <td colSpan={10} className="px-6 py-4">
                          <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
                            <div className="lg:col-span-5 space-y-1.5 text-xs">
                              <p className="font-mono text-[10px] font-semibold uppercase tracking-wider text-ink-muted">Description</p>
                              <p className="text-ink-secondary leading-relaxed">
                                {zone.description || 'No location description provided.'}
                              </p>
                              <p className="pt-1 font-mono text-[11px] text-ink-muted">
                                Historical incidents:{' '}
                                {zone.historical_incidents === null
                                  ? 'Not supplied — excluded from score'
                                  : zone.historical_incidents}
                              </p>
                            </div>
                            {zone.risk_factors && (
                              <div className="lg:col-span-7">
                                <p className="font-mono text-[10px] font-semibold uppercase tracking-wider text-ink-muted mb-2">
                                  Factor Points & Weight Share
                                </p>
                                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs border-t border-line pt-2.5">
                                  {Object.entries(zone.risk_factors.components).map(([key, val]) => {
                                    const w = zone.risk_factors?.weights[key] ?? 0;
                                    return (
                                      <div key={key}>
                                        <p className="text-[11px] text-ink-muted capitalize">{key.replace('_', ' ')}</p>
                                        <p className="font-mono text-sm font-semibold text-ink tabular-nums mt-0.5">
                                          +{(val * w).toFixed(1)}
                                          <span className="ml-1 text-[10px] font-normal text-ink-muted">
                                            ({(w * 100).toFixed(0)}%)
                                          </span>
                                        </p>
                                      </div>
                                    );
                                  })}
                                </div>
                              </div>
                            )}
                          </div>
                        </td>
                      </tr>
                    )}
                  </React.Fragment>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>

      <PrototypeBanner message="Risk scores are transparent prototype estimates derived from monitoring indicators and optional operator-provided incident counts." />

      {modalOpen && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-rail/55 p-4"
          role="dialog"
          aria-modal="true"
          onClick={() => setModalOpen(false)}
        >
          <form
            onSubmit={handleSave}
            onClick={(e) => e.stopPropagation()}
            className="w-full max-w-lg rounded-md border border-line-strong bg-surface shadow-popover overflow-hidden"
          >
            <div className="flex items-center justify-between border-b border-line bg-subtle px-5 py-3">
              <h3 className="text-sm font-semibold text-ink">
                {editingZone ? 'Edit monitoring zone' : 'Register monitoring zone'}
              </h3>
              <button
                type="button"
                onClick={() => setModalOpen(false)}
                className="rounded p-1 text-ink-muted hover:bg-recessed hover:text-ink"
                aria-label="Close modal"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            <div className="p-5 space-y-3.5">
              {error && <NoticeLine tone="error">{error}</NoticeLine>}
              <div>
                <label className="rg-label" htmlFor="zone-name">Zone name *</label>
                <input
                  id="zone-name"
                  required
                  className="rg-input"
                  value={form.name}
                  onChange={(e) => setForm({ ...form, name: e.target.value })}
                  placeholder="e.g., SH-22 Village Hospital Crossing"
                />
              </div>
              <div>
                <label className="rg-label" htmlFor="zone-desc">Description</label>
                <textarea
                  id="zone-desc"
                  rows={2}
                  className="rg-input"
                  value={form.description}
                  onChange={(e) => setForm({ ...form, description: e.target.value })}
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="rg-label" htmlFor="zone-cat">Road category</label>
                  <select
                    id="zone-cat"
                    className="rg-input"
                    value={form.road_category}
                    onChange={(e) => setForm({ ...form, road_category: e.target.value })}
                  >
                    <option>School Zone</option>
                    <option>Village Intersection</option>
                    <option>Rural Highway</option>
                    <option>Pedestrian Crossing</option>
                    <option>Unlit Rural Bend</option>
                    <option>Bridge Approach</option>
                  </select>
                </div>
                <div>
                  <label className="rg-label" htmlFor="zone-limit">Speed limit (km/h)</label>
                  <input
                    id="zone-limit"
                    type="number"
                    min={10}
                    max={160}
                    required
                    className="rg-input font-mono tabular-nums"
                    value={form.speed_limit_kmh}
                    onChange={(e) => setForm({ ...form, speed_limit_kmh: Number(e.target.value) })}
                  />
                </div>
                <div>
                  <label className="rg-label" htmlFor="zone-ped">Pedestrian activity</label>
                  <select
                    id="zone-ped"
                    className="rg-input"
                    value={form.pedestrian_activity}
                    onChange={(e) =>
                      setForm({ ...form, pedestrian_activity: e.target.value as FormState['pedestrian_activity'] })
                    }
                  >
                    <option value="low">Low</option>
                    <option value="medium">Medium</option>
                    <option value="high">High</option>
                    <option value="very_high">Very High</option>
                  </select>
                </div>
                <div>
                  <label className="rg-label" htmlFor="zone-status">Status</label>
                  <select
                    id="zone-status"
                    className="rg-input"
                    value={form.status}
                    onChange={(e) => setForm({ ...form, status: e.target.value as FormState['status'] })}
                  >
                    <option value="active">Active</option>
                    <option value="maintenance">Maintenance</option>
                    <option value="inactive">Inactive</option>
                  </select>
                </div>
              </div>
              <div>
                <label className="rg-label" htmlFor="zone-inc">
                  Verified historical incidents (optional)
                </label>
                <input
                  id="zone-inc"
                  type="number"
                  min={0}
                  className="rg-input font-mono tabular-nums"
                  placeholder="Leave blank if unavailable"
                  value={form.historical_incidents}
                  onChange={(e) => setForm({ ...form, historical_incidents: e.target.value })}
                />
              </div>
            </div>
            <div className="flex justify-end gap-2 border-t border-line bg-subtle px-5 py-3">
              <button type="button" onClick={() => setModalOpen(false)} className="rg-btn-secondary">Cancel</button>
              <button type="submit" disabled={saving} className="rg-btn-primary">
                {saving ? 'Saving...' : editingZone ? 'Save changes' : 'Create zone'}
              </button>
            </div>
          </form>
        </div>
      )}

      <ConfirmDialog
        open={deleteTarget !== null}
        title="Delete monitoring zone"
        description={`Remove "${deleteTarget?.name ?? ''}"? Associated videos and violations will remain unassigned.`}
        confirmLabel="Delete zone"
        destructive
        onConfirm={confirmDelete}
        onCancel={() => setDeleteTarget(null)}
      />
    </div>
  );
};
