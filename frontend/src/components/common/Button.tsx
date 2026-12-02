import React from 'react';

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'danger' | 'ghost' | 'outline';
  size?: 'sm' | 'md' | 'lg';
  children: React.ReactNode;
}

export function Button({
  variant = 'secondary',
  size = 'md',
  className = '',
  children,
  disabled,
  ...props
}: ButtonProps) {
  const base =
    'inline-flex items-center justify-center gap-2 font-medium rounded-md transition-colors focus:outline-none focus:ring-2 focus:ring-github-blue focus:ring-offset-2 focus:ring-offset-github-bg disabled:opacity-50 disabled:cursor-not-allowed cursor-pointer select-none';

  const sizes: Record<string, string> = {
    sm: 'px-3 py-1 text-xs h-7',
    md: 'px-4 py-1.5 text-sm h-8',
    lg: 'px-5 py-2 text-sm h-9',
  };

  const variants: Record<string, string> = {
    primary: 'bg-github-primaryButton hover:bg-github-primaryButtonHover text-github-primaryButtonText border border-github-primaryButton',
    secondary: 'bg-github-secondary text-github-text hover:bg-github-hover border border-github-border',
    danger: 'bg-github-danger text-white hover:bg-github-hover border border-github-danger',
    ghost: 'bg-transparent text-github-secondaryText hover:bg-github-secondary hover:text-github-text border border-transparent',
    outline: 'bg-transparent text-github-text hover:bg-github-secondary border border-github-border',
  };

  return (
    <button
      className={`${base} ${sizes[size]} ${variants[variant]} ${className}`}
      disabled={disabled}
      {...props}
    >
      {children}
    </button>
  );
}
