import {api} from './client';

export async function generateImage(pid: string, sid: string, body: {provider?: string; prompt?: string; seed?: number | null; model?: string | null}) {
  return (await api.post(`/api/projects/${pid}/scenes/${sid}/image`, body)).data;
}
