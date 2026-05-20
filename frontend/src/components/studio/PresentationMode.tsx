import {useEffect, useMemo, useRef, useState} from 'react';
import {Captions, CaptionsOff, MousePointerClick, Pause, Play, Timer, X} from 'lucide-react';
import type {Plan} from '../../types/plan';
import {sceneDuration} from '../../lib/timing';
import {secondsLabel} from '../../lib/format';
import {usePlayerStore} from '../../store/usePlayerStore';
import {Button} from '../ui/Button';
import {ScenePlayer} from '../player/ScenePlayer';

export function PresentationMode({projectId, plan, onClose}: {projectId: string; plan: Plan; onClose: () => void}) {
  const [sceneIndex, setSceneIndex] = useState(0);
  const [stepIndex, setStepIndex] = useState(0);
  const [showSubtitles, setShowSubtitles] = useState(true);
  const [playbackMode, setPlaybackMode] = useState<'manual' | 'auto'>('manual');
  const pendingAutoPlayRef = useRef(false);
  const syncingStepFromTimeRef = useRef(false);
  const setActiveScene = usePlayerStore((state) => state.setActiveScene);
  const setCurrentTime = usePlayerStore((state) => state.setCurrentTime);
  const currentTime = usePlayerStore((state) => state.currentTime);
  const isPlaying = usePlayerStore((state) => state.isPlaying);
  const play = usePlayerStore((state) => state.play);
  const pause = usePlayerStore((state) => state.pause);
  const toggle = usePlayerStore((state) => state.toggle);
  const scene = plan.scenes[sceneIndex] ?? plan.scenes[0];
  const displayScene = useMemo(() => {
    if (showSubtitles) return scene;
    return {...scene, subtitle_config: {...scene.subtitle_config, enabled: false}};
  }, [scene, showSubtitles]);
  const stepTimes = useMemo(() => buildStepTimes(scene), [scene]);
  const displayStepIndex = stepIndexForTime(stepTimes, currentTime);
  const speakerScript = useMemo(() => narrationForSpeaker(scene), [scene]);
  const stageAspect = plan.global_settings.resolution.width / plan.global_settings.resolution.height;

  useEffect(() => {
    setActiveScene(scene.scene_id);
    setStepIndex(0);
    setCurrentTime(0);
    if (pendingAutoPlayRef.current && playbackMode === 'auto') {
      pendingAutoPlayRef.current = false;
      window.requestAnimationFrame(() => play());
    }
  }, [scene.scene_id, setActiveScene, setCurrentTime, playbackMode, play]);

  useEffect(() => {
    if (syncingStepFromTimeRef.current) {
      syncingStepFromTimeRef.current = false;
      return;
    }
    const target = stepTimes[Math.min(stepIndex, stepTimes.length - 1)] ?? 0;
    setCurrentTime(target);
  }, [stepIndex, stepTimes, setCurrentTime]);

  useEffect(() => {
    const nextStepIndex = stepIndexForTime(stepTimes, currentTime);
    if (nextStepIndex === stepIndex) return;
    syncingStepFromTimeRef.current = true;
    setStepIndex(nextStepIndex);
  }, [currentTime, stepIndex, stepTimes]);

  useEffect(() => {
    if (!isPlaying) return;
    const duration = sceneDuration(scene);
    if (currentTime < duration - 0.08) return;
    if (playbackMode === 'manual' || sceneIndex >= plan.scenes.length - 1) {
      pause();
      return;
    }
    pendingAutoPlayRef.current = true;
    setSceneIndex((value) => value + 1);
    setStepIndex(0);
  }, [currentTime, isPlaying, pause, plan.scenes.length, play, playbackMode, scene, sceneIndex]);

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement | null;
      if (target instanceof HTMLInputElement || target instanceof HTMLTextAreaElement || target?.isContentEditable) return;
      if (event.key === 'Escape') onClose();
      if (event.key === ' ' || event.key === 'Enter' || event.key === 'ArrowRight') {
        event.preventDefault();
        next();
      }
      if (event.key === 'ArrowLeft') {
        event.preventDefault();
        prev();
      }
    };
    window.addEventListener('keydown', onKey, {capture: true});
    return () => window.removeEventListener('keydown', onKey, {capture: true} as EventListenerOptions);
  });

  const next = () => {
    if (stepIndex < stepTimes.length - 1) {
      pause();
      setStepIndex((value) => value + 1);
      return;
    }
    if (sceneIndex < plan.scenes.length - 1) {
      pause();
      setSceneIndex((value) => value + 1);
    }
  };

  const prev = () => {
    if (stepIndex > 0) {
      pause();
      setStepIndex((value) => value - 1);
      return;
    }
    if (sceneIndex > 0) {
      const prevScene = plan.scenes[sceneIndex - 1];
      pause();
      setSceneIndex((value) => value - 1);
      setStepIndex(buildStepTimes(prevScene).length - 1);
    }
  };

  const jumpToScene = (index: number) => {
    if (playbackMode === 'auto') {
      setStepIndex(0);
      if (index === sceneIndex) {
        setCurrentTime(0);
        window.requestAnimationFrame(() => play());
        return;
      }
      pendingAutoPlayRef.current = true;
      setSceneIndex(index);
      return;
    }
    pendingAutoPlayRef.current = false;
    setSceneIndex(index);
    setStepIndex(0);
    pause();
  };

  const progress = `${sceneIndex + 1}/${plan.scenes.length} · step ${displayStepIndex + 1}/${stepTimes.length}`;

  return (
    <div className="fixed inset-0 z-50 flex flex-col bg-black text-white">
      <div className="absolute left-5 top-4 z-20 flex items-center gap-2 rounded-2xl border border-white/10 bg-black/55 px-4 py-3 backdrop-blur">
        <div>
          <div className="text-sm font-black">{plan.global_settings.project_name}</div>
          <div className="mt-0.5 text-[10px] font-black uppercase tracking-[0.18em] text-[var(--accent)]">猫咪认真AI</div>
          <div className="text-xs text-white/50">{progress} · {secondsLabel(currentTime)} / {secondsLabel(sceneDuration(scene))}</div>
        </div>
      </div>
      <div className="absolute right-5 top-4 z-20 flex gap-2" data-no-step>
        <Button
          onClick={() => {
            const nextMode = playbackMode === 'manual' ? 'auto' : 'manual';
            setPlaybackMode(nextMode);
            if (nextMode === 'manual') pause();
          }}
        >
          {playbackMode === 'manual' ? <MousePointerClick size={16} className="mr-2 inline" /> : <Timer size={16} className="mr-2 inline" />}
          {playbackMode === 'manual' ? '手动播放' : '自动播放'}
          <StatusPill active={playbackMode === 'auto'} />
        </Button>
        <Button onClick={toggle}>{isPlaying ? <Pause size={16} className="mr-2 inline" /> : <Play size={16} className="mr-2 inline" />}{isPlaying ? '暂停音频' : '播放音频'}<StatusPill active={isPlaying} /></Button>
        <Button onClick={() => setShowSubtitles((value) => !value)}>{showSubtitles ? <Captions size={16} className="mr-2 inline" /> : <CaptionsOff size={16} className="mr-2 inline" />}{showSubtitles ? '字幕开' : '字幕关'}<StatusPill active={showSubtitles} /></Button>
        <Button onClick={onClose}><X size={16} className="mr-2 inline" />退出</Button>
      </div>
      <div className="relative z-10 flex min-h-0 flex-1 items-center justify-center px-8 pb-6 pt-24">
        <button className="absolute inset-0 z-0" onClick={next} aria-label="下一步" />
        <div className="relative z-10" style={{width: `min(92vw, 1500px, calc((100vh - 20rem) * ${stageAspect}))`}}>
          <ScenePlayer projectId={projectId} scene={displayScene} settings={plan.global_settings} />
        </div>
      </div>
      <div className="relative z-20 shrink-0 border-t border-white/10 bg-black/88 px-6 py-3 backdrop-blur" data-no-step>
        <div className="mx-auto mb-3 max-w-6xl rounded-2xl border border-white/10 bg-white/[0.04] px-4 py-3">
          <div className="mb-1 flex items-center justify-between gap-3">
            <span className="text-xs font-black uppercase tracking-[0.22em] text-[var(--accent)]">Speaker Script</span>
            <span className="text-xs text-white/35">{scene.scene_title}</span>
          </div>
          <div className="max-h-20 overflow-y-auto text-sm leading-6 text-white/78">
            {speakerScript}
          </div>
        </div>
        <div className="mb-2 flex justify-center gap-3 text-xs text-white/45">
          <span>{playbackMode === 'manual' ? '手动模式：点击画面 / Space / → 才进入下一动效或下一分镜' : '自动模式：播放音频后会连续走时间线，分镜结束自动进入下一镜'}</span>
          <span>← 返回</span>
          <span>Esc 退出</span>
        </div>
        <div className="flex items-center gap-5 overflow-x-auto whitespace-nowrap text-xs">
          {plan.scenes.map((item, index) => (
            <button
              key={item.scene_id}
              className={`group flex max-w-[260px] items-center gap-2 border px-3 py-2 text-left transition ${index === sceneIndex ? 'border-[var(--accent)] text-white' : 'border-transparent text-white/45 hover:text-white/80'}`}
              onClick={() => jumpToScene(index)}
            >
              <span className="font-mono text-[var(--accent)]">{String(index + 1).padStart(2, '0')}</span>
              <span className="truncate">{item.scene_title}</span>
              {index === sceneIndex ? <span className="ml-1 tracking-[0.18em] text-[var(--accent)]">{Array.from({length: stepTimes.length}).map((_, dot) => dot === displayStepIndex ? '●' : '○').join('')}</span> : null}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}

function buildStepTimes(scene: Plan['scenes'][number]) {
  const duration = sceneDuration(scene);
  const visualTimeline = scene.background.html?.design?.visual_timeline;
  const visualStarts = Array.isArray(visualTimeline)
    ? visualTimeline.map((item) => Number(item.start_seconds ?? 0)).filter((value) => Number.isFinite(value))
    : [];
  const narrationStarts = scene.narration_segments.map((segment) => Number(segment.start_seconds ?? 0)).filter((value) => Number.isFinite(value));
  const starts = [...visualStarts, ...narrationStarts].filter((value) => value >= 0 && value < duration).map((value) => Math.round(value * 100) / 100);
  const merged = Array.from(new Set([0, ...starts, Math.max(0, duration - 0.03)])).sort((a, b) => a - b);
  return merged.length ? merged : [0, duration];
}

function stepIndexForTime(stepTimes: number[], currentTime: number) {
  let activeIndex = 0;
  for (let index = 0; index < stepTimes.length; index += 1) {
    if (currentTime + 0.03 >= stepTimes[index]) activeIndex = index;
  }
  return activeIndex;
}

function narrationForSpeaker(scene: Plan['scenes'][number]) {
  const text = scene.narration_text?.trim();
  if (text) return text;
  return scene.narration_segments.map((segment) => segment.voiceover_text).filter(Boolean).join('\n');
}

function StatusPill({active}: {active: boolean}) {
  return (
    <span className={`ml-2 inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[10px] font-black tracking-[0.12em] ${active ? 'border-emerald-300/30 bg-emerald-400/12 text-emerald-300' : 'border-red-300/30 bg-red-400/12 text-red-300'}`}>
      <span className={`h-1.5 w-1.5 rounded-full ${active ? 'bg-emerald-300' : 'bg-red-300'}`} />
      {active ? 'ON' : 'OFF'}
    </span>
  );
}
