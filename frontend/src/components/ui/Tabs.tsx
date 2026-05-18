import type {ReactNode} from 'react';

export function TabButton({active, children, onClick}: {active: boolean; children: ReactNode; onClick: () => void}) {
  return <button onClick={onClick} className={`rounded-xl px-3 py-2 text-sm font-semibold transition ${active ? 'bg-white text-black' : 'bg-white/8 text-white/70 hover:text-white'}`}>{children}</button>;
}

