import type {WordTimestamp} from '../types/plan';

export function activeWord(words: WordTimestamp[], time: number) {
  return words.findIndex((word) => time >= word.start && time <= word.end);
}

