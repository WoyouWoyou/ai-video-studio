import {gsap} from 'gsap';
import type {MgOverlay} from '../types/plan';

export function buildOverlayTimeline(nodes: Record<string, HTMLElement>, overlays: MgOverlay[]) {
  const tl = gsap.timeline({paused: true});
  overlays.forEach((overlay) => {
    const node = nodes[overlay.overlay_id];
    if (!node || !overlay.enabled) return;
    const start = overlay.reveal_at_seconds ?? 0;
    const end = overlay.exit_at_seconds ?? start + (overlay.duration_seconds ?? 999);
    tl.fromTo(node, {opacity: 0, y: 28, filter: 'blur(10px)'}, {opacity: overlay.style.opacity, y: 0, filter: 'blur(0px)', duration: overlay.motion.enter_duration, ease: 'power3.out'}, start);
    if (Number.isFinite(end)) {
      tl.to(node, {opacity: 0, y: 12, duration: overlay.motion.exit_duration, ease: 'power2.in'}, end);
    }
  });
  return tl;
}

