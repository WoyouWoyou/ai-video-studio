import {useEffect, useRef, useState} from 'react';
import {useNavigate} from 'react-router-dom';
import {getAiRuntimeSettings, type AiRuntimeSettings} from '../api/settings';
import {createProject, createScriptDraft, listProjects, type ProjectSummary} from '../api/projects';
import {HomeAiConfigDialog} from '../components/studio/HomeAiConfigDialog';
import {Button} from '../components/ui/Button';
import {Input} from '../components/ui/Input';
import {Textarea} from '../components/ui/Textarea';
import {secondsLabel} from '../lib/format';

const SCRIPT_DRAFT_DIRECTION = '参考 web-design-website 演示稿模式：先整理信息池，再给开发计划；每个分镜像一个 chapter，口播拆成 5-10 秒的 step，画面元素按口播节奏逐次出现，底部保留栏目导航，最后一帧必须保留本分镜全部关键视觉元素。';

export function ProjectList() {
  const [projects, setProjects] = useState<ProjectSummary[]>([]);
  const [name, setName] = useState('新的 AI 视频');
  const [script, setScript] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [configOpen, setConfigOpen] = useState(false);
  const [runtime, setRuntime] = useState<AiRuntimeSettings | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);
  const navigate = useNavigate();
  useEffect(() => { listProjects().then(setProjects).catch(console.error); }, []);
  useEffect(() => { getAiRuntimeSettings().then(setRuntime).catch(console.error); }, []);
  const create = async () => {
    const plan = await createProject(name);
    navigate(`/projects/${plan.global_settings.project_id}`);
  };
  const createFromScript = async () => {
    if (!script.trim() || busy) return;
    setBusy(true);
    setError('');
    try {
      const plan = await createProject(name || '口播稿视频');
      const draftPlan = await createScriptDraft(
        plan.global_settings.project_id,
        script,
        true,
        true,
        null,
        SCRIPT_DRAFT_DIRECTION,
        'web-design-website',
      );
      navigate(`/projects/${draftPlan.global_settings.project_id}`);
    } catch (requestError: any) {
      setError(requestError.response?.data?.message ?? 'AI 生成初步方案失败，请先检查 AI 配置或稍后重试。');
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="min-h-screen p-10">
      <div className="mx-auto max-w-5xl">
        <div className="mb-10 flex flex-col gap-6 md:flex-row md:items-start md:justify-between">
          <div>
            <div className="text-sm font-black uppercase tracking-[.3em] text-[var(--accent)]">AI Video Studio</div>
            <div className="mt-3 inline-flex rounded-full border border-white/10 bg-white/[0.06] px-3 py-1 text-xs font-black tracking-[0.18em] text-white/55">猫咪认真AI 出品</div>
            <h1 className="mt-4 max-w-3xl font-display text-6xl font-black leading-[.95]">分镜级 AI 视频工作台</h1>
            <p className="mt-5 max-w-2xl text-white/58">新建空白项目，逐个分镜生成背景、配音、字幕和半透明 MG 动画，最终用 HyperFrames 一次导出。</p>
          </div>
          <div className="glass w-full shrink-0 rounded-3xl p-4 md:w-72">
            <div className="text-xs font-black uppercase tracking-[.2em] text-white/35">First Run</div>
            <div className="mt-2 text-lg font-black">AI 配置</div>
            <p className="mt-2 text-sm leading-5 text-white/50">{runtime?.llm.api_key_configured ? `大模型已配置 · ${runtime.llm.model || '默认模型'}` : '第一次使用前，先配置大模型 API Key。'}</p>
            {runtime?.llm.api_base ? <p className="mt-1 truncate text-xs text-white/35">{runtime.llm.api_base}</p> : null}
            <Button className="mt-4 w-full" onClick={() => setConfigOpen(true)}>{runtime?.llm.api_key_configured ? '查看 / 修改配置' : '配置 AI'}</Button>
          </div>
        </div>
        <div className="glass mb-8 space-y-4 rounded-3xl p-4">
          <div className="flex gap-3">
            <Input value={name} onChange={(event) => setName(event.target.value)} />
            <Button onClick={create}>空白项目</Button>
          </div>
          <Textarea className="min-h-36" value={script} onChange={(event) => setScript(event.target.value)} placeholder="也可以直接粘贴文章、口播稿或资料池，AI 会先整理信息池 / 开发计划 / 口播 step / HTML 视觉方向，进入人工审核后再生成分镜..." />
          <input ref={fileRef} className="hidden" type="file" accept=".txt,.md,text/plain" onChange={(event) => {
            const file = event.target.files?.[0];
            if (file) void file.text().then(setScript);
          }} />
          <div className="flex gap-3">
            <Button onClick={() => fileRef.current?.click()}>上传口播稿</Button>
            <Button onClick={createFromScript} disabled={busy || !script.trim()}>{busy ? 'AI 整理中...' : 'AI 生成待审核分镜'}</Button>
          </div>
          {error ? <p className="text-sm text-red-300">{error}</p> : null}
        </div>
        <div className="grid gap-4 md:grid-cols-2">
          {projects.map((project) => (
            <button key={project.project_id} onClick={() => navigate(`/projects/${project.project_id}`)} className="glass rounded-3xl p-5 text-left transition hover:bg-white/10">
              <div className="text-lg font-black">{project.project_name}</div>
              <div className="mt-2 text-sm text-white/45">{project.scene_count} 个分镜 · {secondsLabel(project.total_duration_seconds)}</div>
            </button>
          ))}
        </div>
      </div>
      <HomeAiConfigDialog open={configOpen} onClose={() => setConfigOpen(false)} onSaved={setRuntime} />
    </div>
  );
}
