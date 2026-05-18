import type {CSSProperties} from 'react';
import type {MgOverlay} from '../../types/plan';

export function MgOverlayLayer({overlays, currentTime, sceneDuration}: {overlays: MgOverlay[]; currentTime: number; sceneDuration: number}) {
  return (
    <>
      {overlays.filter((item) => item.enabled).map((overlay) => {
        const visible = isOverlayVisible(overlay, currentTime, sceneDuration);
        return (
          <div key={overlay.overlay_id} data-overlay-node={overlay.overlay_id} className="pointer-events-none absolute z-20 rounded-3xl border border-white/20 shadow-2xl" style={overlayStyle(overlay, visible)}>
            {overlay.content.title ? <h4 className="text-2xl font-black">{overlay.content.title}</h4> : null}
            {overlay.content.body ? <p className="mt-2 text-sm leading-6 opacity-80">{overlay.content.body}</p> : null}
            <div className="mt-3 flex flex-wrap gap-2">{overlay.content.chips.map((chip) => <span key={chip} className="rounded-full bg-[var(--accent)] px-2 py-1 text-xs font-black text-black">{chip}</span>)}</div>
          </div>
        );
      })}
    </>
  );
}

function overlayStyle(overlay: MgOverlay, visible: boolean): CSSProperties {
  const p = overlay.position;
  const style: CSSProperties = {
    width: p.width_px ?? 520,
    color: overlay.style.text_color,
    background: overlay.style.background,
    padding: overlay.style.padding_px,
    borderRadius: overlay.style.border_radius_px,
    opacity: visible ? overlay.style.opacity : 0,
    visibility: visible ? 'visible' : 'hidden',
    backdropFilter: overlay.style.blur_backdrop ? 'blur(18px)' : undefined,
    transition: `opacity ${overlay.motion.enter_duration}s ease, visibility ${overlay.motion.exit_duration}s ease`
  };
  if (p.preset === 'top-left') return {...style, left: 48 + p.offset_x, top: 48 + p.offset_y};
  if (p.preset === 'top-right') return {...style, right: 48 - p.offset_x, top: 48 + p.offset_y};
  if (p.preset === 'center') return {...style, left: '50%', top: '50%', transform: `translate(-50%,-50%) translate(${p.offset_x}px,${p.offset_y}px)`};
  return {...style, left: '50%', bottom: 90 - p.offset_y, transform: 'translateX(-50%)'};
}

function isOverlayVisible(overlay: MgOverlay, currentTime: number, sceneDuration: number) {
  const start = overlay.reveal_at_seconds ?? 0;
  const end = overlay.exit_at_seconds ?? (overlay.duration_seconds == null ? sceneDuration : start + overlay.duration_seconds);
  return currentTime >= start && currentTime <= end;
}
