import {useUiStore} from '../../store/useUiStore';

export function Toast() {
  const {toast, setToast} = useUiStore();
  if (!toast) return null;
  return <button onClick={() => setToast(null)} className="fixed bottom-5 left-1/2 z-50 -translate-x-1/2 rounded-2xl border border-white/10 bg-black/80 px-5 py-3 text-sm text-white shadow-2xl">{toast}</button>;
}

