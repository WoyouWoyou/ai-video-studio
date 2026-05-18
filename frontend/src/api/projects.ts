import {api} from './client';
import type {Plan} from '../types/plan';

export type ProjectSummary = {
  project_id: string;
  project_name: string;
  updated_at: string;
  scene_count: number;
  total_duration_seconds?: number | null;
};

export async function listProjects() {
  return (await api.get<ProjectSummary[]>('/api/projects')).data;
}

export async function createProject(project_name: string, video_format: 'horizontal' | 'vertical' = 'horizontal') {
  return (await api.post<Plan>('/api/projects', {project_name, video_format})).data;
}

export async function getProject(pid: string) {
  return (await api.get<Plan>(`/api/projects/${pid}`)).data;
}

export async function saveProject(pid: string, plan: Plan) {
  return (await api.put<Plan>(`/api/projects/${pid}`, plan)).data;
}

export async function importScript(pid: string, script: string, replace = true, use_ai = false, model?: string | null, direction = '') {
  return (await api.post<Plan>(`/api/projects/${pid}/script/import`, {script, replace, use_ai, model, direction})).data;
}

export async function createScriptDraft(pid: string, script: string, replace = true, use_ai = true, model?: string | null, direction = '', theme = 'newsroom') {
  return (await api.post<Plan>(`/api/projects/${pid}/script/import`, {script, replace, use_ai, model, direction, theme, review_first: true})).data;
}

export async function approveScriptDraft(pid: string, draft_id?: string) {
  return (await api.post<Plan>(`/api/projects/${pid}/script/review/approve`, {draft_id})).data;
}

export async function discardScriptDraft(pid: string) {
  return (await api.delete<Plan>(`/api/projects/${pid}/script/review`)).data;
}
