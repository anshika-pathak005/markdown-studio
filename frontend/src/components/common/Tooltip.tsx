import React, { useEffect, useState, useRef } from 'react';

interface TooltipState {
  visible: boolean;
  text: string;
  x: number;
  y: number;
  position: 'top' | 'bottom';
}

export function GlobalTooltip() {
  const [tooltip, setTooltip] = useState<TooltipState>({
    visible: false,
    text: '',
    x: 0,
    y: 0,
    position: 'top',
  });

  const timerRef = useRef<any>(null);

  useEffect(() => {
    const handleMouseOver = (e: MouseEvent) => {
      const target = (e.target as HTMLElement).closest('[data-tooltip], [title]') as HTMLElement | null;
      if (!target) {
        setTooltip((prev) => ({ ...prev, visible: false }));
        if (timerRef.current) clearTimeout(timerRef.current);
        return;
      }

      // Convert standard native 'title' attribute to 'data-tooltip' so native Windows tooltip never shows
      let tooltipText = target.getAttribute('data-tooltip');
      const nativeTitle = target.getAttribute('title');
      if (nativeTitle) {
        tooltipText = nativeTitle;
        target.setAttribute('data-tooltip', nativeTitle);
        target.removeAttribute('title');
      }

      if (!tooltipText || !tooltipText.trim()) {
        setTooltip((prev) => ({ ...prev, visible: false }));
        return;
      }

      if (timerRef.current) clearTimeout(timerRef.current);

      // Brief delay to feel smooth and intentional
      timerRef.current = setTimeout(() => {
        const rect = target.getBoundingClientRect();
        const tooltipX = rect.left + rect.width / 2;
        // Position on top unless there isn't enough room (< 36px from top)
        const showBelow = rect.top < 40;
        const tooltipY = showBelow ? rect.bottom + 6 : rect.top - 6;

        setTooltip({
          visible: true,
          text: tooltipText!,
          x: tooltipX,
          y: tooltipY,
          position: showBelow ? 'bottom' : 'top',
        });
      }, 150);
    };

    const handleMouseOut = (e: MouseEvent) => {
      const target = e.target as HTMLElement;
      if (target.closest('[data-tooltip]')) {
        if (timerRef.current) clearTimeout(timerRef.current);
        setTooltip((prev) => ({ ...prev, visible: false }));
      }
    };

    const handleScrollOrClick = () => {
      if (timerRef.current) clearTimeout(timerRef.current);
      setTooltip((prev) => ({ ...prev, visible: false }));
    };

    document.addEventListener('mouseover', handleMouseOver);
    document.addEventListener('mouseout', handleMouseOut);
    document.addEventListener('scroll', handleScrollOrClick, true);
    document.addEventListener('click', handleScrollOrClick, true);

    return () => {
      document.removeEventListener('mouseover', handleMouseOver);
      document.removeEventListener('mouseout', handleMouseOut);
      document.removeEventListener('scroll', handleScrollOrClick, true);
      document.removeEventListener('click', handleScrollOrClick, true);
      if (timerRef.current) clearTimeout(timerRef.current);
    };
  }, []);

  if (!tooltip.visible || !tooltip.text) return null;

  return (
    <div
      className={`fixed z-[99999] pointer-events-none transition-opacity duration-150 transform -translate-x-1/2 ${
        tooltip.position === 'top' ? '-translate-y-full' : 'translate-y-0'
      }`}
      style={{ left: `${tooltip.x}px`, top: `${tooltip.y}px` }}
    >
      <div className="bg-github-cardHover text-github-text border border-github-border text-[11px] font-medium px-2 py-1 rounded-md shadow-xl whitespace-nowrap leading-tight">
        {tooltip.text}
      </div>
    </div>
  );
}

interface TooltipProps {
  content: string;
  children: React.ReactElement;
  className?: string;
}

export function Tooltip({ content, children }: TooltipProps) {
  return React.cloneElement(children, {
    'data-tooltip': content,
  });
}
