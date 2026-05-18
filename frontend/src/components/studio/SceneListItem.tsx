import {clsx} from 'clsx';
import {Image, Mic, Subtitles, Wand2} from 'lucide-react';
import type {Scene} from '../../types/plan';
import {secondsLabel} from '../../lib/format';

export function SceneListItem({scene, active, onClick, onAiDraft}: {scene: Scene; active: boolean; onClick: () => void; onAiDraft: () => void}) {
  return (
    <div
      role="button"
      tabIndex={0}
      onClick={onClick}
      onKeyDown={(event) => {
        if (event.key === 'Enter' || event.key === ' ') onClick();
      }}
      className={clsx('w-full rounded-2xl border p-3 text-left transition', active ? 'border-white/25 bg-white/12' : 'border-white/8 bg-white/5 hover:bg-white/8')}
    >
      <div className="mb-2 flex items-center justify-between">
        <span className="rounded-lg bg-white/12 px-2 py-1 text-xs text-white/70">{scene.page_label ?? scene.scene_id}</span>
        <span className="text-xs text-white/45">{secondsLabel(scene.scene_duration_seconds)}</span>
      </div>
      <div className="line-clamp-2 text-sm font-bold">{scene.scene_title}</div>
      <p className="mt-2 line-clamp-2 text-xs leading-5 text-white/45">{scene.narration_text}</p>
      <div className="mt-3 flex gap-2 text-white/45">
        <Image size={14} className={scene.background.image?.asset_path ? 'text-[var(--accent-2)]' : ''} />
        <Mic size={14} className={scene.audio.asset_path ? 'text-[var(--accent-2)]' : ''} />
        <Subtitles size={14} className={scene.subtitle_config.enabled ? 'text-[var(--accent-2)]' : ''} />
        <Wand2 size={14} className={scene.mg_overlays.length ? 'text-[var(--accent-2)]' : ''} />
        <button
          type="button"
          title="AI 整理当前分镜"
          className="ml-auto rounded-lg border border-[var(--accent-2)]/30 px-2 py-1 text-[10px] font-bold text-[var(--accent-2)] transition hover:bg-[var(--accent-2)]/10"
          onClick={(event) => {
            event.stopPropagation();
            onAiDraft();
          }}
        >
          AI 整理
        </button>
      </div>
    </div>
  );
}
