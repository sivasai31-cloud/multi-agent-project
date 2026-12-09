import type { ReactNode } from 'react';

interface GlassPanelProps {
  children: ReactNode;
  variant?: 'light' | 'dark';
  className?: string;
}

export function GlassPanel({ children, variant = 'light', className = '' }: GlassPanelProps) {
  const base = variant === 'dark' ? 'glass-dark text-white' : 'glass-light text-[#101C2C]';
  return <div className={`rounded-[20px] ${base} ${className}`}>{children}</div>;
}
