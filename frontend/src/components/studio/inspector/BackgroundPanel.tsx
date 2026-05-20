import type {Scene} from '../../../types/plan';
import {useProjectStore} from '../../../store/useProjectStore';
import {Button} from '../../ui/Button';
import {Input} from '../../ui/Input';
import {Select} from '../../ui/Select';
import {Textarea} from '../../ui/Textarea';
import {generateAiHtml, getHtml, renderHtml} from '../../../api/html';
import {generateImage} from '../../../api/image';
import {useUiStore} from '../../../store/useUiStore';
import {useEffect, useMemo, useState} from 'react';
import {getProviders, type ProviderStatus} from '../../../api/providers';
import {getAiRuntimeSettings, type AiRuntimeSettings} from '../../../api/settings';

type VisualTimelineItem = {
  index: number;
  label: string;
  start_seconds: number;
  end_seconds?: number | null;
  hold?: boolean;
};

type AiPromptLog = {
  kind: string;
  status: string;
  generated_at: string;
  scene_title?: string;
  model?: string | null;
  api_base?: string;
  theme?: string;
  layout?: string;
  animation?: string;
  extra_prompt?: string;
  system_prompt?: string;
  user_prompt?: string;
  fallback_reason?: string;
  rendered_html_path?: string;
};

export function BackgroundPanel({projectId, scene}: {projectId: string; scene: Scene}) {
  const patchScene = useProjectStore((state) => state.patchScene);
  const plan = useProjectStore((state) => state.plan);
  const saveNow = useProjectStore((state) => state.saveNow);
  const load = useProjectStore((state) => state.load);
  const setToast = useUiStore((state) => state.setToast);
  const image = scene.background.image;
  const html = scene.background.html;
  const resolution = plan?.global_settings.resolution;
  const resolutionLabel = resolution ? `${resolution.width} × ${resolution.height}` : '导出分辨率';
  const [providers, setProviders] = useState<ProviderStatus[]>([]);
  const [runtime, setRuntime] = useState<AiRuntimeSettings | null>(null);
  const [aiTheme, setAiTheme] = useState(html?.design?.html_ppt_theme ?? 'xiaohongshu-white');
  const [aiLayout, setAiLayout] = useState(html?.design?.html_ppt_layout ?? 'web-chapter');
  const [aiAnimation, setAiAnimation] = useState(html?.design?.html_ppt_animation ?? 'fade-up');
  const [aiPrompt, setAiPrompt] = useState(html?.design?.ai_extra_prompt ?? '');
  const [aiModel, setAiModel] = useState(html?.design?.ai_model ?? '');
  const [imageModel, setImageModel] = useState('');
  const [aiBusy, setAiBusy] = useState(false);
  const [timelineDraft, setTimelineDraft] = useState<VisualTimelineItem[]>([]);
  const [timelineBusy, setTimelineBusy] = useState(false);
  const [promptLogOpen, setPromptLogOpen] = useState(true);
  const aiModels = plan?.global_settings.ai_models ?? {};
  useEffect(() => {
    getProviders().then(setProviders).catch(console.error);
    getAiRuntimeSettings().then(setRuntime).catch(console.error);
  }, []);
  useEffect(() => {
    const refresh = () => {
      getProviders().then(setProviders).catch(console.error);
      getAiRuntimeSettings().then(setRuntime).catch(console.error);
    };
    window.addEventListener('ai-settings-saved', refresh);
    return () => window.removeEventListener('ai-settings-saved', refresh);
  }, []);
  useEffect(() => {
    setAiTheme(html?.design?.html_ppt_theme ?? 'xiaohongshu-white');
    setAiLayout(html?.design?.html_ppt_layout ?? html?.layout ?? 'web-chapter');
    setAiAnimation(html?.design?.html_ppt_animation ?? 'fade-up');
    setAiPrompt(html?.design?.ai_extra_prompt ?? '');
    setAiModel(pickCompatibleModel([html?.design?.ai_model, aiModels.html_model, aiModels.llm_model], runtime?.llm.api_base));
  }, [scene.scene_id, html?.design?.ai_extra_prompt, html?.design?.ai_model, html?.design?.html_ppt_animation, html?.design?.html_ppt_layout, html?.design?.html_ppt_theme, html?.layout, aiModels.html_model, aiModels.llm_model, runtime?.llm.api_base]);
  useEffect(() => {
    setImageModel(image?.generation_meta?.model ?? aiModels.image_model ?? '');
  }, [scene.scene_id, image?.generation_meta?.model, aiModels.image_model]);
  useEffect(() => {
    setTimelineDraft(normalizeVisualTimeline(html?.design?.visual_timeline));
  }, [scene.scene_id, html?.design?.visual_timeline]);
  const aiProvider = useMemo(() => providers.find((item) => item.kind === 'html-ai'), [providers]);
  const themes = aiProvider?.themes ?? ['xiaohongshu-white', 'editorial-serif', 'tokyo-night', 'blueprint', 'magazine-bold'];
  const layouts = aiProvider?.layouts ?? ['web-chapter', 'cover', 'bullets', 'timeline', 'comparison', 'three-column', 'cta'];
  const animations = aiProvider?.animations ?? ['fade-up', 'fade-left', 'zoom-pop', 'none'];
  const aiAvailable = aiProvider?.available ?? false;
  const promptLogs = useMemo(() => normalizePromptLogs(html?.design?.ai_prompt_logs), [html?.design?.ai_prompt_logs]);
  const htmlModelOptions = useMemo(() => buildModelOptions(runtime, aiModels, html?.design?.ai_model), [runtime, aiModels, html?.design?.ai_model]);
  const localTemplates = useMemo(() => {
    const names = providers.filter((item) => item.kind === 'html').map((item) => item.name).filter((name) => name !== 'image_bg');
    return names.length ? names : ['web-chapter', 'cover', 'bullets', 'timeline', 'comparison', 'three-column', 'cta'];
  }, [providers]);
  const selectedLocalTemplate = html?.layout ?? 'cover';
  return (
    <div className="space-y-5">
      <div>
        <label className="mb-2 block text-xs text-white/45">背景类型</label>
        <Select value={scene.background.type} onChange={(event) => patchScene(scene.scene_id, (draft) => { draft.background.type = event.target.value; })}>
          <option value="html">HTML 模板</option>
          <option value="image">图片背景</option>
        </Select>
      </div>
      {scene.background.type === 'html' ? (
        <div className="space-y-3">
          <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-3">
            <div className="mb-2 text-sm font-black">本地预设模板（不调用 AI）</div>
            <p className="mb-3 text-xs leading-5 text-white/45">用于快速套一个固定 HTML 画面。它只根据当前分镜标题、口播、MG 和字幕时间轴渲染，不会让大模型重新设计。当前项目公用 CSS：{visualStyleLabel(plan?.global_settings.theme)}</p>
            <Select value={selectedLocalTemplate} onChange={(event) => patchScene(scene.scene_id, (draft) => { if (draft.background.html) draft.background.html.layout = event.target.value; })}>
              {localTemplates.map((item) => <option key={item} value={item}>{templateLabel(item)}</option>)}
            </Select>
            <p className="mt-2 text-xs leading-5 text-white/35">{templateDescription(selectedLocalTemplate)}</p>
          </div>
          <Button onClick={() => saveNow().then(() => renderHtml(projectId, scene.scene_id, {layout: selectedLocalTemplate})).then((result) => {
            notifyHtmlUpdated(projectId, scene.scene_id, result.html);
            return load(projectId);
          }).then(() => setToast('本地模板已应用'))}>应用本地模板</Button>
          <div className="rounded-2xl border border-white/10 bg-white/5 p-3">
            <div className="mb-1 text-sm font-black">AI 生成 HTML（html-ppt skill）</div>
            <p className="mb-3 text-xs leading-5 text-white/45">下面是发给大模型的“设计约束”：画布会明确指定为 {resolutionLabel}，主题决定视觉风格，布局决定信息组织，动画决定内容如何按口播节奏出现。</p>
            <div className="space-y-3">
              <div>
                <label className="mb-2 block text-xs font-bold text-white/55">AI 主题风格</label>
              <Select value={aiTheme} onChange={(event) => setAiTheme(event.target.value)}>
                  {themes.map((item) => <option key={item} value={item}>{themeLabel(item)}</option>)}
              </Select>
                <p className="mt-2 text-xs leading-5 text-white/35">{themeDescription(aiTheme)}</p>
              </div>
              <div>
                <label className="mb-2 block text-xs font-bold text-white/55">AI 布局类型</label>
              <Select value={aiLayout} onChange={(event) => setAiLayout(event.target.value)}>
                  {layouts.map((item) => <option key={item} value={item}>{templateLabel(item)}</option>)}
              </Select>
                <p className="mt-2 text-xs leading-5 text-white/35">{aiLayoutDescription(aiLayout)}</p>
              </div>
              <div>
                <label className="mb-2 block text-xs font-bold text-white/55">AI 动画类型</label>
              <Select value={aiAnimation} onChange={(event) => setAiAnimation(event.target.value)}>
                  {animations.map((item) => <option key={item} value={item}>{animationLabel(item)}</option>)}
              </Select>
                <p className="mt-2 text-xs leading-5 text-white/35">{animationDescription(aiAnimation)}</p>
              </div>
              <div>
                <label className="mb-2 block text-xs font-bold text-white/55">AI 生成模型</label>
              <Select value={aiModel} onChange={(event) => setAiModel(event.target.value)}>
                <option value="">使用 AI 配置默认{runtime?.llm.model ? `（${runtime.llm.model}）` : ''}</option>
                {htmlModelOptions.map((option) => <option key={option.value} value={option.value}>{option.label}</option>)}
              </Select>
              </div>
              <Textarea
                value={aiPrompt}
                onChange={(event) => {
                  const value = event.target.value;
                  setAiPrompt(value);
                  patchScene(scene.scene_id, (draft) => {
                    if (draft.background.html) draft.background.html.design.ai_extra_prompt = value;
                  });
                }}
                placeholder="把这里当成视觉 brief：写事实、视觉目标、想要的图表/领域地图/对比/流程。尽量不要写死“圆形图标 + bullet 列表”；如果要多组柱状图，可以写：用 3 组柱状图分别展示工业机器人、服务机器人、专利占比，按口播节奏逐个点亮，留出底部字幕安全区..."
              />
              <p className="text-xs leading-5 text-white/35">会自动提醒 AI：最终导出画面是 {resolutionLabel}，预览只是等比缩放；额外要求会被当作内容素材和视觉意图，不鼓励生成普通 bullet 胶囊列表或 emoji 图标。</p>
              <Button
                disabled={aiBusy || !aiAvailable}
                onClick={() => {
                  const finalPrompt = normalizeAiVisualBrief(aiPrompt);
                  setAiPrompt(finalPrompt);
                  patchScene(scene.scene_id, (draft) => {
                    if (draft.background.html) draft.background.html.design.ai_extra_prompt = finalPrompt;
                  });
                  setAiBusy(true);
                  saveNow()
                    .then(() => generateAiHtml(projectId, scene.scene_id, {theme: aiTheme, layout: aiLayout, animation: aiAnimation, extra_prompt: finalPrompt, model: aiModel || null}))
                    .then((result) => {
                      notifyHtmlUpdated(projectId, scene.scene_id, result.html);
                      setToast(result.fallback ? `AI HTML 生成失败，已生成章节兜底模板：${result.message}` : 'AI HTML 已生成，预览已刷新');
                    })
                    .then(() => load(projectId))
                    .catch((error) => setToast(error.response?.data?.message ?? 'AI HTML 生成失败'))
                    .finally(() => setAiBusy(false));
                }}
              >
                {aiBusy ? 'AI 生成中...' : aiAvailable ? 'AI 生成 HTML' : '未配置 AI_HTML_API_KEY'}
              </Button>
            </div>
          </div>
          <VisualTimelineEditor
            projectId={projectId}
            scene={scene}
            timeline={timelineDraft}
            busy={timelineBusy}
            onBusy={setTimelineBusy}
            onChange={setTimelineDraft}
            onPatch={(items) => patchScene(scene.scene_id, (draft) => {
              if (draft.background.html) draft.background.html.design.visual_timeline = items;
            })}
            onSave={(items) => {
              patchScene(scene.scene_id, (draft) => {
                if (draft.background.html) draft.background.html.design.visual_timeline = items;
              });
              return saveNow().then(() => setToast('画面元素时间轴已保存'));
            }}
          />
        </div>
      ) : (
        <div className="space-y-3">
          <Select value={image?.provider ?? 'gemini-banana'} onChange={(event) => patchScene(scene.scene_id, (draft) => { if (draft.background.image) draft.background.image.provider = event.target.value; })}>
            <option value="gemini-banana">Gemini Nano Banana</option>
            <option value="bailian-wanx">阿里百炼万相</option>
            <option value="stable-diffusion">Stable Diffusion</option>
          </Select>
          <Input value={imageModel} onChange={(event) => setImageModel(event.target.value)} placeholder="生图模型，留空则用 AI 配置 / .env 默认" />
          <Textarea value={image?.prompt ?? ''} placeholder="描述画面，例如：真实纪录片质感，外卖员在楼道里看手机订单..." onChange={(event) => patchScene(scene.scene_id, (draft) => { if (draft.background.image) draft.background.image.prompt = event.target.value; })} />
          <Button onClick={() => saveNow().then(() => generateImage(projectId, scene.scene_id, {provider: image?.provider, prompt: image?.prompt, model: imageModel || null})).then(() => load(projectId)).then(() => setToast('图片已生成')).catch((error) => setToast(error.response?.data?.message ?? '图片生成失败'))}>生成图片</Button>
        </div>
      )}
      <PromptLogPanel logs={promptLogs} open={promptLogOpen} onToggle={() => setPromptLogOpen((value) => !value)} />
    </div>
  );
}

