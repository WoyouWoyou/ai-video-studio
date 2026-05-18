import {useEffect, useState} from 'react';
import {getAiRuntimeSettings, saveAiRuntimeSettings, type AiRuntimeSettings} from '../../api/settings';
import {Button} from '../ui/Button';
import {Dialog} from '../ui/Dialog';
import {Input} from '../ui/Input';

export function HomeAiConfigDialog({open, onClose, onSaved}: {open: boolean; onClose: () => void; onSaved: (runtime: AiRuntimeSettings) => void}) {
  const [runtime, setRuntime] = useState<AiRuntimeSettings | null>(null);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');
  const [form, setForm] = useState({
    ai_html_api_base: '',
    ai_html_model: '',
    ai_html_api_key: '',
    gemini_image_model: '',
    gemini_api_key: '',
    bailian_image_model: '',
    dashscope_api_key: '',
    video_provider: '',
    video_model: '',
    video_api_base: '',
    video_api_key: '',
  });

  useEffect(() => {
    if (!open) return;
    setMessage('');
    getAiRuntimeSettings()
      .then((value) => {
        setRuntime(value);
        setForm({
          ai_html_api_base: value.llm.api_base,
          ai_html_model: normalizeModel(value.llm.api_base, value.llm.model),
          ai_html_api_key: '',
          gemini_image_model: value.image.gemini_image_model,
          gemini_api_key: '',
          bailian_image_model: value.image.bailian_image_model,
          dashscope_api_key: '',
          video_provider: value.video.provider,
          video_model: value.video.model,
          video_api_base: value.video.api_base,
          video_api_key: '',
        });
      })
      .catch(() => setMessage('读取 AI 配置失败，请确认后端服务正在运行。'));
  }, [open]);

  const update = (key: keyof typeof form, value: string) => {
    setForm((current) => {
      const next = {...current, [key]: value};
      if (key === 'ai_html_api_base') next.ai_html_model = normalizeModel(value, current.ai_html_model);
      return next;
    });
  };

  const save = async () => {
    setSaving(true);
    setMessage('');
    try {
      const nextRuntime = await saveAiRuntimeSettings(form);
      setRuntime(nextRuntime);
      onSaved(nextRuntime);
      window.dispatchEvent(new Event('ai-settings-saved'));
      setMessage('AI 配置已保存，之后创建项目和生成分镜会复用这些设置。');
    } catch (error: any) {
      setMessage(error.response?.data?.message ?? 'AI 配置保存失败');
    } finally {
      setSaving(false);
    }
  };

  return (
    <Dialog open={open}>
      <div className="max-h-[82vh] space-y-5 overflow-y-auto">
        <div>
          <h2 className="text-2xl font-black">第一次使用 · AI 配置</h2>
          <p className="mt-2 text-sm leading-6 text-white/55">这里保存后端 `.env`。API Key 不会明文回显，留空表示不覆盖旧 key；项目内还可以继续设置每个项目自己的模型偏好。</p>
          {runtime ? <p className="mt-1 text-xs text-white/35">环境文件：{runtime.env_path}</p> : null}
        </div>

        <section className="rounded-2xl border border-white/10 bg-white/5 p-4">
          <div className="mb-3 flex items-center justify-between gap-3">
            <div className="text-sm font-black">大模型 · OpenAI-compatible</div>
            <span className="rounded-full bg-white/10 px-2 py-1 text-xs text-white/45">{runtime?.llm.api_key_configured ? 'Key 已配置' : 'Key 未配置'}</span>
          </div>
          <div className="space-y-3">
            <Input value={form.ai_html_api_base} onChange={(event) => update('ai_html_api_base', event.target.value)} placeholder="API Base，例如 https://api.deepseek.com/v1；填 /chat/completions 也会自动修正" />
            <Input value={form.ai_html_model} onChange={(event) => update('ai_html_model', event.target.value)} placeholder="默认模型，例如 deepseek-v4-pro / qwen-plus" />
            <Input type="password" value={form.ai_html_api_key} onChange={(event) => update('ai_html_api_key', event.target.value)} placeholder={runtime?.llm.api_key_configured ? `API Key 已配置：${runtime.llm.api_key_masked}，留空不覆盖` : 'API Key'} />
            <p className="text-xs leading-5 text-white/40">如果 API Base 是 DeepSeek，模型会自动建议使用 `deepseek-v4-pro`，避免误传 `gpt-4.1` 导致 400。</p>
          </div>
        </section>

        <section className="rounded-2xl border border-white/10 bg-white/5 p-4">
          <div className="mb-3 text-sm font-black">AI 生图</div>
          <div className="grid gap-3 md:grid-cols-2">
            <Input value={form.gemini_image_model} onChange={(event) => update('gemini_image_model', event.target.value)} placeholder="Gemini / Nano Banana 生图模型" />
            <Input type="password" value={form.gemini_api_key} onChange={(event) => update('gemini_api_key', event.target.value)} placeholder={runtime?.image.gemini_api_key_configured ? `Gemini Key 已配置：${runtime.image.gemini_api_key_masked}` : 'Gemini API Key'} />
            <Input value={form.bailian_image_model} onChange={(event) => update('bailian_image_model', event.target.value)} placeholder="百炼万相模型" />
            <Input type="password" value={form.dashscope_api_key} onChange={(event) => update('dashscope_api_key', event.target.value)} placeholder={runtime?.image.dashscope_api_key_configured ? `DashScope Key 已配置：${runtime.image.dashscope_api_key_masked}` : 'DashScope API Key'} />
          </div>
        </section>

        <section className="rounded-2xl border border-white/10 bg-white/5 p-4">
          <div className="mb-3 text-sm font-black">AI 生成视频</div>
          <div className="grid gap-3 md:grid-cols-2">
            <Input value={form.video_provider} onChange={(event) => update('video_provider', event.target.value)} placeholder="视频 provider，例如 kling / runway / pika" />
            <Input value={form.video_model} onChange={(event) => update('video_model', event.target.value)} placeholder="视频模型" />
            <Input value={form.video_api_base} onChange={(event) => update('video_api_base', event.target.value)} placeholder="视频 API Base" />
            <Input type="password" value={form.video_api_key} onChange={(event) => update('video_api_key', event.target.value)} placeholder={runtime?.video.api_key_configured ? `视频 Key 已配置：${runtime.video.api_key_masked}` : '视频 API Key'} />
          </div>
        </section>

        {message ? <p className="text-sm text-white/60">{message}</p> : null}
        <div className="flex justify-end gap-2">
          <Button onClick={onClose}>关闭</Button>
          <Button disabled={saving} onClick={() => void save()}>{saving ? '保存中...' : '保存 AI 配置'}</Button>
        </div>
      </div>
    </Dialog>
  );
}

function normalizeModel(apiBase: string, model: string) {
  if (!apiBase.includes('deepseek')) return model;
  return model === 'deepseek-v4-pro' || model === 'deepseek-v4-flash' ? model : 'deepseek-v4-pro';
}
