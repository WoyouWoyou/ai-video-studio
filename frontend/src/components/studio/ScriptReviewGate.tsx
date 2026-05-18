import type {Plan} from '../../types/plan';
import {useProjectStore} from '../../store/useProjectStore';
import {usePlayerStore} from '../../store/usePlayerStore';
import {useUiStore} from '../../store/useUiStore';
import {Button} from '../ui/Button';
import {Input} from '../ui/Input';
import {Select} from '../ui/Select';
import {Textarea} from '../ui/Textarea';

export function ScriptReviewGate({plan}: {plan: Plan}) {
  const draft = plan.script_review_draft;
  const patchPlan = useProjectStore((state) => state.patchPlan);
  const approve = useProjectStore((state) => state.approveScriptDraft);
  const discard = useProjectStore((state) => state.discardScriptDraft);
  const setActiveScene = usePlayerStore((state) => state.setActiveScene);
  const setToast = useUiStore((state) => state.setToast);
  if (!draft || draft.status !== 'pending') return null;

  const updateScene = (index: number, updater: (scene: NonNullable<Plan['script_review_draft']>['scenes'][number]) => void) => {
    patchPlan((next) => {
      const item = next.script_review_draft?.scenes[index];
      if (item) updater(item);
    });
  };

  return (
    <main className="h-[calc(100vh-4rem)] overflow-y-auto bg-[radial-gradient(circle_at_18%_12%,rgba(248,215,102,.12),transparent_34%),#0d0b09] px-8 py-7 text-white">
      <div className="mx-auto max-w-6xl">
        <div className="mb-6 rounded-3xl border border-white/10 bg-white/[0.06] p-6 shadow-2xl">
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div>
              <div className="text-xs font-black uppercase tracking-[0.28em] text-[var(--accent)]">Script Review Checkpoint</div>
              <h1 className="mt-3 text-3xl font-black">AI 初步分镜方案待审核</h1>
              <p className="mt-2 max-w-3xl text-sm leading-6 text-white/58">
                参考 web-video-presentation 流程：AI 只产出原始素材、信息池、口播节奏和 html-ppt 页面类型建议；人工确认后，真正的画面设计交给后续 AI HTML 生成。
              </p>
            </div>
            <div className="rounded-2xl bg-black/25 px-4 py-3 text-right">
              <div className="text-2xl font-black">{draft.scenes.length}</div>
              <div className="text-xs text-white/45">待审核分镜</div>
            </div>
          </div>
          <div className="mt-4 grid gap-3 md:grid-cols-3">
            {draft.review_notes.map((note) => <div key={note} className="rounded-2xl border border-white/10 bg-black/20 p-3 text-xs leading-5 text-white/62">{note}</div>)}
          </div>
        </div>

        {draft.outline_markdown ? (
          <section className="mb-6 rounded-3xl border border-white/10 bg-black/24 p-5">
            <div className="mb-3 text-xs font-black uppercase tracking-[0.24em] text-[var(--accent)]">AI Outline / 信息池与开发计划</div>
            <pre className="max-h-80 overflow-auto whitespace-pre-wrap text-xs leading-6 text-white/62">{draft.outline_markdown}</pre>
          </section>
        ) : null}

        <div className="grid gap-4">
          {draft.scenes.map((scene, index) => (
            <section key={`${draft.draft_id}-${scene.index}`} className="rounded-3xl border border-white/10 bg-[#151311] p-5">
              <div className="mb-4 flex items-center justify-between gap-3">
                <div className="text-sm font-black text-white/55">分镜 {String(scene.index).padStart(2, '0')} · ~{scene.target_duration_seconds}s</div>
                <Select className="max-w-48" value={scene.html_layout} onChange={(event) => updateScene(index, (draftScene) => { draftScene.html_layout = event.target.value; })}>
                  {['web-chapter', 'cover', 'bullets', 'timeline', 'comparison', 'three-column', 'cta'].map((item) => <option key={item} value={item}>{item}</option>)}
                </Select>
              </div>
              <div className="grid gap-4 lg:grid-cols-[1fr_1.2fr]">
                <div className="space-y-3">
                  <Input value={scene.title} onChange={(event) => updateScene(index, (draftScene) => { draftScene.title = event.target.value; })} />
                  <Textarea value={scene.summary} onChange={(event) => updateScene(index, (draftScene) => { draftScene.summary = event.target.value; })} />
                  <Textarea className="min-h-28" value={scene.source_material ?? ''} onChange={(event) => updateScene(index, (draftScene) => { draftScene.source_material = event.target.value; })} placeholder="原始素材 / 事实来源：尽量保留原句和数据，后续 HTML AI 会优先参考这里。" />
                  <div className="rounded-2xl border border-white/10 bg-black/18 p-3">
                    <div className="mb-2 text-xs font-black text-white/50">信息池</div>
                    <div className="space-y-1 text-xs leading-5 text-white/58">
                      {(scene.information_pool?.length ? scene.information_pool : [scene.summary]).map((item, itemIndex) => <div key={`${scene.index}-info-${itemIndex}`}>- {item}</div>)}
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <Input value={scene.mg_title} onChange={(event) => updateScene(index, (draftScene) => { draftScene.mg_title = event.target.value; })} placeholder="MG 标题" />
                    <Input value={scene.mg_body} onChange={(event) => updateScene(index, (draftScene) => { draftScene.mg_body = event.target.value; })} placeholder="MG 小结" />
                  </div>
                </div>
                <div className="space-y-3">
                  <Textarea className="min-h-32" value={scene.narration_text} onChange={(event) => updateScene(index, (draftScene) => { draftScene.narration_text = event.target.value; })} />
                  <div className="rounded-2xl border border-white/10 bg-black/18 p-3">
                    <div className="mb-2 text-xs font-black text-white/50">开发计划 / 呈现内容</div>
                    <div className="space-y-1 text-xs leading-5 text-white/58">
                      {(scene.presentation_plan?.length ? scene.presentation_plan : [scene.html_direction || scene.summary]).map((item, itemIndex) => <div key={`${scene.index}-plan-${itemIndex}`}>- {item}</div>)}
                    </div>
                  </div>
                  <Textarea value={scene.html_direction} onChange={(event) => updateScene(index, (draftScene) => { draftScene.html_direction = event.target.value; })} placeholder="给 html-ppt 的设计意图：页面类型、信息关系、强调重点。不要写死普通 bullet、emoji 图标或具体像素。" />
                </div>
              </div>
            </section>
          ))}
        </div>

        <div className="sticky bottom-0 mt-6 flex justify-end gap-3 border-t border-white/10 bg-[#0d0b09]/92 py-4 backdrop-blur">
          <Button onClick={() => void discard().then(() => setToast('已丢弃待审核方案'))}>丢弃方案</Button>
          <Button
            className="bg-[var(--accent)] text-black hover:bg-[var(--accent)]"
            onClick={() => void approve().then(() => {
              const first = useProjectStore.getState().plan?.scenes[0];
              if (first) setActiveScene(first.scene_id);
              setToast('审核通过，已进入分镜生成界面');
            })}
          >
            审核通过，生成分镜工程
          </Button>
        </div>
      </div>
    </main>
  );
}
