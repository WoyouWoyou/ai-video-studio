import {FolderOpen, Presentation, Save, SlidersHorizontal, Sparkles, Upload} from 'lucide-react';
import {Button} from '../ui/Button';
import {secondsLabel} from '../../lib/format';
import type {Plan} from '../../types/plan';

export function TopBar({
  plan,
  onExport,
  onSave,
  onSettings,
  onPresent,
  onHome,
  saving,
  dirty,
  lastSavedAt
}: {
  plan: Plan | null;
  onExport: () => void;
  onSave: () => void;
  onSettings: () => void;
  onPresent: () => void;
  onHome: () => void;
  saving: boolean;
  dirty: boolean;
  lastSavedAt: string | null;
}) {
  return (
    <header className="flex h-16 items-center justify-between border-b border-white/10 px-5">
      <div className="flex items-center gap-3">
        <div className="grid h-9 w-9 place-items-center rounded-2xl bg-[var(--accent)] text-black"><Sparkles size={18} /></div>
        <div>
          <div className="text-sm font-black">AI Video Studio</div>
          <div className="text-xs text-white/45">猫咪认真AI · 分镜级视频工作台</div>
        </div>
      </div>
      <div className="text-center">
        <div className="text-sm font-semibold">{plan?.global_settings.project_name ?? '未打开项目'}</div>
        <div className="text-xs text-white/45">
          {plan?.scenes.length ?? 0} 个分镜 · {secondsLabel(plan?.global_settings.total_duration_seconds)}
          {dirty ? ' · 未保存' : lastSavedAt ? ' · 已保存' : ''}
        </div>
      </div>
      <div className="flex gap-2">
        <Button onClick={onHome}><FolderOpen size={16} className="mr-2 inline" />项目</Button>
        <Button onClick={onSettings} disabled={!plan}><SlidersHorizontal size={16} className="mr-2 inline" />AI配置</Button>
        <Button onClick={onPresent} disabled={!plan}><Presentation size={16} className="mr-2 inline" />演讲模式</Button>
        <Button onClick={onSave} disabled={!plan || saving}><Save size={16} className="mr-2 inline" />{saving ? '保存中' : '保存'}</Button>
        <Button onClick={onExport} disabled={!plan}><Upload size={16} className="mr-2 inline" />导出</Button>
      </div>
    </header>
  );
}
