import {create} from 'zustand';

type PlayerState = {
  activeSceneId: string | null;
  isPlaying: boolean;
  currentTime: number;
  duration: number;
  setActiveScene: (id: string) => void;
  setCurrentTime: (time: number) => void;
  setDuration: (duration: number) => void;
  play: () => void;
  pause: () => void;
  toggle: () => void;
};

export const usePlayerStore = create<PlayerState>((set, get) => ({
  activeSceneId: null,
  isPlaying: false,
  currentTime: 0,
  duration: 3,
  setActiveScene: (id) => set({activeSceneId: id, currentTime: 0, isPlaying: false}),
  setCurrentTime: (currentTime) => set({currentTime}),
  setDuration: (duration) => set({duration}),
  play: () => set({isPlaying: true}),
  pause: () => set({isPlaying: false}),
  toggle: () => set({isPlaying: !get().isPlaying})
}));

