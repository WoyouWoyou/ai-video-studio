import type {SelectHTMLAttributes} from 'react';
import {clsx} from 'clsx';

export function Select({className, children, ...props}: SelectHTMLAttributes<HTMLSelectElement>) {
  return <select className={clsx('w-full rounded-xl border border-white/10 bg-[#171615] px-3 py-2 text-sm text-white outline-none focus:border-[var(--accent)]', className)} {...props}>{children}</select>;
}

