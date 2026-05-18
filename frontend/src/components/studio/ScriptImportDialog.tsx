import {useEffect, useRef, useState} from 'react';
import {getAiRuntimeSettings, type AiRuntimeSettings} from '../../api/settings';
import {createScriptDraft, importScript} from '../../api/projects';
import type {Plan} from '../../types/plan';
import {useProjectStore} from '../../store/useProjectStore';
import {usePlayerStore} from '../../store/usePlayerStore';
import {useUiStore} from '../../store/useUiStore';
import {Button} from '../ui/Button';
import {Dialog} from '../ui/Dialog';
import {Select} from '../ui/Select';
import {Switch} from '../ui/Switch';
import {Textarea} from '../ui/Textarea';

export function ScriptImportDialog({projectId, plan, open, onClose}: {projectId: string; plan: Plan; open: boolean; onClose: () => void}) {
  const [script, setScript] = useState('');
  const [useAi, setUseAi] = useState(true);
  const [model, setModel] = useState('');
  const [direction, setDirection] = useState('参考 web-design-website 演示稿模式：先给信息池，再给开发计划；每个分镜像一个 chapter，口播拆成 5-10 秒，画面按 step 逐次出现，底部栏目导航，最后一帧保留所有关键视觉元素。');
  const [busy, setBusy] = useState(false);
  const [runtime, setRuntime] = useState<AiRuntimeSettings | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const setPlan = useProjectStore((state) => state.setPlan);
  const setActiveScene = usePlayerStore((state) => state.setActiveScene);
  const setToast = useUiStore((state) => state.setToast);
  const aiModels = plan.global_settings.ai_models ?? {};
  const modelOptions = buildScriptModelOptions(runtime, aiModels);
  const defaultModelLabel = pickCompatibleModel(
    [aiModels.script_split_model, aiModels.llm_model, runtime?.llm.model, 'deepseek-v4-pro'],
    runtime?.llm.api_base,
  );

  useEffect(() => {
    if (!open) return;
    setModel('');
    getAiRuntimeSettings().then(setRuntime).catch(console.error);
  }, [open]);

  const run = async () => {
    if (!script.trim()) return;
    setBusy(true);
    try {
      const plan = useAi
        ? await createScriptDraft(projectId, script, true, true, model || null, direction, 'newsroom')
        : await importScript(projectId, script, true, false, null, direction);
      setPlan(plan);
      if (plan.scenes[0]) setActiveScene(plan.scenes[0].scene_id);
      setToast(useAi ? `已生成 ${plan.script_review_draft?.scenes.length ?? 0} 个待审核分镜` : `已拆分 ${plan.scenes.length} 个分镜`);
      onClose();
    } catch (error: any) {
      setToast(error.response?.data?.message ?? '拆分失败，请检查后端 provider 配置');
    } finally {
      setBusy(false);
    }
  };

  return (
    <Dialog open={open}>
      <div className="space-y-4">
        <div>
          <h2 className="text-2xl font-black">AI 生成演示稿分镜</h2>
          <p className="mt-2 text-sm leading-6 text-white/55">输入文章、口播稿或资料包，AI 会拆成“信息池 / 开发计划 / 口播 / HTML 视觉方向”的待审核分镜方案。审核通过后再进入逐镜生成。</p>
        </div>
        <input ref={inputRef} type="file" accept=".txt,.md,text/plain" className="hidden" onChange={(event) => {
          const file = event.target.files?.[0];
          if (!file) return;
          file.text().then(setScript).catch(console.error);
        }} />
        <div className="flex gap-2">
          <Button onClick={() => inputRef.current?.click()}>选择文稿文件</Button>
          <Button onClick={() => setScript('')}>清空</Button>
        </div>
        <Textarea className="min-h-72" value={script} onChange={(event) => setScript(event.target.value)} placeholder="粘贴文章、口播稿、资料池或 script.md 内容。AI 会参考演示稿 skill，把它拆成栏目式分镜和逐步呈现内容..." />
        <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
          <div className="flex items-center justify-between gap-4">
            <div>
              <div className="text-sm font-black">使用 AI 生成待审核演示稿方案</div>
              <p className="mt-1 text-xs leading-5 text-white/45">开启后会调用后端 OpenAI-compatible 接口，生成分镜标题、信息池、开发计划、口播段落、HTML 视觉方向和 MG 标题卡建议。</p>
            </div>
            <Switch checked={useAi} onChange={setUseAi} />
          </div>
          {useAi ? (
            <div className="mt-4 space-y-3">
              <Select value={model} onChange={(event) => setModel(event.target.value)}>
                <option value="">使用配置默认{defaultModelLabel ? `（${defaultModelLabel}）` : '（后端自动选择）'}</option>
                {modelOptions.map((option) => <option key={option.value} value={option.value}>{option.label}</option>)}
              </Select>
              <Textarea value={direction} onChange={(event) => setDirection(event.target.value)} placeholder="拆分要求：例如按章节栏目生成，每个分镜列出信息池、开发计划、口播和最后定格画面..." />
              <p className="text-xs text-white/40">模型来自 AI 总配置和当前项目偏好；DeepSeek 接口会只显示兼容模型，避免传入 gpt-4.1 这类不支持的名称。</p>
            </div>
          ) : null}
        </div>
        <div className="flex justify-end gap-2">
          <Button onClick={onClose}>取消</Button>
          <Button disabled={busy || !script.trim()} onClick={() => void run()}>{busy ? '生成中...' : useAi ? 'AI 生成待审核方案' : '本地拆分生成工程'}</Button>
        </div>
      </div>
    </Dialog>
  );
}

function buildScriptModelOptions(runtime: AiRuntimeSettings | null, aiModels: any) {
  const apiBase = runtime?.llm.api_base ?? '';
  const candidates = [
    {value: aiModels.script_split_model, label: `项目分镜切分模型：${aiModels.script_split_model}`},
    {value: aiModels.llm_model, label: `项目默认大模型：${aiModels.llm_model}`},
    {value: aiModels.html_model, label: `项目 HTML 模型：${aiModels.html_model}`},
    {value: runtime?.llm.model, label: `后端 .env 默认：${runtime?.llm.model}`},
    ...(apiBase.includes('deepseek') ? [
      {value: 'deepseek-v4-pro', label: 'DeepSeek V4 Pro'},
      {value: 'deepseek-v4-flash', label: 'DeepSeek V4 Flash'},
    ] : []),
  ];
  const seen = new Set<string>();
  return candidates.filter((candidate) => {
    const value = String(candidate.value || '').trim();
    if (!value || seen.has(value) || !isCompatibleModel(value, apiBase)) return false;
    seen.add(value);
    return true;
  }).map((candidate) => ({value: String(candidate.value), label: candidate.label}));
}

function pickCompatibleModel(candidates: unknown[], apiBase = '') {
  return String(candidates.find((candidate) => {
    const value = String(candidate || '').trim();
    return value && isCompatibleModel(value, apiBase);
  }) || '');
}

function isCompatibleModel(model: string, apiBase = '') {
  if (!apiBase.includes('deepseek')) return true;
  return model === 'deepseek-v4-pro' || model === 'deepseek-v4-flash';
}
