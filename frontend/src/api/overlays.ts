import {api} from './client';
import type {MgOverlay} from '../types/plan';

export async function createOverlay(pid: string, sid: string, overlay: MgOverlay) {
  return (await api.post<MgOverlay>(`/api/projects/${pid}/scenes/${sid}/overlays`, overlay)).data;
}

export async function updateOverlay(pid: string, sid: string, overlay: MgOverlay) {
  return (await api.put<MgOverlay>(`/api/projects/${pid}/scenes/${sid}/overlays/${overlay.overlay_id}`, overlay)).data;
}

export async function deleteOverlay(pid: string, sid: string, oid: string) {
  await api.delete(`/api/projects/${pid}/scenes/${sid}/overlays/${oid}`);
}

