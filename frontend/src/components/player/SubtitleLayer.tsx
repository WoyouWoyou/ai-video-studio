import type {ReactNode} from 'react';
import type {Scene} from '../../types/plan';

export function SubtitleLayer({scene, currentTime}: {scene: Scene; currentTime: number}) {
  const cfg = scene.subtitle_config;
  if (!cfg.enabled) return null;
  if (cfg.mode === 'word' && scene.audio.word_timestamps.length > 0) {
    const words = scene.audio.word_timestamps;
    const activeIndex = words.findIndex((word, index) => {
      const nextStart = words[index + 1]?.start ?? word.end;
      return currentTime >= word.start && currentTime < nextStart;
    });
    const safeIndex = activeIndex === -1 ? words.length - 1 : activeIndex;
    const start = Math.max(0, safeIndex - 8);
    const end = Math.min(words.length, safeIndex + 9);
    const visible = words.slice(start, end);
    if (visible.length > 0) {
      return <SubtitleShell cfg={cfg}>{visible.map((word, index) => <span key={`${word.start}-${index}`} className={start + index === safeIndex ? 'word-hot' : ''}>{word.text}</span>)}</SubtitleShell>;
    }
  }
  const segments = scene.narration_segments;
  const active = segments.find((segment, index) => {
    const start = segment.start_seconds ?? 0;
    const end = segments[index + 1]?.start_seconds ?? scene.scene_duration_seconds ?? 999;
    return currentTime >= start && currentTime < end;
  }) ?? segments[0];
  if (!active) return null;
  return <SubtitleShell cfg={cfg}>{active.voiceover_text}</SubtitleShell>;
}

function SubtitleShell({cfg, children}: {cfg: any; children: ReactNode}) {
  return (
    <div className={`pointer-events-none absolute left-1/2 z-30 w-[86%] -translate-x-1/2 text-center ${cfg.position === 'top' ? 'top-[8%]' : cfg.position === 'center' ? 'top-1/2 -translate-y-1/2' : ''}`} style={cfg.position === 'bottom' ? {bottom: cfg.bottom_offset_px} : undefined}>
      <p style={{fontSize: cfg.font_size_px, color: cfg.color, background: cfg.background}} className="inline rounded-2xl px-5 py-3 font-black leading-[1.5] shadow-2xl">{children}</p>
    </div>
  );
}
