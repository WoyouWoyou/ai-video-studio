import {create} from 'zustand';
import type {Plan, Scene} from '../types/plan';
import {addScene as addSceneApi, deleteScene as deleteSceneApi} from '../api/scenes';
import {approveScriptDraft as approveScriptDraftApi, discardScriptDraft as discardScriptDraftApi, getProject, saveProject} from '../api/projects';
import {api} from '../api/client';

type ProjectState = {
  plan: Plan | null;
  projectId: string | null;
  saving: boolean;
  lastSavedAt: string | null;
  dirty: boolean;
  load: (pid: string) => Promise<void>;
  setPlan: (plan: Plan) => void;
  patchPlan: (updater: (plan: Plan) => void) => void;
  patchScene: (sceneId: string, updater: (scene: Scene) => void) => void;
  saveNow: () => Promise<void>;
  addScene: () => Promise<void>;
  deleteScene: (sid: string) => Promise<void>;
  refreshTiming: () => Promise<void>;
  approveScriptDraft: () => Promise<void>;
  discardScriptDraft: () => Promise<void>;
};

let saveTimer: number | undefined;

export const useProjectStore = create<ProjectState>((set, get) => ({
  plan: null,
  projectId: null,
  saving: false,
  lastSavedAt: null,
  dirty: false,
  load: async (pid) => {
    const plan = await getProject(pid);
    set({plan, projectId: pid, dirty: false});
  },
  setPlan: (plan) => set({plan, projectId: plan.global_settings.project_id, dirty: false}),
  patchPlan: (updater) => {
    const current = structuredClone(get().plan);
    if (!current) return;
    updater(current);
    set({plan: current, dirty: true});
    window.clearTimeout(saveTimer);
    saveTimer = window.setTimeout(() => void get().saveNow(), 800);
  },
  patchScene: (sceneId, updater) => {
    get().patchPlan((plan) => {
      const scene = plan.scenes.find((item) => item.scene_id === sceneId);
      if (scene) updater(scene);
    });
  },
  saveNow: async () => {
    const {plan, projectId} = get();
    if (!plan || !projectId) return;
    window.clearTimeout(saveTimer);
    set({saving: true});
    try {
      const saved = await saveProject(projectId, plan);
      set({plan: saved, saving: false, dirty: false, lastSavedAt: new Date().toISOString()});
    } catch (error) {
      set({saving: false});
      throw error;
    }
  },
  addScene: async () => {
    const {projectId, plan} = get();
    if (!projectId || !plan) return;
    const scene = await addSceneApi(projectId);
    set({plan: {...plan, scenes: [...plan.scenes, scene]}});
    await get().load(projectId);
  },
  deleteScene: async (sid) => {
    const {projectId} = get();
    if (!projectId) return;
    await deleteSceneApi(projectId, sid);
    await get().load(projectId);
  },
  refreshTiming: async () => {
    const {projectId} = get();
    if (!projectId) return;
    const plan = (await api.post(`/api/projects/${projectId}/timing/resolve`)).data as Plan;
    set({plan});
  },
  approveScriptDraft: async () => {
    const {projectId, plan} = get();
    if (!projectId || !plan?.script_review_draft) return;
    await get().saveNow();
    const saved = await approveScriptDraftApi(projectId, plan.script_review_draft.draft_id);
    set({plan: saved, dirty: false});
  },
  discardScriptDraft: async () => {
    const {projectId} = get();
    if (!projectId) return;
    const saved = await discardScriptDraftApi(projectId);
    set({plan: saved, dirty: false});
  }
}));
