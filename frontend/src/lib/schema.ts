import {z} from 'zod';

export const wordTimestampSchema = z.object({text: z.string(), start: z.number(), end: z.number()});
export const narrationSegmentSchema = z.object({
  segment_id: z.string(),
  headline: z.string().nullable().optional(),
  voiceover_text: z.string(),
  start_seconds: z.number().nullable().optional()
});

export const mgOverlaySchema = z.object({
  overlay_id: z.string(),
  type: z.string(),
  enabled: z.boolean(),
  segment_id: z.string().nullable().optional(),
  reveal_at_seconds: z.number().nullable().optional(),
  duration_seconds: z.number().nullable().optional(),
  exit_at_seconds: z.number().nullable().optional(),
  position: z.object({
    preset: z.string(),
    offset_x: z.number(),
    offset_y: z.number(),
    width_px: z.number().nullable().optional(),
    height_px: z.number().nullable().optional()
  }),
  content: z.object({
    title: z.string().nullable().optional(),
    body: z.string().nullable().optional(),
    icon: z.string().nullable().optional(),
    chips: z.array(z.string())
  }),
  style: z.object({
    opacity: z.number(),
    background: z.string(),
    text_color: z.string(),
    border_radius_px: z.number(),
    padding_px: z.number(),
    blur_backdrop: z.boolean(),
    accent_color: z.string()
  }),
  motion: z.object({
    enter: z.string(),
    exit: z.string(),
    enter_duration: z.number(),
    exit_duration: z.number()
  })
});

export const sceneSchema = z.object({
  scene_id: z.string(),
  scene_title: z.string(),
  scene_kicker: z.string().nullable().optional(),
  scene_summary: z.string().nullable().optional(),
  page_label: z.string().nullable().optional(),
  background: z.any(),
  narration_text: z.string(),
  narration_segments: z.array(narrationSegmentSchema),
  tts_config: z.any(),
  audio: z.object({
    asset_path: z.string().nullable().optional(),
    duration_seconds: z.number().nullable().optional(),
    word_timestamps: z.array(wordTimestampSchema),
    generated_at: z.string().nullable().optional(),
    tts_signature: z.string().nullable().optional()
  }),
  subtitle_config: z.any(),
  mg_overlays: z.array(mgOverlaySchema),
  scene_start_seconds: z.number().nullable().optional(),
  scene_duration_seconds: z.number().nullable().optional()
});

export const scriptReviewSceneSchema = z.object({
  index: z.number(),
  title: z.string(),
  kicker: z.string().nullable().optional(),
  summary: z.string(),
  source_material: z.string().optional().default(''),
  narration_text: z.string(),
  target_duration_seconds: z.number(),
  segments: z.array(z.record(z.string())),
  information_pool: z.array(z.string()).optional().default([]),
  presentation_plan: z.array(z.string()).optional().default([]),
  html_layout: z.string(),
  html_direction: z.string(),
  mg_title: z.string(),
  mg_body: z.string()
});

export const scriptReviewDraftSchema = z.object({
  draft_id: z.string(),
  status: z.string(),
  source: z.string(),
  replace: z.boolean(),
  script: z.string(),
  direction: z.string(),
  model: z.string().nullable().optional(),
  theme: z.string(),
  outline_markdown: z.string(),
  review_notes: z.array(z.string()),
  scenes: z.array(scriptReviewSceneSchema),
  created_at: z.string()
});

export const planSchema = z.object({
  schema_version: z.literal(2),
  global_settings: z.any(),
  scenes: z.array(sceneSchema),
  script_review_draft: scriptReviewDraftSchema.nullable().optional()
});
