import type {Scene} from '../../../types/plan';
import {useProjectStore} from '../../../store/useProjectStore';
import {Input} from '../../ui/Input';
import {Textarea} from '../../ui/Textarea';

export function NarrationPanel({scene}: {scene: Scene}) {
  const patchScene = useProjectStore((state) => state.patchScene);
  const updateNarration = (text: string) => {
    patchScene(scene.scene_id, (draft) => {
      draft.narration_text = text;
      draft.narration_segments = [{segment_id: 'seg_1', headline: '口播', voiceover_text: text, start_seconds: 0}];
      draft.scene_duration_seconds = estimateNarrationDuration(text);
      draft.audio = {asset_path: null, duration_seconds: null, word_timestamps: [], generated_at: null, tts_signature: null};
    });
  };
  return (
    <div className="space-y-3">
      <div>
        <label className="mb-2 block text-xs text-white/45">分镜标题（会进入 HTML 画面）</label>
        <Input value={scene.scene_title} onChange={(event) => patchScene(scene.scene_id, (draft) => { draft.scene_title = event.target.value; draft.page_label = event.target.value; })} />
      </div>
      <div>
        <label className="mb-2 block text-xs text-white/45">分镜小结 / 视觉主题</label>
        <Textarea value={scene.scene_summary ?? ''} onChange={(event) => patchScene(scene.scene_id, (draft) => { draft.scene_summary = event.target.value; })} />
      </div>
      <label className="mb-2 block text-xs text-white/45">口播全文</label>
      <Textarea value={scene.narration_text} onChange={(event) => updateNarration(event.target.value)} />
    </div>
  );
}

function estimateNarrationDuration(text: string) {
  const cleanLength = text.replace(/\s/g, '').length;
  return Math.max(3, Math.round((cleanLength / 6) * 10) / 10);
}
