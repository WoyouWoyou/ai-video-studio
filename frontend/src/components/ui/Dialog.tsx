import type {ReactNode} from 'react';

export function Dialog({open, children}: {open: boolean; children: ReactNode}) {
  if (!open) return null;
  return <div className="fixed inset-0 z-50 grid place-items-center bg-black/70"><div className="glass w-[560px] rounded-3xl p-6">{children}</div></div>;
}

