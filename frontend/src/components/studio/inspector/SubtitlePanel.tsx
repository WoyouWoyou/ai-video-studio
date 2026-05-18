import type {Scene} from '../../../types/plan';
import {useProjectStore} from '../../../store/useProjectStore';
import {refreshSubtitles} from '../../../api/subtitles';
import {Button} from '../../ui/Button';
import {Select} from '../../ui/Select';
import {Switch} from '../../ui/Switch';

export function SubtitlePanel({projectId, scene}: {projectId: string; scene: Scene}) {
  const patchScene = useProjectStore((state) => state.patchScene);
  const load = useProjectStore((state) => state.load);
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between"><span className="text-sm">启用字幕</span><Switch checked={scene.subtitle_config.enabled} onChange={(checked) => patchScene(scene.scene_id, (draft) => { draft.subtitle_config.enabled = checked; })} /></div>
      <Select value={scene.subtitle_config.mode} onChange={(event) => patchScene(scene.scene_id, (draft) => { draft.subtitle_config.mode = event.target.value; })}>
        <option value="segment">Segment 高亮</option>
        <option value="word">Word 高亮</option>
      </Select>
      <Select value={scene.subtitle_config.position} onChange={(event) => patchScene(scene.scene_id, (draft) => { draft.subtitle_config.position = event.target.value; })}>
        <option value="bottom">底部</option>
        <option value="center">中间</option>
        <option value="top">顶部</option>
      </Select>
      <Button onClick={() => refreshSubtitles(projectId, scene.scene_id).then(() => load(projectId))}>刷新字幕时间轴</Button>
    </div>
  );
}

