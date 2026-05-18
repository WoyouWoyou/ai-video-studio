import type {InputHTMLAttributes} from 'react';
import {clsx} from 'clsx';

export function Input({className, ...props}: InputHTMLAttributes<HTMLInputElement>) {
  return <input className={clsx('w-full rounded-xl border border-white/10 bg-black/20 px-3 py-2 text-sm text-white outline-none focus:border-[var(--accent)]', className)} {...props} />;
}