function notifyHtmlUpdated(projectId: string, sceneId: string, html: string) {
  window.dispatchEvent(new CustomEvent('studio-html-updated', {
    detail: {
      projectId,
      sceneId,
      html,
      revision: Date.now(),
    },
  }));
}

function VisualTimelineEditor({
  projectId,
  scene,
  timeline,
  busy,
  onBusy,
  onChange,
  onPatch,
  onSave,
}: {
  projectId: string;
  scene: Scene;
  timeline: VisualTimelineItem[];
  busy: boolean;
  onBusy: (busy: boolean) => void;
  onChange: (items: VisualTimelineItem[]) => void;
  onPatch: (items: VisualTimelineItem[]) => void;
  onSave: (items: VisualTimelineItem[]) => Promise<void>;
}) {
  const duration = Number(scene.scene_duration_seconds || scene.audio.duration_seconds || 3);
  const loadElements = async () => {
    onBusy(true);
    try {
      const result = await getHtml(projectId, scene.scene_id);
      const extracted = extractVisualTimeline(result.html || '');
      const merged = mergeVisualTimeline(extracted, timeline);
      onChange(merged);
      onPatch(merged);
    } finally {
      onBusy(false);
    }
  };
  const redistribute = () => {
    const source = timeline.length ? timeline : [];
    const next = distributeVisualTimeline(source, scene);
    onChange(next);
    onPatch(next);
  };
  const updateItem = (index: number, updater: (item: VisualTimelineItem) => VisualTimelineItem) => {
    const next = timeline.map((item, itemIndex) => itemIndex === index ? updater(item) : item);
    onChange(next);
    onPatch(next);
  };
  return (
    <div className="rounded-2xl border border-white/10 bg-white/[0.04] p-3">
      <div className="flex items-start justify-between gap-3">
        <div>
          <div className="text-sm font-black">画面元素时间轴</div>
          <p className="mt-1 text-xs leading-5 text-white/42">读取 HTML 里的 data-step-start 元素。改口播或配音后，可重新分配出现时间，也可以逐项微调。预览和导出都会优先使用这里。</p>
        </div>
        <div className="shrink-0 text-xs text-white/40">{timeline.length} 个元素</div>
      </div>
      <div className="mt-3 flex flex-wrap gap-2">
        <Button disabled={busy} onClick={() => void loadElements()}>{busy ? '读取中...' : '读取 HTML 元素'}</Button>
        <Button disabled={!timeline.length} onClick={redistribute}>按当前口播重新分配</Button>
        <Button disabled={!timeline.length} onClick={() => void onSave(timeline)}>保存时间轴</Button>
      </div>
      {timeline.length ? (
        <div className="mt-3 max-h-80 space-y-2 overflow-y-auto pr-1">
          {timeline.map((item, index) => (
            <div key={`${item.index}-${index}`} className="rounded-xl border border-white/10 bg-black/20 p-2">
              <div className="mb-2 flex items-center justify-between gap-2 text-xs">
                <span className="font-bold text-white/70">#{index + 1} {item.label}</span>
                <span className="text-white/35">/{formatSeconds(duration)}</span>
              </div>
              <div className="grid grid-cols-[1fr_86px_86px] gap-2">
                <Input
                  value={item.label}
                  onChange={(event) => updateItem(index, (current) => ({...current, label: event.target.value}))}
                  placeholder="元素标签"
                />
                <Input
                  type="number"
                  min="0"
                  max={duration}
                  step="0.1"
                  value={String(item.start_seconds)}
                  onChange={(event) => updateItem(index, (current) => ({...current, start_seconds: clampTime(event.target.value, duration)}))}
                />
                <Input
                  type="number"
                  min="0"
                  max={duration}
                  step="0.1"
                  disabled={item.hold !== false}
                  value={item.hold === false && item.end_seconds !== null && item.end_seconds !== undefined ? String(item.end_seconds) : ''}
                  onChange={(event) => updateItem(index, (current) => ({...current, end_seconds: clampTime(event.target.value, duration)}))}
                  placeholder="结束"
                />
              </div>
              <label className="mt-2 flex items-center gap-2 text-xs text-white/45">
                <input
                  type="checkbox"
                  checked={item.hold !== false}
                  onChange={(event) => updateItem(index, (current) => ({...current, hold: event.target.checked, end_seconds: event.target.checked ? null : Math.min(duration, current.start_seconds + 2)}))}
                />
                出现后保持到最后定格
              </label>
            </div>
          ))}
        </div>
      ) : (
        <p className="mt-3 rounded-xl border border-dashed border-white/10 p-3 text-xs leading-5 text-white/35">还没有读取到画面元素。先生成或应用 HTML，然后点击“读取 HTML 元素”。</p>
      )}
    </div>
  );
}

