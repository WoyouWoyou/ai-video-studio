import type {Scene} from '../types/plan';

export function sceneDuration(scene?: Scene | null) {
  return Math.max(scene?.scene_duration_seconds ?? scene?.audio.duration_seconds ?? 3, 1.2);
}

