import {useEffect, useState} from 'react';
import type {Scene} from '../../types/plan';
import {renderHtml} from '../../api/html';
import {draftSceneAi, type SceneAiDraft} from '../../api/scenes';
import {useProjectStore} from '../../store/useProjectStore';
import {useUiStore} from '../../store/useUiStore';
import {Button} from '../ui/Button';
import {Dialog} from '../ui/Dialog';
import {Textarea} from '../ui/Textarea';

const SUPPORTED_LAYOUTS = new Set(['web-chapter', 'cover', 'bullets', 'timeline', 'comparison', 'three-column', 'cta']);

export function SceneAiDraftDialog({projectId, scene, open, onClose}: {projectId: string; scene: Scene | null; open: boolean; onClose: () => void}) {
  const [narrationText, setNarrationText] = useState('');
  const [sceneContent, setSceneContent] = useState('');
  const [draft, setDraft] = useState<SceneAiDraft | null>(null);
  const [busy, setBusy] = useState(false);
  const patchScene = useProjectStore((state) => state.patchScene);
  const saveNow = useProjectStore((state) => state.saveNow);
  const load = useProjectStore((state) => state.load);
  const setToast = useUiStore((state) => state.setToast);

  useEffect(() => {
    if (!open || !scene) return;
    setNarrationText('');
    setSceneContent([scene.scene_kicker, scene.scene_title, scene.scene_summary, scene.narration_text].filter(Boolean).join('\n'));
    setDraft(null);
  }, [open, scene]);

  const generate = async () => {
    if (!scene || !sceneContent.trim()) return;
    setBusy(true);
    try {
      const result = await draftSceneAi(projectId, scene.scene_id, {
        scene_content: sceneContent,
        narration_text: narrationText,
      });
      setDraft(result);
      setToast('AI 已整理当前分镜草案，请审核后回填');
    } catch (error: any) {
      setToast(error.response?.data?.message ?? 'AI 整理分镜失败');
    } finally {
      setBusy(false);
    }
  };

  const apply = async () => {
    if (!scene || !draft) return;
    const layout = normalizeLayout(draft.html_layout);
    patchScene(scene.scene_id, (target) => applyDraftToScene(target, draft, sceneContent));
    await saveNow();
    await renderHtml(projectId, scene.scene_id, {layout});
    await load(projectId);
    setToast('当前分镜已回填并刷新预览，旧音频已清空，请重新生成配音');
    onClose();
  };

  return (
    <Dialog open={open}>
      <div className="max-h-[82vh] space-y-4 overflow-y-auto">
        <div>
          <h2 className="text-2xl font-black">AI 整理当前分镜</h2>
          <p className="mt-2 text-sm leading-6 text-white/55">适合只优化一个分镜：可选填口播文案，分镜内容必填。AI 会整理标题、口播、信息池、开发计划、HTML 视觉方向、推荐模板和 MG 标题卡。</p>
        </div>

        <div>
          <label className="mb-2 block text-xs font-bold text-white/55">口播文案（可留空）</label>
          <Textarea
            className="min-h-24"
            value={narrationText}
            onChange={(event) => setNarrationText(event.target.value)}
            placeholder="如果填写，AI 会严格使用这段口播，只按它拆字幕/step；不填写则由 AI 根据分镜内容整理口播。"
          />
        </div>
        <div>
          <label className="mb-2 block text-xs font-bold text-white/55">分镜内容（必填）</label>
          <Textarea
            className="min-h-40"
            value={sceneContent}
            onChange={(event) => setSceneContent(event.target.value)}
            placeholder="写这一镜要表达的事实、数据、画面要求、希望出现的图表/对比/时间线/卡片等。"
          />
        </div>

        <Button disabled={busy || !sceneContent.trim()} onClick={() => void generate()}>{busy ? 'AI 整理中...' : '生成当前分镜草案'}</Button>

        {draft ? (
          <div className="space-y-3 rounded-2xl border border-white/10 bg-white/5 p-4">
            <div>
              <div className="text-xs font-black uppercase tracking-[0.2em] text-[var(--accent)]">AI Draft</div>
              <h3 className="mt-2 text-lg font-black">{draft.title || '未命名分镜'}</h3>
              <p className="mt-1 text-sm text-white/55">{draft.summary}</p>
            </div>
            <PreviewBlock title="口播" items={[draft.narration_text || '']} />
            <PreviewBlock title="原始素材" items={[draft.source_material || sceneContent]} />
            <PreviewBlock title="信息池" items={draft.information_pool ?? []} />
            <PreviewBlock title="开发计划" items={draft.presentation_plan ?? []} />
            <PreviewBlock title={`推荐 HTML：${normalizeLayout(draft.html_layout)}`} items={[draft.html_direction || '']} />
            <PreviewBlock title="MG 标题卡" items={[draft.mg_title, draft.mg_body].filter(Boolean) as string[]} />
            <div className="flex justify-end gap-2">
              <Button onClick={() => setDraft(null)}>重新编辑</Button>
              <Button onClick={() => void apply()}>确认并回填当前分镜</Button>
            </div>
          </div>
        ) : null}

        <div className="flex justify-end">
          <Button onClick={onClose}>关闭</Button>
        </div>
      </div>
    </Dialog>
  );
}

