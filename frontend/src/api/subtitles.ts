import {api} from './client';

export async function refreshSubtitles(pid: string, sid: string) {
  return (await api.post(`/api/projects/${pid}/scenes/${sid}/subtitles/refresh`)).data;
}

