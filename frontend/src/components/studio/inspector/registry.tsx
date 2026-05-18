import type {ComponentType} from 'react';
import type {Scene} from '../../../types/plan';
import {BackgroundPanel} from './BackgroundPanel';
import {NarrationPanel} from './NarrationPanel';
import {TtsPanel} from './TtsPanel';
import {SubtitlePanel} from './SubtitlePanel';
import {MgOverlayPanel} from './MgOverlayPanel';

export type InspectorPanelId = 'background' | 'voice' | 'subtitles' | 'mg';

export type InspectorPanelProps = {
  projectId: string;
  scene: Scene;
};

type InspectorPanelDefinition = {
  id: InspectorPanelId;
  label: string;
  Component: ComponentType<InspectorPanelProps>;
};

function VoicePanel({projectId, scene}: InspectorPanelProps) {
  return (
    <div className="space-y-5">
      <NarrationPanel scene={scene} />
      <TtsPanel projectId={projectId} scene={scene} />
    </div>
  );
}

function MgPanel({scene}: InspectorPanelProps) {
  return <MgOverlayPanel scene={scene} />;
}

export const inspectorPanels: InspectorPanelDefinition[] = [
  {id: 'voice', label: '① 口播', Component: VoicePanel},
  {id: 'background', label: '② 背景', Component: BackgroundPanel},
  {id: 'mg', label: '③ MG', Component: MgPanel},
  {id: 'subtitles', label: '④ 字幕', Component: SubtitlePanel}
];