function PreviewBlock({title, items}: {title: string; items: string[]}) {
  const cleaned = items.map((item) => String(item || '').trim()).filter(Boolean);
  if (!cleaned.length) return null;
  return (
    <div>
      <div className="mb-1 text-xs font-bold text-white/45">{title}</div>
      <div className="space-y-1 text-sm leading-6 text-white/72">
        {cleaned.map((item, index) => <p key={`${title}-${index}`}>{item}</p>)}
      </div>
    </div>
  );
}

function applyDraftToScene(scene: Scene, draft: SceneAiDraft, sourceContent: string) {
  const narration = String(draft.narration_text || scene.narration_text || '').trim();
  const duration = estimateDuration(draft.target_duration_seconds, narration);
  const segments = buildSegments(draft.segments, narration, duration);
  const layout = normalizeLayout(draft.html_layout);
  scene.scene_title = String(draft.title || scene.scene_title).trim();
  scene.scene_kicker = String(draft.kicker || scene.scene_kicker || '').trim();
  scene.scene_summary = String(draft.summary || scene.scene_summary || narration.slice(0, 80)).trim();
  scene.narration_text = narration;
  scene.narration_segments = segments;
  scene.scene_duration_seconds = duration;
  scene.audio = {asset_path: null, duration_seconds: null, word_timestamps: [], generated_at: null, tts_signature: null};
  scene.subtitle_config = {...scene.subtitle_config, enabled: true, mode: 'word'};
  scene.background = {
    ...scene.background,
    type: 'html',
    html: {
      ...(scene.background.html ?? {layout: 'web-chapter', design: {}}),
      layout,
      rendered_html_path: null,
      design: {
        ...(scene.background.html?.design ?? {}),
        html_ppt_layout: layout,
        html_ppt_animation: scene.background.html?.design?.html_ppt_animation ?? 'fade-up',
        ai_extra_prompt: buildHtmlPrompt(draft, sourceContent),
        ai_script_html_direction: draft.html_direction ?? '',
        scene_ai_information_pool: draft.information_pool ?? [],
        scene_ai_presentation_plan: draft.presentation_plan ?? [],
        scene_ai_source_content: draft.source_material || sourceContent,
        scene_ai_draft_applied_at: new Date().toISOString(),
      },
    },
  };
  const overlay = {
    overlay_id: scene.mg_overlays[0]?.overlay_id ?? `overlay_ai_${Date.now()}`,
    type: 'lower-third',
    enabled: true,
    segment_id: segments[0]?.segment_id ?? null,
    reveal_at_seconds: 0,
    duration_seconds: Math.min(4.2, Math.max(2.8, duration * 0.3)),
    exit_at_seconds: null,
    position: {preset: 'lower-third', offset_x: 0, offset_y: 0, width_px: 560, height_px: null},
    content: {
      title: String(draft.mg_title || draft.title || scene.scene_title).slice(0, 32),
      body: String(draft.mg_body || draft.summary || '').slice(0, 64),
      icon: null,
      chips: [],
    },
    style: {
      opacity: 0.86,
      background: 'rgba(18,18,18,0.56)',
      text_color: '#ffffff',
      border_radius_px: 22,
      padding_px: 20,
      blur_backdrop: true,
      accent_color: '#f8d766',
    },
    motion: {enter: 'rise-in', exit: 'fade-out', enter_duration: 0.6, exit_duration: 0.3},
  };
  scene.mg_overlays = [overlay, ...scene.mg_overlays.slice(1)];
}

