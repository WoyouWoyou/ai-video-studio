import {Pause, Play} from 'lucide-react';
import {secondsLabel} from '../../lib/format';
import {usePlayerStore} from '../../store/usePlayerStore';
import {Button} from '../ui/Button';

export function PlayerControls() {
  const {isPlaying, currentTime, duration, toggle, setCurrentTime} = usePlayerStore();
  return (
    <div className="mt-5 flex items-center gap-4">
      <Button className="h-12 w-12 rounded-full p-0" onClick={toggle}>{isPlaying ? <Pause size={18} /> : <Play size={18} />}</Button>
      <input className="flex-1 accent-[var(--accent)]" type="range" min={0} max={duration} step={0.01} value={currentTime} onChange={(event) => setCurrentTime(Number(event.target.value))} />
      <div className="w-28 text-right text-sm font-bold text-white/70">{secondsLabel(currentTime)} / {secondsLabel(duration)}</div>
    </div>
  );
}

