import {useState} from 'react';
import type {Scene} from '../../types/plan';
import {TabButton} from '../ui/Tabs';
import {inspectorPanels, type InspectorPanelId} from './inspector/registry';

export function SceneInspector({projectId, scene}: {projectId: string; scene: Scene}) {
  const [tab, setTab] = useState<InspectorPanelId>('voice');
  const activePanel = inspectorPanels.find((panel) => panel.id === tab) ?? inspectorPanels[0];
  const ActivePanel = activePanel.Component;
  return (
    <div className="flex h-full min-h-0 flex-col overflow-hidden">
      <div className="shrink-0 border-b border-white/10 p-4">
        <div className="text-lg font-black">属性面板</div>
        <div className="mt-1 text-xs text-white/45">{scene.scene_id}</div>
      </div>
      <div className="shrink-0 flex gap-2 border-b border-white/10 p-3">
        {inspectorPanels.map((panel) => (
          <TabButton key={panel.id} active={tab === panel.id} onClick={() => setTab(panel.id)}>
            {panel.label}
          </TabButton>
        ))}
      </div>
      <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain p-4 pb-28">
        <ActivePanel projectId={projectId} scene={scene} />
      </div>
    </div>
  );
}