function buildSegments(rawSegments: SceneAiDraft['segments'], narration: string, duration: number) {
  const source = Array.isArray(rawSegments) && rawSegments.length ? rawSegments : [{headline: '口播', voiceover_text: narration}];
  const cleaned = source
    .map((segment, index) => ({
      segment_id: `seg_${index + 1}`,
      headline: String(segment.headline || `段落 ${index + 1}`),
      voiceover_text: String(segment.voiceover_text || segment.text || '').trim(),
      start_seconds: Number((duration * index / Math.max(source.length, 1)).toFixed(2)),
    }))
    .filter((segment) => segment.voiceover_text);
  return cleaned.length ? cleaned : [{segment_id: 'seg_1', headline: '口播', voiceover_text: narration, start_seconds: 0}];
}

function buildHtmlPrompt(draft: SceneAiDraft, sourceContent: string) {
  const informationPool = draft.information_pool?.map((item) => `- ${item}`).join('\n') ?? '';
  const presentationPlan = draft.presentation_plan?.map((item) => `- ${item}`).join('\n') ?? '';
  const rawMaterial = String(draft.source_material || sourceContent || '').trim();
  return [
    `原始素材（优先作为语义材料，不要逐字堆砌，也不要丢失事实）：\n${rawMaterial}`,
    draft.html_direction ? `给 html-ppt skill 的设计意图（页面类型、信息关系、强调重点；不是最终 UI 施工图）：\n${draft.html_direction}` : '',
    informationPool ? `信息池（用于决定画面元素和证据层级）：\n${informationPool}` : '',
    presentationPlan ? `口播 beat / 信息推进（用于 data-step-start，不是让你生成文字清单）：\n${presentationPlan}` : '',
    [
      '交给 html-ppt skill 发挥：',
      '- 从当前主题、页面类型和动画类出发，选择更像演示稿章节的版式。',
      '- 不要按字面做普通 bullet 胶囊列表；如果是要点内容，请转译成证据卡矩阵、领域地图、时间线、对比板、流程机器或环形系统。',
      '- 禁止使用 emoji 图标；需要图标感时，用 CSS/SVG 线框、圆环、短标签、编号、连接线和几何节点表达。',
      '- 遵循项目公共 CSS 和当前主题配色，让这一镜和其他分镜统一；最终定格时所有关键视觉元素都要可见。',
    ].join('\n'),
  ].filter(Boolean).join('\n\n');
}

function normalizeLayout(value?: string) {
  const layout = String(value || '').trim();
  return SUPPORTED_LAYOUTS.has(layout) ? layout : 'web-chapter';
}

function estimateDuration(raw: unknown, narration: string) {
  const numeric = Number(raw);
  if (Number.isFinite(numeric) && numeric > 0) return Number(Math.min(28, Math.max(5, numeric)).toFixed(1));
  return Number(Math.min(24, Math.max(5, narration.replace(/\s/g, '').length / 5.5)).toFixed(1));
}
