import type {MgOverlay, Scene} from '../../../types/plan';
import {Input} from '../../ui/Input';
import {Select} from '../../ui/Select';
import {Textarea} from '../../ui/Textarea';
import {Switch} from '../../ui/Switch';

export function MgOverlayEditor({overlay, scene, onChange, onDelete}: {overlay: MgOverlay; scene: Scene; onChange: (overlay: MgOverlay) => void; onDelete: () => void}) {
  const update = (fn: (copy: MgOverlay) => void) => {
    const copy = structuredClone(overlay);
    fn(copy);
    onChange(copy);
  };
  return (
    <div className="rounded-2xl border border-white/10 bg-white/5 p-3">
      <div className="mb-3 flex items-center justify-between">
        <Select className="w-40" value={overlay.type} onChange={(event) => update((copy) => { copy.type = event.target.value; })}>
          {['title', 'summary', 'caption', 'lower-third', 'sticker', 'mg-card', 'progress-bar'].map((item) => <option key={item} value={item}>{item}</option>)}
        </Select>
        <Switch checked={overlay.enabled} onChange={(checked) => update((copy) => { copy.enabled = checked; })} />
      </div>
      <div className="space-y-2">
        <Input value={overlay.content.title ?? ''} placeholder="标题" onChange={(event) => update((copy) => { copy.content.title = event.target.value; })} />
        <Textarea value={overlay.content.body ?? ''} placeholder="正文" onChange={(event) => update((copy) => { copy.content.body = event.target.value; })} />
        <Select value={overlay.segment_id ?? ''} onChange={(event) => update((copy) => { copy.segment_id = event.target.value || null; })}>
          <option value="">固定时间</option>
          {scene.narration_segments.map((segment) => <option key={segment.segment_id} value={segment.segment_id}>{segment.headline ?? segment.segment_id}</option>)}
        </Select>
        <div className="grid grid-cols-2 gap-2">
          <Input type="number" value={overlay.reveal_at_seconds ?? 0} onChange={(event) => update((copy) => { copy.reveal_at_seconds = Number(event.target.value); })} />
          <Input type="number" value={overlay.duration_seconds ?? ''} placeholder="时长" onChange={(event) => update((copy) => { copy.duration_seconds = event.target.value ? Number(event.target.value) : null; })} />
        </div>
        <Select value={overlay.position.preset} onChange={(event) => update((copy) => { copy.position.preset = event.target.value; })}>
          {['top-left', 'top-center', 'top-right', 'center', 'lower-third', 'bottom-center', 'custom'].map((item) => <option key={item} value={item}>{item}</option>)}
        </Select>
        <button onClick={onDelete} className="text-xs font-bold text-[var(--danger)]">删除叠加层</button>
      </div>
    </div>
  );
}

