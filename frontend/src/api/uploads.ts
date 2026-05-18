import {api} from './client';

export async function uploadAsset(pid: string, file: File, kind = 'uploads') {
  const form = new FormData();
  form.set('file', file);
  form.set('kind', kind);
  return (await api.post(`/api/projects/${pid}/upload`, form)).data;
}

