import type {z} from 'zod';
import type {mgOverlaySchema, narrationSegmentSchema, planSchema, sceneSchema, scriptReviewDraftSchema, scriptReviewSceneSchema, wordTimestampSchema} from '../lib/schema';

export type Plan = z.infer<typeof planSchema>;
export type Scene = z.infer<typeof sceneSchema>;
export type MgOverlay = z.infer<typeof mgOverlaySchema>;
export type NarrationSegment = z.infer<typeof narrationSegmentSchema>;
export type WordTimestamp = z.infer<typeof wordTimestampSchema>;
export type ScriptReviewDraft = z.infer<typeof scriptReviewDraftSchema>;
export type ScriptReviewScene = z.infer<typeof scriptReviewSceneSchema>;
