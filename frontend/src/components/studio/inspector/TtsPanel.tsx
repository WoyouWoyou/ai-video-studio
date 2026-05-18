import type {Scene} from '../../../types/plan';
import {useProjectStore} from '../../../store/useProjectStore';
import {generateTts} from '../../../api/tts';
import {secondsLabel} from '../../../lib/format';
import {Button} from '../../ui/Button';
import {Select} from '../../ui/Select';
import {useUiStore} from '../../../store/useUiStore';

const VOICES = [
  ['zh-CN-XiaoxiaoNeural', '晓晓 · 女声 · 普通话'],
  ['zh-CN-YunyangNeural', '云扬 · 男声 · 新闻感'],
  ['zh-CN-XiaoyiNeural', '晓伊 · 女声 · 温柔'],
  ['zh-CN-YunjianNeural', '云健 · 男声 · 稳重'],
  ['zh-CN-YunxiNeural', '云希 · 男声 · 年轻'],
  ['zh-CN-YunxiaNeural', '云夏 · 儿童/少年'],
  ['en-US-MichelleNeural', 'Michelle · English'],
  ['en-US-AriaNeural', 'Aria · English'],
  ['en-US-GuyNeural', 'Guy · English'],
];

const RATES = ['-20%', '-10%', '+0%', '+10%', '+20%', '+30%'];
const PITCHES = ['default', '-20%', '-10%', '+0%', '+10%', '+20%'];
const VOLUMES = ['-20%', '-10%', '+0%', '+10%', '+20%'];

export function TtsPanel({projectId, scene}: {projectId: string; scene: Scene}) {
  const patchScene = useProjectStore((state) => state.patchScene);
  const saveNow = useProjectStore((state) => state.saveNow);
  const load = useProjectStore((state) => state.load);
  const setToast = useUiStore((state) => state.setToast);
  const updateTtsConfig = (key: string, value: string) => {
    patchScene(scene.scene_id, (draft) => {
      draft.tts_config[key] = value;
      draft.audio = {asset_path: null, duration_seconds: null, word_timestamps: [], generated_at: null, tts_signature: null};
    });
  };
  return (
    <div className="space-y-3">
      <label className="block text-xs text-white/45">Edge TTS Voice</label>
      <Select value={scene.tts_config.voice} onChange={(event) => updateTtsConfig('voice', event.target.value)}>
        {VOICES.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
      </Select>
      <div className="grid grid-cols-3 gap-2">
        <Select value={scene.tts_config.rate} onChange={(event) => updateTtsConfig('rate', event.target.value)}>{RATES.map((item) => <option key={item}>{item}</option>)}</Select>
        <Select value={scene.tts_config.pitch} onChange={(event) => updateTtsConfig('pitch', event.target.value)}>{PITCHES.map((item) => <option key={item}>{item}</option>)}</Select>
        <Select value={scene.tts_config.volume} onChange={(event) => updateTtsConfig('volume', event.target.value)}>{VOLUMES.map((item) => <option key={item}>{item}</option>)}</Select>
      </div>
      <Button onClick={() => saveNow().then(() => generateTts(projectId, scene.scene_id, true)).then(() => load(projectId)).then(() => setToast('配音已生成')).catch((error) => setToast(error.response?.data?.message ?? '配音生成失败'))}>生成配音</Button>
      <div className="text-xs text-white/45">当前音频：{scene.audio.asset_path ? secondsLabel(scene.audio.duration_seconds) : '未生成'}</div>
    </div>
  );
}
