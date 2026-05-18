import {api} from './client';

export async function renderHtml(pid: string, sid: string, body: {layout?: string; design?: Record<string, unknown>} = {}) {
  return (await api.post(`/api/projects/${pid}/scenes/${sid}/html`, body)).data as {rendered_html_path: string; html_url: string; html: string};
}

export async function getHtml(pid: string, sid: string) {
  return (await api.get(`/api/projects/${pid}/scenes/${sid}/html`)).data as {rendered_html_path: string | null; html_url: string | null; html: string};
}

export async function generateAiHtml(
  pid: string,
  sid: string,
  body: {theme: string; layout: string; animation: string; extra_prompt?: string; model?: string | null}
) {
  return (await api.post(`/api/projects/${pid}/scenes/${sid}/html/ai`, body)).data as {rendered_html_path: string; html_url: string; html: string; fallback?: boolean; message?: string};
}