function PromptLogPanel({logs, open, onToggle}: {logs: AiPromptLog[]; open: boolean; onToggle: () => void}) {
  return (
    <div className="rounded-2xl border border-white/10 bg-white/[0.04] p-3">
      <button type="button" className="flex w-full items-center justify-between gap-3 text-left" onClick={onToggle}>
        <div>
          <div className="text-sm font-black">AI 提示词日志</div>
          <p className="mt-1 text-xs leading-5 text-white/40">每次点击“AI 生成 HTML”都会记录实际发送给大模型的 system / user prompt，方便复盘画面为什么这么生成。</p>
        </div>
        <div className="shrink-0 text-xs font-bold text-white/45">{logs.length} 条 · {open ? '收起' : '展开'}</div>
      </button>
      {open ? (
        logs.length ? (
          <div className="mt-3 max-h-96 space-y-2 overflow-y-auto pr-1">
            {logs.map((log, index) => (
              <details key={`${log.generated_at}-${index}`} className="group rounded-xl border border-white/10 bg-black/20 p-3">
                <summary className="cursor-pointer list-none">
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <div className="text-xs font-black text-white/75">#{logs.length - index} {log.status === 'fallback' ? '兜底生成' : 'AI 生成'} · {formatLogTime(log.generated_at)}</div>
                      <p className="mt-1 line-clamp-2 text-xs leading-5 text-white/40">{log.extra_prompt || log.user_prompt || '未记录额外要求'}</p>
                    </div>
                    <span className="rounded-full border border-white/10 px-2 py-1 text-[11px] text-white/40">{log.model || '默认模型'}</span>
                  </div>
                </summary>
                <div className="mt-3 space-y-3 border-t border-white/10 pt-3">
                  <LogMeta label="模型" value={log.model || '默认模型'} />
                  <LogMeta label="主题 / 布局 / 动画" value={[log.theme, log.layout, log.animation].filter(Boolean).join(' / ') || '-'} />
                  {log.fallback_reason ? <LogMeta label="兜底原因" value={log.fallback_reason} /> : null}
                  <PromptBlock title="额外要求" value={log.extra_prompt || ''} />
                  <PromptBlock title="System Prompt" value={log.system_prompt || ''} />
                  <PromptBlock title="User Prompt" value={log.user_prompt || ''} />
                </div>
              </details>
            ))}
          </div>
        ) : (
          <p className="mt-3 rounded-xl border border-dashed border-white/10 p-3 text-xs leading-5 text-white/35">还没有 AI HTML 生成记录。生成一次后，这里会出现可展开的提示词详情。</p>
        )
      ) : null}
    </div>
  );
}

