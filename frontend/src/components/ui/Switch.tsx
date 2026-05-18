export function Switch({checked, onChange}: {checked: boolean; onChange: (checked: boolean) => void}) {
  return (
    <button type="button" onClick={() => onChange(!checked)} className={`h-6 w-11 rounded-full p-1 transition ${checked ? 'bg-[var(--accent)]' : 'bg-white/14'}`}>
      <span className={`block h-4 w-4 rounded-full bg-white transition ${checked ? 'translate-x-5' : ''}`} />
    </button>
  );
}

