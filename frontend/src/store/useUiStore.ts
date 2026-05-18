import {create} from 'zustand';

type UiState = {
  toast: string | null;
  setToast: (toast: string | null) => void;
};

export const useUiStore = create<UiState>((set) => ({
  toast: null,
  setToast: (toast) => set({toast})
}));

