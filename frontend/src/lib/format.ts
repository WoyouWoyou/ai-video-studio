export function secondsLabel(value?: number | null) {
  const seconds = Math.max(0, value ?? 0);
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);
  return `${mins}:${secs.toString().padStart(2, '0')}`;
}

export function assetUrl(projectId: string, path?: string | null) {
  return path ? `/static/projects/${projectId}/${path}` : '';
}

