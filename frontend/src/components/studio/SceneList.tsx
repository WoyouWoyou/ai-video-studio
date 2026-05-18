import {Plus} from 'lucide-react';
import {useState} from 'react';
import type {Plan} from '../../types/plan';
import {usePlayerStore} from '../../store/usePlayerStore';
import {useProjectStore} from '../../store/useProjectStore';
import {Button} from '../ui/Button';
import {SceneAiDraftDialog} from './SceneAiDraftDialog';
import {SceneListItem} from './SceneListItem';

export function SceneList({plan}: {plan: Plan}) {
  const activeSceneId = usePlayerStore((state) => state.activeSceneId) ?? plan.scenes[0]?.scene_id;
  const setActiveScene = usePlayerStore((state) => state.setActiveScene);
  const addScene = useProjectStore((state) => state.addScene);
  const [aiSceneId, setAiSceneId] = useState<string | null>(null);
  const aiScene = plan.scenes.find((scene) => scene.scene_id === aiSceneId) ?? null;
  return (
    <div className="flex h-full flex-col">
      <div className="border-b border-white/10 p-4">
        <div className="mb-1 text-lg font-black">文稿字幕</div>
        <div className="text-xs text-white/45">分镜总数 {plan.scenes.length}</div>
      </div>
      <div className="flex-1 space-y-3 overflow-y-auto p-4">
        {plan.scenes.map((scene) => (
          <SceneListItem
            key={scene.scene_id}
            scene={scene}
            active={scene.scene_id === activeSceneId}
            onClick={() => setActiveScene(scene.scene_id)}
            onAiDraft={() => {
              setActiveScene(scene.scene_id);
              setAiSceneId(scene.scene_id);
            }}
          />
        ))}
      </div>
      <div className="border-t border-white/10 p-4">
        <Button className="w-full" onClick={() => void addScene()}><Plus size={16} className="mr-2 inline" />新增分镜</Button>
      </div>
      <SceneAiDraftDialog projectId={plan.global_settings.project_id} scene={aiScene} open={Boolean(aiScene)} onClose={() => setAiSceneId(null)} />
    </div>
  );
}
