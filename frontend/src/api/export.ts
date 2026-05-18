import {api} from './client';

export async function submitExport(pid: string, quality = 'standard') {
  return (await api.post<{job_id: string}>(`/api/projects/${pid}/export`, {quality})).data;
}

export async function getJob(jobId: string) {
  return (await api.get(`/api/jobs/${jobId}`)).data;
}

