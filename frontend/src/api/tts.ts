import {api} from './client';

export async function generateTts(pid: string, sid: string, force = true) {
  return (await api.post(`/api/projects/${pid}/scenes/${sid}/tts`, {force})).data;
}

