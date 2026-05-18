import type {MgOverlay, Scene} from '../../../types/plan';
import {localId} from '../../../lib/id';
import {useProjectStore} from '../../../store/useProjectStore';
import {Button} from '../../ui/Button';
import {MgOverlayEditor} from './MgOverlayEditor';

export function MgOverlayPanel({scene}: {scene: Scene}) {
  const patchScene = useProjectStore((state) => state.patchScene);
  const update = (overlay: MgOverlay) => patchScene(scene.scene_id, (draft) => {
    const index = draft.mg_overlays.findIndex((item) => item.overlay_id === overlay.overlay_id);
    if (index >= 0) draft.mg_overlays[index] = overlay;
  });
  const remove = (oid: string) => patchScene(scene.scene_id, (draft) => {
    draft.mg_overlays = draft.mg_overlays.filter((item) => item.overlay_id !== oid);
  });
  const add = () => patchScene(scene.scene_id, (draft) => {
    draft.mg_overlays.push({
      overlay_id: localId('ov'),
      type: 'mg-card',
      enabled: true,
      segment_id: draft.narration_segments[0]?.segment_id ?? null,
      reveal_at_seconds: 0,
      duration_seconds: null,
      exit_at_seconds: null,
      position: {preset: 'lower-third', offset_x: 0, offset_y: 0, width_px: 520, height_px: null},
      content: {title: '新的 MG 卡片', body: '写一点小结或强调信息。', icon: null, chips: []},
      style: {opacity: 0.85, background: 'rgba(18,18,18,0.56)', text_color: '#ffffff', border_radius_px: 22, padding_px: 20, blur_backdrop: true, accent_color: '#f8d766'},
      motion: {enter: 'rise-in', exit: 'fade-out', enter_duration: 0.6, exit_duration: 0.3}
    } as MgOverlay);
  });
  return (
    <div className="space-y-3">
      {scene.mg_overlays.map((overlay) => <MgOverlayEditor key={overlay.overlay_id} overlay={overlay} scene={scene} onChange={update} onDelete={() => remove(overlay.overlay_id)} />)}
      <Button className="w-full" onClick={add}>新增叠加层</Button>
    </div>
  );
}