function LogMeta({label, value}: {label: string; value: string}) {
  return (
    <div className="grid grid-cols-[92px_1fr] gap-2 text-xs leading-5">
      <span className="text-white/35">{label}</span>
      <span className="break-words text-white/62">{value}</span>
    </div>
  );
}

function PromptBlock({title, value}: {title: string; value: string}) {
  return (
    <div>
      <div className="mb-1 text-xs font-black text-white/50">{title}</div>
      <pre className="max-h-72 whitespace-pre-wrap break-words rounded-xl border border-white/10 bg-black/30 p-3 text-[11px] leading-5 text-white/55">{value || '空'}</pre>
    </div>
  );
}

function normalizePromptLogs(value: unknown): AiPromptLog[] {
  if (!Array.isArray(value)) return [];
  return value
    .filter((item): item is Record<string, unknown> => Boolean(item) && typeof item === 'object')
    .map((item) => ({
      kind: String(item.kind || 'ai-html'),
      status: String(item.status || 'success'),
      generated_at: String(item.generated_at || ''),
      scene_title: optionalString(item.scene_title),
      model: optionalString(item.model),
      api_base: optionalString(item.api_base),
      theme: optionalString(item.theme),
      layout: optionalString(item.layout),
      animation: optionalString(item.animation),
      extra_prompt: optionalString(item.extra_prompt),
      system_prompt: optionalString(item.system_prompt),
      user_prompt: optionalString(item.user_prompt),
      fallback_reason: optionalString(item.fallback_reason),
      rendered_html_path: optionalString(item.rendered_html_path),
    }));
}

