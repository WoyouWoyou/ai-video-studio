import {api} from './client';
import type {Plan, Scene} from '../types/plan';

export type SceneAiDraft = {
  title?: string;
  kicker?: string;
  summary?: string;
  source_material?: string;
  narration_text?: string;
  target_duration_seconds?: number;
  segments?: Array<{headline?: string; voiceover_text?: string; text?: string}>;
  information_pool?: string[];
  presentation_plan?: string[];
  html_layout?: string;
  html_direction?: string;
  mg_title?: string;
  mg_body?: string;
  model?: string | null;
};

export async function addScene(pid: string, after_scene_id?: string) {
  return (await api.post<Scene>(`/api/projects/${pid}/scenes`, {after_scene_id})).data;
}

export async function updateScene(pid: string, scene: Scene) {
  return (await api.put<Scene>(`/api/projects/${pid}/scenes/${scene.scene_id}`, scene)).data;
}

export async function deleteScene(pid: string, sid: string) {
  await api.delete(`/api/projects/${pid}/scenes/${sid}`);
}

export async function reorderScenes(pid: string, order: string[]) {
  return (await api.post<Plan>(`/api/projects/${pid}/scenes/reorder`, {order})).data;
}

export async function duplicateScene(pid: string, sid: string) {
  return (await api.post<Scene>(`/api/projects/${pid}/scenes/${sid}/duplicate`)).data;
}

export async function draftSceneAi(pid: string, sid: string, payload: {scene_content: string; narration_text?: string; model?: string | null; direction?: string}) {
  return (await api.post<SceneAiDraft>(`/api/projects/${pid}/scenes/${sid}/ai-draft`, payload)).data;
}
