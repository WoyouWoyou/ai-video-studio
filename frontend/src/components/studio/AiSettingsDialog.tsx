import type {Plan} from '../../types/plan';
import {useEffect, useState} from 'react';
import {getAiRuntimeSettings, saveAiRuntimeSettings, type AiRuntimeSettings} from '../../api/settings';
import {useProjectStore} from '../../store/useProjectStore';
import {useUiStore} from '../../store/useUiStore';
import {Button} from '../ui/Button';
import {Dialog} from '../ui/Dialog';
import {Input} from '../ui/Input';
import {Select} from '../ui/Select';
import {Textarea} from '../ui/Textarea';

type AiModels = {
  llm_model: string;
  script_split_model: string;
  html_model: string;
  image_provider: string;
  image_model: string;
  video_provider: string;
  video_model: string;
  notes: string;
};

const defaults: AiModels = {
  llm_model: 'gpt-4.1',
  script_split_model: '',
  html_model: '',
  image_provider: 'gemini-banana',
  image_model: '',
  video_provider: '',
  video_model: '',
  notes: ''
};

const VISUAL_STYLES = [
  ['paper-red', '纸质背景 × 红色字体（当前风格）'],
  ['ink-gold', '深墨背景 × 金色强调'],
  ['blueprint', '蓝图工程 × 科技线框'],
  ['clean-white', '干净白底 × 蓝色数据'],
];

