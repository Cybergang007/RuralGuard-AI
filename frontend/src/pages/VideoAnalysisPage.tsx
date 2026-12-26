import React, { useEffect, useRef, useState } from 'react';
import { Loader2, Play, Trash2, Upload } from 'lucide-react';
import { NoticeLine, OriginTag, PrototypeBanner, StatusIndicator } from '../components/Badges';
import { CalibrationEditor } from '../components/CalibrationEditor';
import { ConfirmDialog } from '../components/ConfirmDialog';
import { EmptyState, PageHeader, SectionHeader } from '../components/PageHeader';
import {
  deleteVideo,
  getHealth,
  getVideoDetail,
  getVideoStatus,
  listRiskZones,
  listVideos,
  resolveApiMediaUrl,
  startVideoProcessing,
  uploadVideo,
} from '../services/api';
import type { CalibrationConfig, HealthStatus, MonitoringZone, VideoDetail, VideoRecord } from '../types';
import { cleanFilename, formatApiError, formatBytes, formatTimestamp } from '../utils/format';

type InspectorTab = 'calibration' | 'playback' | 'tracks';

export const VideoAnalysisPage: React.FC = () => {
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [zones, setZones] = useState<MonitoringZone[]>([]);
  const [videos, setVideos] = useState<VideoRecord[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [detail, setDetail] = useState<VideoDetail | null>(null);
  const [tab, setTab] = useState<InspectorTab>('calibration');

  const [file, setFile] = useState<File | null>(null);
  const [zoneId, setZoneId] = useState<number | ''>('');
  const [speedLimit, setSpeedLimit] = useState<number>(50);
  const [confidence, setConfidence] = useState<number>(0.35);
  const [targetFps, setTargetFps] = useState<number>(15);
  const [calibration, setCalibration] = useState<CalibrationConfig>({
    method: 'linear_ppm',
    pixels_per_meter: 20,
    ref_distance_meters: 15,
  });

  const [uploading, setUploading] = useState(false);
  const [startingProcess, setStartingProcess] = useState(false);
  const [deleteTarget, setDeleteTarget] = useState<VideoRecord | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [feedback, setFeedback] = useState<{ tone: 'error' | 'ok'; text: string } | null>(null);

  const fileInputRef = useRef<HTMLInputElement>(null);

  const refreshLists = async (selectId?: number) => {
    try {
      const [h, z, vids] = await Promise.all([getHealth(), listRiskZones(), listVideos(true)]);
      setHealth(h);
      setZones(z);
      setVideos(vids);
      const nextId = selectId ?? selectedId ?? vids.find((v) => !v.is_demo)?.id ?? vids[0]?.id ?? null;
      if (nextId !== null) setSelectedId(nextId);
    } catch (err) {
      setFeedback({ tone: 'error', text: formatApiError(err) });
    }
  };

  useEffect(() => {
    refreshLists();
  }, []);

  useEffect(() => {
    if (!selectedId) {
      setDetail(null);
      return;
    }
    const fetchDetail = async () => {
      try {
        const d = await getVideoDetail(selectedId);
        setDetail(d);
        if (d.video.speed_limit_kmh) setSpeedLimit(d.video.speed_limit_kmh);
        if (d.video.calibration) setCalibration(d.video.calibration);
        setTab(d.video.processed_video_url ? 'playback' : d.video.is_demo ? 'tracks' : 'calibration');
      } catch (err) {
        setFeedback({ tone: 'error', text: formatApiError(err) });
      }
    };
    fetchDetail();
  }, [selectedId]);

  useEffect(() => {
    if (!detail || !['queued', 'processing'].includes(detail.video.status)) return;
    const interval = window.setInterval(async () => {
      try {
        const st = await getVideoStatus(detail.video.id);
        setDetail((prev) => (prev ? { ...prev, video: { ...prev.video, ...st } } : null));
        if (st.status === 'completed' || st.status === 'failed') {
          window.clearInterval(interval);
          const refreshed = await getVideoDetail(detail.video.id);
          setDetail(refreshed);
          if (st.status === 'completed') setTab('playback');
          refreshLists(detail.video.id);
        }
      } catch {
        window.clearInterval(interval);
      }
    }, 1500);
    return () => window.clearInterval(interval);
  }, [detail?.video.id, detail?.video.status]);

  const handleUpload = async () => {
    if (!file) {
      setFeedback({ tone: 'error', text: 'Select an MP4, AVI, or MOV video file before uploading.' });
      return;
    }
    setUploading(true);
    setFeedback(null);
    try {
      const formData = new FormData();
      formData.append('file', file);
      if (zoneId !== '') formData.append('zone_id', String(zoneId));
      formData.append('speed_limit_kmh', String(speedLimit));
      formData.append('confidence_threshold', String(confidence));
      formData.append('calibration_json', JSON.stringify(calibration));

      const uploaded = await uploadVideo(formData);
      setFile(null);
      if (fileInputRef.current) fileInputRef.current.value = '';
      setFeedback({
        tone: 'ok',
        text: `Uploaded "${uploaded.original_filename}". Configure calibration markers and run detection.`,
      });
      await refreshLists(uploaded.id);
    } catch (err) {
      setFeedback({ tone: 'error', text: formatApiError(err) });
    } finally {
      setUploading(false);
    }
  };

  const handleProcess = async () => {
    if (!detail || detail.video.is_demo) return;
    if (speedLimit < 5 || speedLimit > 200) {
      setFeedback({ tone: 'error', text: 'Speed limit must be between 5 and 200 km/h.' });
      return;
    }
    setStartingProcess(true);
    setFeedback(null);
    try {
      await startVideoProcessing(detail.video.id, {
        zone_id: zoneId !== '' ? Number(zoneId) : detail.video.zone_id,
        speed_limit_kmh: speedLimit,
        confidence_threshold: confidence,
        target_fps: targetFps,
        calibration,
      });
      const updated = await getVideoDetail(detail.video.id);
      setDetail(updated);
      setFeedback({ tone: 'ok', text: 'YOLOv8 + ByteTrack processing queued in background.' });
    } catch (err) {
      setFeedback({ tone: 'error', text: formatApiError(err) });
    } finally {
      setStartingProcess(false);
    }
  };

  const confirmDelete = async () => {
    if (!deleteTarget) return;
    setDeleting(true);
    try {
      await deleteVideo(deleteTarget.id);
      const removedId = deleteTarget.id;
      setDeleteTarget(null);
      if (selectedId === removedId) {
        setSelectedId(null);
        setDetail(null);
      }
      setFeedback({ tone: 'ok', text: `Deleted "${cleanFilename(deleteTarget.original_filename)}".` });
      await refreshLists();
    } catch (err) {
      setFeedback({ tone: 'error', text: formatApiError(err) });
    } finally {
      setDeleting(false);
    }
  };

  const selectedVideo = detail?.video ?? null;
  const previewFrameUrl =
    selectedVideo && !selectedVideo.is_demo
      ? resolveApiMediaUrl(`/api/videos/${selectedVideo.id}/frame-preview`)
      : null;

  return (
    <div className="space-y-5">
      <PageHeader
        index="02 // COMPUTER VISION WORKBENCH"
        title="Video Analysis"
        description="Upload roadside video clips to run YOLOv8 vehicle detection, ByteTrack persistent tracking, and calibrated speed estimation."
        actions={
          health && (
            <span
              className={`inline-flex items-center gap-1.5 rounded-sm border px-2.5 py-1 font-mono text-[10.5px] font-semibold ${
                health.ai_model.ultralytics_installed && health.ai_model.weights_present
                  ? 'border-safe-border bg-safe-tint text-safe-text'
                  : 'border-warn-border bg-warn-tint text-warn-text'
              }`}
            >
              <span
                className={`h-1.5 w-1.5 rounded-full ${
                  health.ai_model.ultralytics_installed && health.ai_model.weights_present ? 'bg-safe' : 'bg-warn'
                }`}
              />
              {health.ai_model.model_name} · {health.ai_model.device.toUpperCase()}
            </span>
          )
        }
      />

      {health && !health.ai_model.available && (
        <NoticeLine tone="error">
          <strong>YOLO model unavailable:</strong> {health.ai_model.message} RuralGuard AI does not silently substitute
          mock detections for model inference.
        </NoticeLine>
      )}

      {feedback && <NoticeLine tone={feedback.tone}>{feedback.text}</NoticeLine>}

      {/* Upload Station */}
      <section className="rg-panel overflow-hidden">
        <SectionHeader index="01" title="Ingest Footage" subtitle="MP4, AVI, MOV · max 200 MB" />
        <div className="p-4 grid grid-cols-1 gap-3.5 lg:grid-cols-12 items-end">
          <div className="lg:col-span-4">
            <label className="rg-label">Video file</label>
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              className="flex w-full items-center justify-between gap-2 rounded-sm border border-dashed border-line-focus bg-subtle px-3 py-2 text-left text-xs hover:border-brand hover:bg-brand-tint/40 transition-colors"
            >
              <span className="flex items-center gap-2 truncate text-ink">
                <Upload className="h-3.5 w-3.5 text-brand shrink-0" />
                <span className="truncate font-medium">{file ? file.name : 'Choose road video clip...'}</span>
              </span>
              {file && <span className="font-mono text-[10px] text-ink-muted shrink-0">{formatBytes(file.size)}</span>}
            </button>
            <input
              ref={fileInputRef}
              type="file"
              accept=".mp4,.avi,.mov"
              className="hidden"
              onChange={(e) => setFile(e.target.files?.[0] ?? null)}
            />
          </div>

          <div className="lg:col-span-3">
            <label className="rg-label">Monitoring zone</label>
            <select
              className="rg-input text-xs py-2"
              value={zoneId}
              onChange={(e) => {
                const val = e.target.value ? Number(e.target.value) : '';
                setZoneId(val);
                if (val !== '') {
                  const z = zones.find((item) => item.id === val);
                  if (z) {
                    setSpeedLimit(z.speed_limit_kmh);
                    if (z.calibration) setCalibration(z.calibration);
                  }
                }
              }}
            >
              <option value="">General Rural Road</option>
              {zones.map((z) => (
                <option key={z.id} value={z.id}>
                  {z.name} ({z.speed_limit_kmh} km/h)
                </option>
              ))}
            </select>
          </div>

          <div className="grid grid-cols-3 gap-2 lg:col-span-3">
            <div>
              <label className="rg-label">Limit</label>
              <input
                type="number"
                min={5}
                max={200}
                className="rg-input font-mono text-xs py-2 tabular-nums"
                value={speedLimit}
                onChange={(e) => setSpeedLimit(Number(e.target.value))}
              />
            </div>
            <div>
              <label className="rg-label">Conf.</label>
              <input
                type="number"
                min={0.1}
                max={0.95}
                step={0.05}
                className="rg-input font-mono text-xs py-2 tabular-nums"
                value={confidence}
                onChange={(e) => setConfidence(Number(e.target.value))}
              />
            </div>
            <div>
              <label className="rg-label">FPS</label>
              <input
                type="number"
                min={1}
                max={60}
                className="rg-input font-mono text-xs py-2 tabular-nums"
                value={targetFps}
                onChange={(e) => setTargetFps(Number(e.target.value))}
              />
            </div>
          </div>

          <div className="lg:col-span-2">
            <button onClick={handleUpload} disabled={uploading || !file} className="rg-btn-primary w-full py-2">
              {uploading ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Upload className="h-3.5 w-3.5" />}
              {uploading ? 'Uploading' : 'Upload clip'}
            </button>
          </div>
        </div>
      </section>

      {/* Main Split Workbench */}
      <div className="grid grid-cols-1 gap-5 xl:grid-cols-12 items-start">
        <aside className="rg-panel xl:col-span-4 xl:sticky xl:top-5 flex flex-col max-h-[680px] overflow-hidden">
          <SectionHeader
            index="02"
            title="Processing Queue"
            right={<span className="font-mono text-[10px] text-ink-muted tabular-nums">{videos.length} items</span>}
          />
          <div className="divide-y divide-line overflow-y-auto flex-1">
            {videos.map((v) => {
              const active = selectedId === v.id;
              return (
                <button
                  key={v.id}
                  type="button"
                  onClick={() => setSelectedId(v.id)}
                  className={`relative w-full text-left px-4 py-3 transition-colors ${
                    active ? 'bg-brand-tint/70' : 'hover:bg-subtle'
                  }`}
                >
                  {active && <span className="absolute left-0 top-0 bottom-0 w-[3px] bg-brand" />}
                  <div className="flex items-start justify-between gap-2">
                    <p className="text-[12.5px] font-medium text-ink truncate">
                      {cleanFilename(v.original_filename)}
                    </p>
                    <OriginTag isDemo={v.is_demo} compact />
                  </div>
                  <div className="mt-1.5 flex items-center justify-between text-[11px]">
                    <span className="text-ink-muted font-mono">
                      {v.is_demo ? 'SEEDED SAMPLE' : v.status.replace('_', ' ').toUpperCase()}
                    </span>
                    <span className="font-mono text-ink-secondary tabular-nums">
                      {v.vehicles_count} veh · <span className="text-danger-text">{v.violations_count} vio</span>
                    </span>
                  </div>
                  <p className="mt-1 font-mono text-[10px] text-ink-muted truncate">
                    {formatTimestamp(v.created_at)}
                  </p>
                </button>
              );
            })}
          </div>
        </aside>

        <section className="rg-panel xl:col-span-8 flex flex-col overflow-hidden">
          {selectedVideo ? (
            <>
              <div className="flex flex-col gap-3 border-b border-line bg-subtle px-5 py-3.5 sm:flex-row sm:items-start sm:justify-between">
                <div className="min-w-0">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="rg-section-index">03</span>
                    <h2 className="text-[14.5px] font-semibold text-ink truncate">
                      {cleanFilename(selectedVideo.original_filename)}
                    </h2>
                    <OriginTag isDemo={selectedVideo.is_demo} />
                  </div>
                  <p className="mt-1 font-mono text-[11px] text-ink-muted tabular-nums">
                    {selectedVideo.width ?? '?'}×{selectedVideo.height ?? '?'} · {selectedVideo.fps ?? '?'} fps ·{' '}
                    {selectedVideo.duration_seconds ?? '?'}s · Limit {selectedVideo.speed_limit_kmh} km/h
                  </p>
                </div>

                <div className="flex items-center gap-2 shrink-0">
                  {!selectedVideo.is_demo && (
                    <button
                      onClick={handleProcess}
                      disabled={startingProcess || ['queued', 'processing'].includes(selectedVideo.status)}
                      className="rg-btn-primary"
                    >
                      {['queued', 'processing'].includes(selectedVideo.status) ? (
                        <Loader2 className="h-3.5 w-3.5 animate-spin" />
                      ) : (
                        <Play className="h-3.5 w-3.5" />
                      )}
                      {selectedVideo.status === 'completed' ? 'Re-run AI' : 'Run detection'}
                    </button>
                  )}
                  <button
                    onClick={() => setDeleteTarget(selectedVideo)}
                    className="rg-btn-danger px-2.5"
                    title="Delete video"
                    aria-label="Delete video"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 divide-x divide-y sm:divide-y-0 divide-line border-b border-line bg-canvas/50">
                <SmallMetric label="Unique Vehicles" value={selectedVideo.vehicles_count} />
                <SmallMetric label="Violations" value={selectedVideo.violations_count} tone="danger" />
                <SmallMetric
                  label="Avg Est. Speed"
                  value={selectedVideo.avg_speed_kmh ? `${selectedVideo.avg_speed_kmh.toFixed(1)} km/h` : '—'}
                />
                <SmallMetric
                  label="Pipeline"
                  value={selectedVideo.is_demo ? 'Sample data' : selectedVideo.status.replace('_', ' ')}
                />
              </div>

              {['queued', 'processing'].includes(selectedVideo.status) && (
                <div className="border-b border-line bg-brand-tint/60 px-5 py-3 space-y-1.5">
                  <div className="flex items-center justify-between font-mono text-xs text-brand font-medium">
                    <span className="inline-flex items-center gap-2">
                      <Loader2 className="h-3.5 w-3.5 animate-spin" />
                      RUNNING {selectedVideo.model_name ?? 'YOLOv8'} + BYTETRACK...
                    </span>
                    <span className="tabular-nums">{selectedVideo.progress_pct.toFixed(0)}%</span>
                  </div>
                  <div className="h-1.5 overflow-hidden bg-brand-border">
                    <div
                      className="h-full bg-brand transition-all duration-300"
                      style={{ width: `${selectedVideo.progress_pct}%` }}
                    />
                  </div>
                </div>
              )}

              {selectedVideo.error_message && (
                <div className="px-5 pt-4">
                  <NoticeLine tone="error">
                    <strong>Processing failed ({selectedVideo.detection_mode}):</strong> {selectedVideo.error_message}
                  </NoticeLine>
                </div>
              )}

              {!selectedVideo.is_demo && (
                <div className="flex border-b border-line px-5 gap-6 text-xs" role="tablist">
                  <TabButton active={tab === 'calibration'} onClick={() => setTab('calibration')}>
                    Calibration
                  </TabButton>
                  <TabButton active={tab === 'playback'} onClick={() => setTab('playback')}>
                    Video Playback
                  </TabButton>
                  <TabButton active={tab === 'tracks'} onClick={() => setTab('tracks')}>
                    Tracked Vehicles ({detail?.measurements.length ?? 0})
                  </TabButton>
                </div>
              )}

              <div className="p-5 flex-1">
                {tab === 'calibration' && !selectedVideo.is_demo && (
                  <div className="space-y-3">
                    <CalibrationEditor
                      previewUrl={previewFrameUrl}
                      videoWidth={selectedVideo.width ?? 1280}
                      videoHeight={selectedVideo.height ?? 720}
                      value={calibration}
                      onChange={setCalibration}
                    />
                    <p className="text-[11px] text-ink-muted">
                      Camera angle, lens distortion, and mounting shake directly affect speed estimates. Verify markers
                      against known lane widths before deployment.
                    </p>
                  </div>
                )}

                {tab === 'playback' && !selectedVideo.is_demo && (
                  <div className="rounded-sm border border-rail-border bg-stage p-4">
                    <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                      <div>
                        <p className="font-mono text-[10.5px] uppercase tracking-wider text-rail-muted mb-2">
                          Source footage
                        </p>
                        <video
                          key={`raw-${selectedVideo.id}`}
                          src={resolveApiMediaUrl(selectedVideo.raw_video_url) ?? undefined}
                          controls
                          className="w-full rounded-[2px] border border-rail-border bg-black"
                        />
                      </div>
                      <div>
                        <p className="font-mono text-[10.5px] uppercase tracking-wider text-rail-muted mb-2">
                          Annotated AI output {selectedVideo.processed_video_url ? '' : '(pending)'}
                        </p>
                        {selectedVideo.processed_video_url ? (
                          <video
                            key={`proc-${selectedVideo.id}-${selectedVideo.completed_at}`}
                            src={resolveApiMediaUrl(selectedVideo.processed_video_url) ?? undefined}
                            controls
                            className="w-full rounded-[2px] border border-rail-border bg-black"
                          />
                        ) : (
                          <div className="flex h-48 items-center justify-center rounded-[2px] border border-dashed border-rail-border bg-rail/60 px-4 text-center text-xs text-rail-muted">
                            Click &ldquo;Run detection&rdquo; to generate annotated video with boxes, track IDs, and
                            estimated speeds.
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                )}

                {(tab === 'tracks' || selectedVideo.is_demo) && (
                  <div className="space-y-3">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <h3 className="font-mono text-[10.5px] font-semibold uppercase tracking-wider text-ink-muted">
                        Tracked Vehicles ({detail?.measurements.length ?? 0})
                      </h3>
                      {detail && detail.class_breakdown.length > 0 && (
                        <div className="flex flex-wrap gap-1.5">
                          {detail.class_breakdown.map((c) => (
                            <span
                              key={c.vehicle_class}
                              className="rounded-sm border border-line bg-subtle px-2 py-0.5 text-[11px] capitalize text-ink-secondary"
                            >
                              {c.vehicle_class}: <strong className="font-mono text-ink">{c.count}</strong>
                            </span>
                          ))}
                        </div>
                      )}
                    </div>

                    <div className="overflow-x-auto border border-line rounded-sm">
                      <table className="w-full text-left border-collapse">
                        <thead className="bg-recessed/70 border-b border-line">
                          <tr>
                            <th className="rg-th">Track</th>
                            <th className="rg-th">Class</th>
                            <th className="rg-th text-right">Speed (km/h)</th>
                            <th className="rg-th text-right">Excess</th>
                            <th className="rg-th text-right">Distance</th>
                            <th className="rg-th text-right">Duration</th>
                            <th className="rg-th">Status</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-line">
                          {detail && detail.measurements.length > 0 ? (
                            detail.measurements.map((m) => {
                              const excess = m.estimated_speed_kmh - selectedVideo.speed_limit_kmh;
                              const speeding = excess > 0;
                              return (
                                <tr
                                  key={m.id}
                                  className={speeding ? 'bg-danger-tint/40 hover:bg-danger-tint/65' : 'hover:bg-subtle'}
                                >
                                  <td className="rg-td font-mono font-medium text-ink tabular-nums">TRK-{m.tracking_id}</td>
                                  <td className="rg-td capitalize text-ink">{m.vehicle_class}</td>
                                  <td
                                    className={`rg-td text-right font-mono font-semibold tabular-nums ${
                                      speeding ? 'text-danger-text' : 'text-ink'
                                    }`}
                                  >
                                    {m.estimated_speed_kmh.toFixed(1)}
                                  </td>
                                  <td className="rg-td text-right font-mono tabular-nums text-xs">
                                    {speeding ? (
                                      <span className="text-danger-text font-semibold">+{excess.toFixed(1)}</span>
                                    ) : (
                                      <span className="text-ink-muted">—</span>
                                    )}
                                  </td>
                                  <td className="rg-td text-right font-mono text-ink-muted tabular-nums">
                                    {m.distance_meters.toFixed(1)} m
                                  </td>
                                  <td className="rg-td text-right font-mono text-ink-muted tabular-nums">
                                    {m.duration_seconds.toFixed(2)} s
                                  </td>
                                  <td className="rg-td" title={m.reliability_note}>
                                    <StatusIndicator
                                      label={!m.is_reliable ? 'Flagged' : speeding ? 'Violation' : 'Normal'}
                                      variant={!m.is_reliable ? 'warning' : speeding ? 'critical' : 'normal'}
                                    />
                                  </td>
                                </tr>
                              );
                            })
                          ) : (
                            <tr>
                              <td colSpan={7}><EmptyState title="No vehicle tracks recorded yet" /></td>
                            </tr>
                          )}
                        </tbody>
                      </table>
                    </div>
                  </div>
                )}
              </div>
            </>
          ) : (
            <EmptyState
              title="No video selected"
              description="Upload an MP4, AVI, or MOV road clip above, or pick an entry from the queue."
            />
          )}
        </section>
      </div>

      <PrototypeBanner />

      <ConfirmDialog
        open={deleteTarget !== null}
        title="Delete video record"
        description={`Remove "${cleanFilename(deleteTarget?.original_filename ?? '')}" along with its detections, speed measurements, and violations? This cannot be undone.`}
        confirmLabel="Delete video"
        destructive
        busy={deleting}
        onConfirm={confirmDelete}
        onCancel={() => setDeleteTarget(null)}
      />
    </div>
  );
};

const SmallMetric: React.FC<{ label: string; value: string | number; tone?: 'default' | 'danger' }> = ({
  label,
  value,
  tone = 'default',
}) => (
  <div className="px-4 py-2.5">
    <p className="font-mono text-[9.5px] font-semibold uppercase tracking-wider text-ink-muted">{label}</p>
    <p className={`mt-0.5 font-mono text-sm font-semibold tabular-nums truncate ${tone === 'danger' ? 'text-danger-text' : 'text-ink'}`}>
      {value}
    </p>
  </div>
);

const TabButton: React.FC<{ active: boolean; onClick: () => void; children: React.ReactNode }> = ({
  active,
  onClick,
  children,
}) => (
  <button
    type="button"
    role="tab"
    aria-selected={active}
    onClick={onClick}
    className={`relative py-2.5 font-medium transition-colors whitespace-nowrap ${
      active ? 'text-brand' : 'text-ink-muted hover:text-ink'
    }`}
  >
    {children}
    {active && <span className="absolute left-0 right-0 bottom-0 h-[2px] bg-brand" />}
  </button>
);
