import type {TextareaHTMLAttributes} from 'react';
import {clsx} from 'clsx';

export function Textarea({className, ...props}: TextareaHTMLAttributes<HTMLTextAreaElement>) {
  return <textarea className={clsx('min-h-28 w-full resize-y rounded-xl border border-white/10 bg-black/20 px-3 py-2 text-sm leading-6 text-white outline-none focus:border-[var(--accent)]', className)} {...props} />;
}

