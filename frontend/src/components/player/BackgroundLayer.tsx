import {useEffect, useRef, useState} from 'react';
import type {Scene} from '../../types/plan';
import {assetUrl} from '../../lib/format';
import {getHtml, renderHtml} from '../../api/html';
import {sceneDuration} from '../../lib/timing';

export function BackgroundLayer({projectId, scene, width, height, currentTime}: {projectId: string; scene: Scene; width: number; height: number; currentTime: number}) {
  const [html, setHtml] = useState('');
  const [htmlRevision, setHtmlRevision] = useState(0);
  const iframeRef = useRef<HTMLIFrameElement>(null);
  useEffect(() => {
    let alive = true;
    if (scene.background.type === 'html') {
      getHtml(projectId, scene.scene_id)
        .then(async (res) => res.html || (await renderHtml(projectId, scene.scene_id)).html)
        .then((value) => {
          if (!alive) return;
          setHtml(value);
          setHtmlRevision((revision) => revision + 1);
        })
        .catch(() => setHtml(''));
    }
    return () => { alive = false; };
  }, [
    projectId,
    scene.scene_id,
    scene.background.type,
    scene.background.html?.layout,
    scene.background.html?.rendered_html_path,
    scene.background.html?.design?.rendered_at,
    scene.background.html?.design?.ai_generated_at,
    scene.background.html?.design?.ai_extra_prompt,
    scene.background.html?.design?.ai_script_html_direction,
    scene.background.html?.design?.scene_ai_draft_applied_at,
  ]);

  useEffect(() => {
    const handleHtmlUpdated = (event: Event) => {
      const detail = (event as CustomEvent<{projectId: string; sceneId: string; html?: string; revision?: number}>).detail;
      if (detail?.projectId !== projectId || detail.sceneId !== scene.scene_id) return;
      setHtml(detail.html ?? '');
      setHtmlRevision(detail.revision ?? Date.now());
    };
    window.addEventListener('studio-html-updated', handleHtmlUpdated);
    return () => window.removeEventListener('studio-html-updated', handleHtmlUpdated);
  }, [projectId, scene.scene_id]);

  useEffect(() => {
    syncIframeTime();
  }, [currentTime, html, htmlRevision, scene.background.html?.design?.visual_timeline]);

  const syncIframeTime = () => {
    iframeRef.current?.contentWindow?.postMessage({type: 'studio:set-time', time: currentTime}, '*');
    syncIframeDom(iframeRef.current, currentTime, sceneDuration(scene), scene);
  };

  if (scene.background.type === 'image') {
    const src = assetUrl(projectId, scene.background.image?.asset_path);
    return src ? <img className="absolute inset-0 h-full w-full object-cover" src={src} alt="" /> : <EmptyBackground />;
  }
  return html ? <iframe key={`${scene.scene_id}-${htmlRevision}`} ref={iframeRef} className="absolute left-0 top-0 border-0 bg-white" style={{width, height}} srcDoc={html} sandbox="allow-scripts allow-same-origin" onLoad={syncIframeTime} /> : <EmptyBackground />;
}

function syncIframeDom(iframe: HTMLIFrameElement | null, time: number, duration: number, scene: Scene) {
  const doc = iframe?.contentDocument;
  if (!doc) return;
  applyVisualTimeline(doc, scene);
  const complete = time >= duration - 0.05;
  doc.querySelector('.scene')?.classList.toggle('is-complete', complete);
  doc.querySelectorAll<HTMLElement>('.subtitle-layer,.subtitle-line').forEach((node) => { node.style.display = 'none'; });
  doc.querySelectorAll<HTMLElement>('.mg-overlay,.step-fragment,[data-step-start]').forEach((node) => {
    const start = Number(node.dataset.start || node.dataset.stepStart || 0);
    const rawEnd = node.dataset.end || node.dataset.stepEnd || '';
    const end = rawEnd === '' ? 99999 : Number(rawEnd);
    const isVisual = (node.matches('.step-fragment,[data-step-start]') && !node.matches('.mg-overlay,.subtitle-line'));
    node.classList.toggle('is-active', (complete && isVisual) || (time >= start && time <= end));
  });
}

function applyVisualTimeline(doc: Document, scene: Scene) {
  const timeline = scene?.background.html?.design?.visual_timeline;
  if (!Array.isArray(timeline) || !timeline.length) return;
  const nodes = Array.from(doc.querySelectorAll<HTMLElement>('.step-fragment,[data-step-start]'))
    .filter((node) => !node.matches('.mg-overlay,.subtitle-line'));
  nodes.forEach((node, index) => {
    const item = timeline[index];
    if (!item) return;
    const start = Number(item.start_seconds);
    if (Number.isFinite(start)) node.dataset.stepStart = String(Math.max(0, start));
    if (item.hold === false && item.end_seconds !== null && item.end_seconds !== undefined && item.end_seconds !== '') {
      const end = Number(item.end_seconds);
      if (Number.isFinite(end)) node.dataset.stepEnd = String(Math.max(0, end));
    } else {
      delete node.dataset.stepEnd;
    }
  });
}

function EmptyBackground() {
  return <div className="absolute inset-0 grid place-items-center bg-[radial-gradient(circle_at_35%_20%,rgba(243,199,95,.22),transparent_34%),linear-gradient(135deg,#f8efd8,#dfe8df)] text-black/55">等待生成 HTML 或图片背景</div>;
}
