import type {ButtonHTMLAttributes} from 'react';
import {clsx} from 'clsx';

export function Button({className, ...props}: ButtonHTMLAttributes<HTMLButtonElement>) {
  return <button className={clsx('rounded-xl border border-white/10 bg-white/10 px-4 py-2 text-sm font-semibold text-white transition hover:bg-white/16 disabled:cursor-not-allowed disabled:opacity-45', className)} {...props} />;
}