export function AiSettingsDialog({plan, open, onClose}: {plan: Plan; open: boolean; onClose: () => void}) {
  const patchPlan = useProjectStore((state) => state.patchPlan);
  const saveNow = useProjectStore((state) => state.saveNow);
  const setToast = useUiStore((state) => state.setToast);
  const aiModels = {...defaults, ...(plan.global_settings.ai_models ?? {})} as AiModels;
  const visualStyle = normalizeVisualStyle(plan.global_settings.theme);
  const [runtime, setRuntime] = useState<AiRuntimeSettings | null>(null);
  const [saving, setSaving] = useState(false);
  const [envForm, setEnvForm] = useState({
    ai_html_api_key: '',
    ai_html_api_base: '',
    ai_html_model: '',
    gemini_api_key: '',
    gemini_image_model: '',
    dashscope_api_key: '',
    bailian_image_model: '',
    sd_api_base: '',
    sd_default_sampler: '',
    sd_default_steps: '28',
    video_api_key: '',
    video_api_base: '',
    video_provider: '',
    video_model: ''
  });

  useEffect(() => {
    if (!open) return;
    getAiRuntimeSettings()
      .then((value) => {
        setRuntime(value);
        setEnvForm({
          ai_html_api_key: '',
          ai_html_api_base: value.llm.api_base,
          ai_html_model: value.llm.model,
          gemini_api_key: '',
          gemini_image_model: value.image.gemini_image_model,
          dashscope_api_key: '',
          bailian_image_model: value.image.bailian_image_model,
          sd_api_base: value.image.sd_api_base,
          sd_default_sampler: value.image.sd_default_sampler,
          sd_default_steps: String(value.image.sd_default_steps ?? 28),
          video_api_key: '',
          video_api_base: value.video.api_base,
          video_provider: value.video.provider,
          video_model: value.video.model
        });
      })
      .catch((error) => setToast(error.response?.data?.message ?? '读取 AI 环境配置失败'));
  }, [open, setToast]);

  const update = (key: keyof AiModels, value: string) => {
    patchPlan((draft) => {
      draft.global_settings.ai_models = {...defaults, ...(draft.global_settings.ai_models ?? {}), [key]: value};
      if (key === 'image_provider') draft.global_settings.image_provider_default = value;
    });
  };

  const updateEnv = (key: keyof typeof envForm, value: string) => setEnvForm((current) => ({...current, [key]: value}));

  const saveAll = async () => {
    setSaving(true);
    try {
      const nextRuntime = await saveAiRuntimeSettings({
        ai_html_api_key: envForm.ai_html_api_key,
        ai_html_api_base: envForm.ai_html_api_base,
        ai_html_model: envForm.ai_html_model,
        gemini_api_key: envForm.gemini_api_key,
        gemini_image_model: envForm.gemini_image_model,
        dashscope_api_key: envForm.dashscope_api_key,
        bailian_image_model: envForm.bailian_image_model,
        sd_api_base: envForm.sd_api_base,
        sd_default_sampler: envForm.sd_default_sampler,
        sd_default_steps: Number(envForm.sd_default_steps) || 28,
        video_api_key: envForm.video_api_key,
        video_api_base: envForm.video_api_base,
        video_provider: envForm.video_provider,
        video_model: envForm.video_model
      });
      setRuntime(nextRuntime);
      await saveNow();
      setToast('AI 配置已保存到项目和后端 .env');
      window.dispatchEvent(new Event('ai-settings-saved'));
      onClose();
    } catch (error: any) {
      setToast(error.response?.data?.message ?? 'AI 配置保存失败');
    } finally {
      setSaving(false);
    }
  };

  return (
    <Dialog open={open}>
      <div className="max-h-[82vh] space-y-5 overflow-y-auto">
        <div>
          <h2 className="text-2xl font-black">AI 总配置</h2>
          <p className="mt-2 text-sm leading-6 text-white/55">上半部分写入后端 .env，下半部分保存当前项目偏好。API Key 不会明文回显，留空表示不覆盖旧 key。</p>
          {runtime ? <p className="mt-1 text-xs text-white/35">环境文件：{runtime.env_path}</p> : null}
        </div>

        <section className="rounded-2xl border border-white/10 bg-white/5 p-4">
          <div className="mb-3 text-sm font-black">后端环境 · OpenAI-compatible 大模型</div>
          <div className="space-y-3">
            <Input value={envForm.ai_html_api_base} onChange={(event) => updateEnv('ai_html_api_base', event.target.value)} placeholder="API Base，例如 https://api.deepseek.com/v1；填完整 /chat/completions 也会自动修正" />
            <Input value={envForm.ai_html_model} onChange={(event) => updateEnv('ai_html_model', event.target.value)} placeholder="默认模型，例如 gpt-4.1 / qwen-plus" />
            <Input value={envForm.ai_html_api_key} onChange={(event) => updateEnv('ai_html_api_key', event.target.value)} placeholder={runtime?.llm.api_key_configured ? `API Key 已配置：${runtime.llm.api_key_masked}，留空不覆盖` : 'API Key'} />
          </div>
        </section>

        <section className="rounded-2xl border border-white/10 bg-white/5 p-4">
          <div className="mb-3 text-sm font-black">后端环境 · AI 生图</div>
          <div className="space-y-3">
            <div className="grid gap-3 md:grid-cols-2">
              <Input value={envForm.gemini_image_model} onChange={(event) => updateEnv('gemini_image_model', event.target.value)} placeholder="Gemini 生图模型" />
              <Input value={envForm.gemini_api_key} onChange={(event) => updateEnv('gemini_api_key', event.target.value)} placeholder={runtime?.image.gemini_api_key_configured ? `Gemini Key 已配置：${runtime.image.gemini_api_key_masked}` : 'Gemini API Key'} />
            </div>
            <div className="grid gap-3 md:grid-cols-2">
              <Input value={envForm.bailian_image_model} onChange={(event) => updateEnv('bailian_image_model', event.target.value)} placeholder="百炼万相模型" />
              <Input value={envForm.dashscope_api_key} onChange={(event) => updateEnv('dashscope_api_key', event.target.value)} placeholder={runtime?.image.dashscope_api_key_configured ? `DashScope Key 已配置：${runtime.image.dashscope_api_key_masked}` : 'DashScope API Key'} />
            </div>
            <div className="grid gap-3 md:grid-cols-3">
              <Input value={envForm.sd_api_base} onChange={(event) => updateEnv('sd_api_base', event.target.value)} placeholder="Stable Diffusion API Base" />
              <Input value={envForm.sd_default_sampler} onChange={(event) => updateEnv('sd_default_sampler', event.target.value)} placeholder="Sampler" />
              <Input value={envForm.sd_default_steps} onChange={(event) => updateEnv('sd_default_steps', event.target.value)} placeholder="Steps" />
            </div>
          </div>
        </section>

        <section className="rounded-2xl border border-white/10 bg-white/5 p-4">
          <div className="mb-3 text-sm font-black">后端环境 · AI 生成视频</div>
          <div className="grid gap-3 md:grid-cols-2">
            <Input value={envForm.video_provider} onChange={(event) => updateEnv('video_provider', event.target.value)} placeholder="视频 provider，例如 runway / kling / pika" />
            <Input value={envForm.video_model} onChange={(event) => updateEnv('video_model', event.target.value)} placeholder="视频模型，例如 kling-v2.1 / runway-gen4" />
            <Input value={envForm.video_api_base} onChange={(event) => updateEnv('video_api_base', event.target.value)} placeholder="视频 API Base" />
            <Input value={envForm.video_api_key} onChange={(event) => updateEnv('video_api_key', event.target.value)} placeholder={runtime?.video.api_key_configured ? `视频 Key 已配置：${runtime.video.api_key_masked}` : '视频 API Key'} />
          </div>
        </section>

        <section className="rounded-2xl border border-white/10 bg-white/5 p-4">
          <div className="mb-3 text-sm font-black">当前项目偏好</div>
          <div className="space-y-3">
            <div>
              <label className="mb-2 block text-xs font-bold text-white/55">项目统一视觉风格（写入 common.css）</label>
              <Select value={visualStyle} onChange={(event) => patchPlan((draft) => { draft.global_settings.theme = event.target.value; })}>
                {VISUAL_STYLES.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
              </Select>
              <p className="mt-2 text-xs leading-5 text-white/40">所有本地模板和 AI HTML 都会共用这套 CSS 变量；切换后重新“应用模板”或“AI 生成 HTML”即可统一各分镜。</p>
            </div>
            <Input value={aiModels.llm_model} onChange={(event) => update('llm_model', event.target.value)} placeholder="项目默认大模型，例如 gpt-4.1 / qwen-plus" />
            <Input value={aiModels.script_split_model} onChange={(event) => update('script_split_model', event.target.value)} placeholder="口播整理 / 分镜切分模型，留空则用项目默认" />
            <Input value={aiModels.html_model} onChange={(event) => update('html_model', event.target.value)} placeholder="HTML 分镜生成模型，留空则用项目默认" />
            <div className="grid gap-3 md:grid-cols-2">
              <Select value={aiModels.image_provider} onChange={(event) => update('image_provider', event.target.value)}>
                <option value="gemini-banana">Gemini Nano Banana</option>
                <option value="bailian-wanx">阿里百炼万相</option>
                <option value="stable-diffusion">Stable Diffusion</option>
              </Select>
              <Input value={aiModels.image_model} onChange={(event) => update('image_model', event.target.value)} placeholder="项目生图模型，留空则用 .env 默认" />
            </div>
            <div className="grid gap-3 md:grid-cols-2">
              <Input value={aiModels.video_provider} onChange={(event) => update('video_provider', event.target.value)} placeholder="项目视频 provider" />
              <Input value={aiModels.video_model} onChange={(event) => update('video_model', event.target.value)} placeholder="项目视频模型" />
            </div>
          </div>
        </section>

        <Textarea value={aiModels.notes} onChange={(event) => update('notes', event.target.value)} placeholder="团队备注：例如某个模型适合拆稿，某个模型适合 HTML，生图要用哪套提示词风格..." />

        <div className="flex justify-end gap-2">
          <Button onClick={onClose}>关闭</Button>
          <Button disabled={saving} onClick={() => void saveAll()}>{saving ? '保存中...' : '保存配置'}</Button>
        </div>
      </div>
    </Dialog>
  );
}

function normalizeVisualStyle(value?: string) {
  return VISUAL_STYLES.some(([style]) => style === value) ? value! : 'paper-red';
}