function optionalString(value: unknown) {
  return value === null || value === undefined ? undefined : String(value);
}

function formatLogTime(value: string) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return '刚刚';
  return date.toLocaleString('zh-CN', {month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit'});
}

function normalizeVisualTimeline(value: unknown): VisualTimelineItem[] {
  if (!Array.isArray(value)) return [];
  return value.map((item: any, index) => ({
    index: Number.isFinite(Number(item?.index)) ? Number(item.index) : index,
    label: String(item?.label || `元素 ${index + 1}`),
    start_seconds: Number.isFinite(Number(item?.start_seconds)) ? Number(item.start_seconds) : 0,
    end_seconds: item?.end_seconds === null || item?.end_seconds === undefined || item?.end_seconds === '' ? null : Number(item.end_seconds),
    hold: item?.hold !== false,
  }));
}

function extractVisualTimeline(rawHtml: string): VisualTimelineItem[] {
  if (!rawHtml.trim()) return [];
  const doc = new DOMParser().parseFromString(rawHtml, 'text/html');
  return Array.from(doc.querySelectorAll<HTMLElement>('.step-fragment,[data-step-start]'))
    .filter((node) => !node.matches('.mg-overlay,.subtitle-line'))
    .map((node, index) => ({
      index,
      label: elementLabel(node, index),
      start_seconds: roundTime(Number(node.dataset.stepStart || node.dataset.start || index * 2)),
      end_seconds: node.dataset.stepEnd || node.dataset.end ? roundTime(Number(node.dataset.stepEnd || node.dataset.end)) : null,
      hold: !(node.dataset.stepEnd || node.dataset.end),
    }));
}

function mergeVisualTimeline(extracted: VisualTimelineItem[], saved: VisualTimelineItem[]) {
  if (!saved.length) return extracted;
  return extracted.map((item, index) => ({...item, ...(saved[index] ?? {})}));
}

function distributeVisualTimeline(items: VisualTimelineItem[], scene: Scene) {
  const duration = Number(scene.scene_duration_seconds || scene.audio.duration_seconds || 3);
  const fallback = items.length ? items : Array.from({length: Math.max(1, scene.narration_segments.length || 3)}, (_, index) => ({index, label: `元素 ${index + 1}`, start_seconds: 0, end_seconds: null, hold: true}));
  const starts = scene.narration_segments.map((segment) => Number(segment.start_seconds ?? 0)).filter((value) => Number.isFinite(value));
  return fallback.map((item, index) => {
    const mapped = starts.length > 1
      ? starts[Math.min(starts.length - 1, Math.round(index * (starts.length - 1) / Math.max(fallback.length - 1, 1)))]
      : (index * Math.max(duration - 0.4, 0) / Math.max(fallback.length - 1, 1));
    return {...item, index, start_seconds: roundTime(mapped), end_seconds: null, hold: true};
  });
}

function elementLabel(node: HTMLElement, index: number) {
  const explicit = node.getAttribute('aria-label') || node.dataset.label || node.id || '';
  const text = (explicit || node.textContent || '').replace(/\s+/g, ' ').trim();
  return text ? text.slice(0, 28) : `元素 ${index + 1}`;
}

function clampTime(value: string, duration: number) {
  const parsed = Number(value);
  if (!Number.isFinite(parsed)) return 0;
  return roundTime(Math.min(Math.max(parsed, 0), Math.max(duration, 0)));
}

function roundTime(value: number) {
  return Number((Number.isFinite(value) ? value : 0).toFixed(2));
}

function formatSeconds(value: number) {
  return `${roundTime(value)}s`;
}

function buildModelOptions(runtime: AiRuntimeSettings | null, aiModels: any, sceneModel?: string) {
  const apiBase = runtime?.llm.api_base ?? '';
  const candidates = [
    {value: aiModels.html_model, label: `项目 HTML 模型：${aiModels.html_model}`},
    {value: aiModels.llm_model, label: `项目默认大模型：${aiModels.llm_model}`},
    {value: runtime?.llm.model, label: `后端 .env 默认：${runtime?.llm.model}`},
    {value: sceneModel, label: `当前分镜上次使用：${sceneModel}`},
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

function normalizeAiVisualBrief(prompt: string) {
  const text = String(prompt || '').trim();
  const guard = [
    '视觉转译质量要求：',
    '- 把额外要求当作内容素材和视觉意图，不要照字面生成普通 bullet 胶囊列表。',
    '- 如果要求里出现“图标 / bullet / 列表”，请转译为领域地图、证据卡矩阵、流程机器、环形系统、政策杠杆板或对比结构。',
    '- 禁止使用 emoji 图标；需要图标感时使用 CSS/SVG 线框节点、编号、短标签、连接线和几何形。',
    '- 标题、核心图表和最终定格必须有清晰层级，遵循项目公共 CSS 和当前主题配色。',
  ].join('\n');
  if (!text) return guard;
  if (text.includes('视觉转译质量要求')) return text;
  return `${text}\n\n${guard}`;
}

function templateLabel(value: string) {
  return ({
    'web-chapter': 'web-chapter · 章节叙事',
    cover: 'cover · 封面主视觉',
    bullets: 'bullets · 要点卡片',
    timeline: 'timeline · 时间线',
    comparison: 'comparison · 对比结构',
    'three-column': 'three-column · 三栏信息',
    cta: 'cta · 结尾号召',
    'kpi-grid': 'kpi-grid · 数据指标网格',
    'big-quote': 'big-quote · 大引用',
    'image-hero': 'image-hero · 图片主视觉',
    process: 'process · 流程步骤',
  } as Record<string, string>)[value] ?? value;
}

function templateDescription(value: string) {
  return ({
    'web-chapter': '适合正文分镜：按口播节拍逐步点亮节点、卡片和章节信息。',
    cover: '适合开场或转场：大标题、短摘要、少量视觉元素。',
    bullets: '适合解释型片段：把口播拆成要点卡片。',
    timeline: '适合过程、历史、发展节奏：按时间或步骤推进。',
    comparison: '适合前后对比、两种方案、问题与解决。',
    'three-column': '适合三组并列信息：原因、证据、结果等。',
    cta: '适合结尾：强调一句话结论或行动提示。',
  } as Record<string, string>)[value] ?? '这个模板会作为固定 HTML 结构直接渲染当前分镜。';
}

function themeLabel(value: string) {
  return ({
    'xiaohongshu-white': 'xiaohongshu-white · 小红书白底',
    'minimal-white': 'minimal-white · 极简白',
    'editorial-serif': 'editorial-serif · 杂志衬线',
    'soft-pastel': 'soft-pastel · 柔和粉彩',
    'sharp-mono': 'sharp-mono · 锐利等宽',
    'tokyo-night': 'tokyo-night · 东京夜色',
    blueprint: 'blueprint · 蓝图工程',
    'magazine-bold': 'magazine-bold · 大字报杂志',
    'cyberpunk-neon': 'cyberpunk-neon · 霓虹科技',
    'y2k-chrome': 'y2k-chrome · 银色未来感',
    'corporate-clean': 'corporate-clean · 商务干净',
    'pitch-deck-vc': 'pitch-deck-vc · 路演风',
  } as Record<string, string>)[value] ?? value;
}

function themeDescription(value: string) {
  if (value.includes('night') || value.includes('cyberpunk')) return '偏暗色、科技感强，适合行业趋势、产品发布、未来感表达。';
  if (value.includes('editorial') || value.includes('magazine')) return '偏杂志排版，适合观点型、报告型、知识视频。';
  if (value.includes('corporate') || value.includes('pitch')) return '偏商务路演，适合数据、结论、投资/行业分析。';
  if (value.includes('chrome') || value.includes('blueprint')) return '偏结构和工业感，适合科技、制造、机器人等主题。';
  return '偏清爽内容表达，适合通用短视频分镜和小红书图文式画面。';
}

function aiLayoutDescription(value: string) {
  return ({
    'web-chapter': '推荐默认：把一个分镜当作一个章节，按口播节奏出现视觉元素。',
    cover: '让 AI 生成封面/转场型画面，信息少、标题强。',
    bullets: '让 AI 生成多张要点卡，适合解释概念或列举原因。',
    timeline: '让 AI 按时间线或推进顺序组织内容。',
    comparison: '让 AI 做左右/前后/问题解决的对比画面。',
    'three-column': '让 AI 做三栏并列结构，适合三类信息。',
    cta: '让 AI 做结尾收束画面。',
    'kpi-grid': '让 AI 强化数字指标、KPI 卡片、图表网格。',
    'big-quote': '让 AI 强化一句核心观点或金句。',
    'image-hero': '让 AI 预留大图主视觉区域。',
    process: '让 AI 生成流程、阶段、步骤关系图。',
  } as Record<string, string>)[value] ?? '这个值会作为布局约束发给大模型，不等同于上面的本地固定模板。';
}

function animationLabel(value: string) {
  return ({
    'fade-up': 'fade-up · 向上淡入',
    'fade-left': 'fade-left · 从左进入',
    'fade-right': 'fade-right · 从右进入',
    'zoom-pop': 'zoom-pop · 缩放弹出',
    'stagger-list': 'stagger-list · 列表错峰',
    none: 'none · 无额外动效',
  } as Record<string, string>)[value] ?? value;
}

function animationDescription(value: string) {
  return ({
    'fade-up': '稳妥通用，适合卡片、柱状图、节点随口播逐个出现。',
    'fade-left': '适合横向流程、从左到右推进的信息。',
    'fade-right': '适合反向对比、右侧证据卡进入。',
    'zoom-pop': '适合强调关键数字、结论或小结卡片。',
    'stagger-list': '适合多条 bullet、证据列表、指标网格逐项出现。',
    none: '只保留时间状态切换，不让 AI 添加明显入场动画。',
  } as Record<string, string>)[value] ?? '动画类型会影响 AI 生成的 CSS 过渡方式和元素出现节奏。';
}

function visualStyleLabel(value?: string) {
  return ({
    'paper-red': '纸质背景 × 红色字体',
    'ink-gold': '深墨背景 × 金色强调',
    blueprint: '蓝图工程 × 科技线框',
    'clean-white': '干净白底 × 蓝色数据',
  } as Record<string, string>)[value || 'paper-red'] ?? '纸质背景 × 红色字体';
}
