import type {Scene} from '../../types/plan';
import {ScenePlayer} from '../player/ScenePlayer';
import {PlayerControls} from './PlayerControls';
import {Timeline} from './Timeline';

export function ScenePreview({projectId, scene, settings}: {projectId: string; scene: Scene; settings: any}) {
  return (
    <div className="flex h-full flex-col justify-center p-8">
      <div className="mx-auto w-full max-w-5xl">
        <div className="mb-5 flex items-end justify-between">
          <div>
            <div className="text-xs font-black uppercase tracking-[.22em] text-[var(--accent)]">{scene.scene_kicker}</div>
            <h1 className="mt-2 text-3xl font-black">{scene.scene_title}</h1>
          </div>
          <div className="text-right text-xs text-white/45">
            <div>{scene.background.type.toUpperCase()} PREVIEW</div>
            <div>{settings.resolution.width} × {settings.resolution.height}</div>
          </div>
        </div>
        <ScenePlayer projectId={projectId} scene={scene} settings={settings} />
        <PlayerControls />
        <Timeline scene={scene} />
      </div>
    </div>
  );
}
