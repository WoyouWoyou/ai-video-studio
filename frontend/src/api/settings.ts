import {api} from './client';

export type AiRuntimeSettings = {
  env_path: string;
  llm: {
    api_base: string;
    api_key_configured: boolean;
    api_key_masked: string;
    model: string;
  };
  image: {
    gemini_api_key_configured: boolean;
    gemini_api_key_masked: string;
    gemini_image_model: string;
    dashscope_api_key_configured: boolean;
    dashscope_api_key_masked: string;
    bailian_image_model: string;
    sd_api_base: string;
    sd_default_sampler: string;
    sd_default_steps: number;
  };
  video: {
    api_key_configured: boolean;
    api_key_masked: string;
    api_base: string;
    provider: string;
    model: string;
  };
};

export type AiRuntimeSettingsPayload = {
  ai_html_api_key?: string;
  ai_html_api_base?: string;
  ai_html_model?: string;
  gemini_api_key?: string;
  gemini_image_model?: string;
  dashscope_api_key?: string;
  bailian_image_model?: string;
  sd_api_base?: string;
  sd_default_sampler?: string;
  sd_default_steps?: number;
  video_api_key?: string;
  video_api_base?: string;
  video_provider?: string;
  video_model?: string;
};

export async function getAiRuntimeSettings() {
  return (await api.get<AiRuntimeSettings>('/api/settings/ai')).data;
}

export async function saveAiRuntimeSettings(payload: AiRuntimeSettingsPayload) {
  return (await api.post<AiRuntimeSettings>('/api/settings/ai', payload)).data;
}
