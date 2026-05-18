import {useEffect, useMemo, useRef, useState} from 'react';
import type {Scene} from '../../types/plan';
import {assetUrl} from '../../lib/format';
import {sceneDuration} from '../../lib/timing';
import {usePlayerStore} from '../../store/usePlayerStore';
import {BackgroundLayer} from './BackgroundLayer';
import {MgOverlayLayer} from './MgOverlayLayer';
import {SubtitleLayer} from './SubtitleLayer';

export function ScenePlayer({projectId, scene, settings}: {projectId: string; scene: Scene; settings: any}) {
  const frameRef = useRef<HTMLDivElement>(null);
  const audioRef = useRef<HTMLAudioElement>(null);
  const rafRef = useRef<number | null>(null);
  const [scale, setScale] = useState(1);
  const isPlaying = usePlayerStore((state) => state.isPlaying);
  const currentTime = usePlayerStore((state) => state.currentTime);
  const setCurrentTime = usePlayerStore((state) => state.setCurrentTime);
  const setDuration = usePlayerStore((state) => state.setDuration);
  const audioSrc = useMemo(() => {
    if (!scene.audio.asset_path) return '';
    const version = scene.audio.tts_signature || scene.audio.generated_at || String(scene.audio.duration_seconds ?? '');
    const separator = assetUrl(projectId, scene.audio.asset_path).includes('?') ? '&' : '?';
    return `${assetUrl(projectId, scene.audio.asset_path)}${separator}v=${encodeURIComponent(version)}`;
  }, [projectId, scene.audio.asset_path, scene.audio.duration_seconds, scene.audio.generated_at, scene.audio.tts_signature]);

  useEffect(() => {
    setDuration(sceneDuration(scene));
  }, [scene, setDuration]);

  useEffect(() => {
    const audio = audioRef.current;
    if (audio) {
      if (isPlaying) void audio.play();
      else audio.pause();
      return;
    }
    if (!isPlaying) {
      if (rafRef.current) window.cancelAnimationFrame(rafRef.current);
      rafRef.current = null;
      return;
    }
    let last = performance.now();
    const tick = (now: number) => {
      const delta = (now - last) / 1000;
      last = now;
      const duration = sceneDuration(scene);
      const next = Math.min(duration, usePlayerStore.getState().currentTime + delta);
      setCurrentTime(next);
      if (next >= duration) {
        usePlayerStore.getState().pause();
        rafRef.current = null;
        return;
      }
      rafRef.current = window.requestAnimationFrame(tick);
    };
    rafRef.current = window.requestAnimationFrame(tick);
    return () => {
      if (rafRef.current) window.cancelAnimationFrame(rafRef.current);
      rafRef.current = null;
    };
  }, [audioSrc, isPlaying, scene, setCurrentTime]);

  useEffect(() => {
    const audio = audioRef.current;
    if (audio && Math.abs(audio.currentTime - currentTime) > 0.35) {
      audio.currentTime = currentTime;
    }
  }, [currentTime]);

  useEffect(() => {
    setCurrentTime(0);
  }, [scene.scene_id, setCurrentTime]);

  useEffect(() => {
    const audio = audioRef.current;
    if (!audio) return;
    audio.load();
    setCurrentTime(0);
  }, [audioSrc, setCurrentTime]);

  useEffect(() => {
    const frame = frameRef.current;
    if (!frame) return;
    const update = () => {
      const rect = frame.getBoundingClientRect();
      setScale(Math.min(rect.width / settings.resolution.width, rect.height / settings.resolution.height));
    };
    update();
    const observer = new ResizeObserver(update);
    observer.observe(frame);
    return () => observer.disconnect();
  }, [settings.resolution.height, settings.resolution.width]);

  const width = settings.resolution.width;
  const height = settings.resolution.height;

  return (
    <div
      ref={frameRef}
      className="relative w-full overflow-hidden rounded-3xl bg-black shadow-2xl"
      style={{aspectRatio: `${width} / ${height}`}}
    >
      <div
        className="absolute left-0 top-0 overflow-hidden"
        style={{width, height, transform: `scale(${scale})`, transformOrigin: 'top left'}}
      >
        <BackgroundLayer projectId={projectId} scene={scene} width={width} height={height} currentTime={currentTime} />
        <MgOverlayLayer overlays={scene.mg_overlays} currentTime={currentTime} sceneDuration={sceneDuration(scene)} />
        <SubtitleLayer scene={scene} currentTime={currentTime} />
      </div>
      {audioSrc ? (
        <audio key={audioSrc} ref={audioRef} src={audioSrc} onTimeUpdate={(event) => setCurrentTime(event.currentTarget.currentTime)} onEnded={() => usePlayerStore.getState().pause()} />
      ) : null}
    </div>
  );
}
