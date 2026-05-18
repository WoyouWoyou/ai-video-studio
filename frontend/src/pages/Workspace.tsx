import {useEffect, useMemo, useState} from 'react';
import {useNavigate, useParams} from 'react-router-dom';
import {TopBar} from '../components/layout/TopBar';
import {ThreeColumnLayout} from '../components/layout/ThreeColumnLayout';
import {SceneList} from '../components/studio/SceneList';
import {ScenePreview} from '../components/studio/ScenePreview';
import {SceneInspector} from '../components/studio/SceneInspector';
import {ExportDialog} from '../components/studio/ExportDialog';
import {ScriptReviewGate} from '../components/studio/ScriptReviewGate';
import {AiSettingsDialog} from '../components/studio/AiSettingsDialog';
import {PresentationMode} from '../components/studio/PresentationMode';
import {usePlayerStore} from '../store/usePlayerStore';
import {useProjectStore} from '../store/useProjectStore';

export function Workspace() {
  const {pid = ''} = useParams();
  const navigate = useNavigate();
  const {plan, load, saveNow, saving, dirty, lastSavedAt} = useProjectStore();
  const activeSceneId = usePlayerStore((state) => state.activeSceneId);
  const setActiveScene = usePlayerStore((state) => state.setActiveScene);
  const [exportOpen, setExportOpen] = useState(false);
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [presentOpen, setPresentOpen] = useState(false);

  useEffect(() => { if (pid) void load(pid); }, [pid, load]);
  useEffect(() => {
    if (plan?.scenes[0] && !activeSceneId) setActiveScene(plan.scenes[0].scene_id);
  }, [plan, activeSceneId, setActiveScene]);

  const scene = useMemo(() => plan?.scenes.find((item) => item.scene_id === activeSceneId) ?? plan?.scenes[0], [plan, activeSceneId]);
  if (!plan || !scene) return <div className="grid h-screen place-items-center text-white/50">加载工作台...</div>;
  const hasPendingReview = plan.script_review_draft?.status === 'pending';
  return (
    <>
      <TopBar
        plan={plan}
        onExport={() => setExportOpen(true)}
        onSave={() => void saveNow()}
        onSettings={() => setSettingsOpen(true)}
        onPresent={() => setPresentOpen(true)}
        onHome={() => navigate('/')}
        saving={saving}
        dirty={dirty}
        lastSavedAt={lastSavedAt}
      />
      {hasPendingReview ? (
        <ScriptReviewGate plan={plan} />
      ) : (
        <ThreeColumnLayout
          left={<SceneList plan={plan} />}
          center={<ScenePreview projectId={pid} scene={scene} settings={plan.global_settings} />}
          right={<SceneInspector projectId={pid} scene={scene} />}
        />
      )}
      <AiSettingsDialog plan={plan} open={settingsOpen} onClose={() => setSettingsOpen(false)} />
      <ExportDialog projectId={pid} open={exportOpen} onClose={() => setExportOpen(false)} />
      {presentOpen ? <PresentationMode projectId={pid} plan={plan} onClose={() => setPresentOpen(false)} /> : null}
    </>
  );
}
