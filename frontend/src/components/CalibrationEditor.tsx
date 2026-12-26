import React, { useState } from 'react';
import { Crosshair, RotateCcw } from 'lucide-react';
import type { CalibrationConfig, Point2D } from '../types';

interface CalibrationEditorProps {
  previewUrl: string | null;
  videoWidth: number;
  videoHeight: number;
  value: CalibrationConfig;
  onChange: (next: CalibrationConfig) => void;
}

export const CalibrationEditor: React.FC<CalibrationEditorProps> = ({
  previewUrl,
  videoWidth,
  videoHeight,
  value,
  onChange,
}) => {
  const [imgSize, setImgSize] = useState<{ w: number; h: number }>({
    w: videoWidth || 1280,
    h: videoHeight || 720,
  });

  const handleCanvasClick = (event: React.MouseEvent<SVGSVGElement>) => {
    const rect = event.currentTarget.getBoundingClientRect();
    const scaleX = (videoWidth || imgSize.w) / rect.width;
    const scaleY = (videoHeight || imgSize.h) / rect.height;
    const pt: Point2D = {
      x: Math.round((event.clientX - rect.left) * scaleX),
      y: Math.round((event.clientY - rect.top) * scaleY),
    };

    if (value.method === 'homography') {
      const current = value.src_points ?? [];
      if (current.length >= 4) {
        onChange({ ...value, src_points: [pt] });
      } else {
        onChange({ ...value, src_points: [...current, pt] });
      }
    } else {
      if (!value.ref_point_1 || (value.ref_point_1 && value.ref_point_2)) {
        onChange({ ...value, ref_point_1: pt, ref_point_2: null });
      } else {
        onChange({ ...value, ref_point_2: pt });
      }
    }
  };

  const resetPoints = () => {
    if (value.method === 'homography') {
      onChange({ ...value, src_points: [] });
    } else {
      onChange({ ...value, ref_point_1: null, ref_point_2: null });
    }
  };

  const viewW = videoWidth || imgSize.w || 1280;
  const viewH = videoHeight || imgSize.h || 720;

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="inline-flex rounded border border-line-strong bg-recessed p-0.5">
          <button
            type="button"
            onClick={() =>
              onChange({
                method: 'linear_ppm',
                pixels_per_meter: value.pixels_per_meter ?? 20,
                ref_distance_meters: value.ref_distance_meters ?? 15,
                ref_point_1: value.ref_point_1 ?? null,
                ref_point_2: value.ref_point_2 ?? null,
              })
            }
            className={`rounded-sm px-3 py-1 text-xs font-medium transition-colors ${
              value.method === 'linear_ppm'
                ? 'bg-surface text-ink border border-line'
                : 'text-ink-muted hover:text-ink border border-transparent'
            }`}
          >
            2-Point Linear Scale
          </button>
          <button
            type="button"
            onClick={() =>
              onChange({
                method: 'homography',
                road_width_meters: value.road_width_meters ?? 7.5,
                road_length_meters: value.road_length_meters ?? 30,
                src_points: value.src_points ?? [],
              })
            }
            className={`rounded-sm px-3 py-1 text-xs font-medium transition-colors ${
              value.method === 'homography'
                ? 'bg-surface text-ink border border-line'
                : 'text-ink-muted hover:text-ink border border-transparent'
            }`}
          >
            4-Point Homography
          </button>
        </div>

        <button type="button" onClick={resetPoints} className="rg-btn-tertiary">
          <RotateCcw className="h-3.5 w-3.5" /> Reset points
        </button>
      </div>

      {value.method === 'linear_ppm' ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div>
            <label className="rg-label">Reference distance (m)</label>
            <input
              type="number"
              min={1}
              max={500}
              step={0.5}
              className="rg-input font-mono tabular-nums"
              value={value.ref_distance_meters ?? 15}
              onChange={(e) => onChange({ ...value, ref_distance_meters: Number(e.target.value) })}
            />
          </div>
          <div>
            <label className="rg-label">Fallback scale (px/m)</label>
            <input
              type="number"
              min={1}
              max={2000}
              step={0.5}
              className="rg-input font-mono tabular-nums"
              value={value.pixels_per_meter ?? 20}
              onChange={(e) => onChange({ ...value, pixels_per_meter: Number(e.target.value) })}
            />
          </div>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div>
            <label className="rg-label">Road zone width (m)</label>
            <input
              type="number"
              min={1}
              max={100}
              step={0.5}
              className="rg-input font-mono tabular-nums"
              value={value.road_width_meters ?? 7.5}
              onChange={(e) => onChange({ ...value, road_width_meters: Number(e.target.value) })}
            />
          </div>
          <div>
            <label className="rg-label">Road zone length (m)</label>
            <input
              type="number"
              min={1}
              max={500}
              step={0.5}
              className="rg-input font-mono tabular-nums"
              value={value.road_length_meters ?? 30}
              onChange={(e) => onChange({ ...value, road_length_meters: Number(e.target.value) })}
            />
          </div>
        </div>
      )}

      {previewUrl ? (
        <div className="space-y-2">
          <div className="flex items-center gap-1.5 text-xs text-ink-secondary">
            <Crosshair className="h-3.5 w-3.5 text-warn shrink-0" />
            {value.method === 'homography'
              ? `Click 4 corners on the road plane clockwise (TL, TR, BR, BL): ${value.src_points?.length ?? 0}/4 placed.`
              : `Click 2 reference markers separated by ${value.ref_distance_meters ?? 15} m on the frame.`}
          </div>
          <div className="relative overflow-hidden rounded-sm border border-rail-border bg-stage p-1.5">
            <div className="relative overflow-hidden">
              <img
                src={previewUrl}
                alt="Video calibration frame"
                className="block w-full h-auto select-none"
                onLoad={(e) => {
                  const img = e.currentTarget;
                  setImgSize({ w: img.naturalWidth, h: img.naturalHeight });
                }}
              />
              <svg
                viewBox={`0 0 ${viewW} ${viewH}`}
                onClick={handleCanvasClick}
                className="absolute inset-0 h-full w-full cursor-crosshair"
              >
                {value.method === 'linear_ppm' && value.ref_point_1 && value.ref_point_2 && (
                  <line
                    x1={value.ref_point_1.x}
                    y1={value.ref_point_1.y}
                    x2={value.ref_point_2.x}
                    y2={value.ref_point_2.y}
                    stroke="#D69B42"
                    strokeWidth={Math.max(3, viewW / 320)}
                  />
                )}
                {value.method === 'linear_ppm' &&
                  [value.ref_point_1, value.ref_point_2].filter(Boolean).map((pt, idx) => (
                    <g key={idx}>
                      <circle
                        cx={pt!.x}
                        cy={pt!.y}
                        r={Math.max(7, viewW / 120)}
                        fill="#D69B42"
                        stroke="#171E1B"
                        strokeWidth={2}
                      />
                      <text
                        x={pt!.x + 12}
                        y={pt!.y - 10}
                        fill="#FFFFFF"
                        fontSize={Math.max(18, viewW / 48)}
                        fontWeight="600"
                      >
                        R{idx + 1}
                      </text>
                    </g>
                  ))}

                {value.method === 'homography' && value.src_points && value.src_points.length > 0 && (
                  <>
                    <polygon
                      points={value.src_points.map((p) => `${p.x},${p.y}`).join(' ')}
                      fill="rgba(214, 155, 66, 0.2)"
                      stroke="#D69B42"
                      strokeWidth={Math.max(3, viewW / 320)}
                    />
                    {value.src_points.map((pt, idx) => (
                      <g key={idx}>
                        <circle
                          cx={pt.x}
                          cy={pt.y}
                          r={Math.max(7, viewW / 120)}
                          fill="#D69B42"
                          stroke="#171E1B"
                          strokeWidth={2}
                        />
                        <text
                          x={pt.x + 12}
                          y={pt.y - 10}
                          fill="#FFFFFF"
                          fontSize={Math.max(18, viewW / 48)}
                          fontWeight="600"
                        >
                          P{idx + 1}
                        </text>
                      </g>
                    ))}
                  </>
                )}
              </svg>
            </div>
          </div>
        </div>
      ) : (
        <div className="rounded-sm border border-dashed border-line-strong bg-canvas px-3.5 py-3 text-xs text-ink-muted">
          Upload a road video to place calibration markers directly on its reference frame.
        </div>
      )}
    </div>
  );
};
