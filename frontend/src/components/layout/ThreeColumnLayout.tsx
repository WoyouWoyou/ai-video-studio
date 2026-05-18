import type {ReactNode} from 'react';

export function ThreeColumnLayout({left, center, right}: {left: ReactNode; center: ReactNode; right: ReactNode}) {
  return (
    <div className="grid h-[calc(100vh-64px)] min-h-0 grid-cols-[330px_minmax(480px,1fr)_390px] overflow-hidden">
      <aside className="min-h-0 overflow-hidden border-r border-white/10 bg-black/20">{left}</aside>
      <main className="min-h-0 min-w-0 overflow-hidden bg-[#121110]">{center}</main>
      <aside className="min-h-0 overflow-hidden border-l border-white/10 bg-black/20">{right}</aside>
    </div>
  );
}
