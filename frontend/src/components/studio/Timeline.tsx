import type {Scene} from '../../types/plan';

export function Timeline({scene}: {scene: Scene}) {
  const duration = scene.scene_duration_seconds ?? 3;
  return (
    <div className="mt-4 h-16 rounded-2xl border border-white/10 bg-black/20 p-3">
      <div className="relative h-full">
        <div className="absolute left-0 right-0 top-1/2 h-1 -translate-y-1/2 rounded-full bg-white/10" />
        {scene.mg_overlays.map((overlay) => (
          <div key={overlay.overlay_id} title={overlay.content.title ?? overlay.overlay_id} className="absolute top-1/2 h-5 w-2 -translate-y-1/2 rounded-full bg-[var(--accent)]" style={{left: `${((overlay.reveal_at_seconds ?? 0) / duration) * 100}%`}} />
        ))}
      </div>
    </div>
  );
}

