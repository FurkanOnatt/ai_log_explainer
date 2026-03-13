import React from 'react';

const SEVERITY_STYLES = {
  CRITICAL: 'bg-red-600/20 text-red-400 border-red-500/30',
  ERROR: 'bg-orange-600/20 text-orange-400 border-orange-500/30',
  WARNING: 'bg-yellow-600/20 text-yellow-400 border-yellow-500/30',
  INFO: 'bg-blue-600/20 text-blue-400 border-blue-500/30',
  DEBUG: 'bg-gray-600/20 text-gray-400 border-gray-500/30',
};

const SEVERITY_DOTS = {
  CRITICAL: 'bg-red-500',
  ERROR: 'bg-orange-500',
  WARNING: 'bg-yellow-500',
  INFO: 'bg-blue-500',
  DEBUG: 'bg-gray-500',
};

export default function SeverityBadge({ level, size = 'md' }) {
  const style = SEVERITY_STYLES[level] || SEVERITY_STYLES.INFO;
  const dot = SEVERITY_DOTS[level] || SEVERITY_DOTS.INFO;

  const sizeClasses = size === 'sm'
    ? 'text-xs px-2 py-0.5'
    : 'text-sm px-3 py-1';

  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full border font-medium ${style} ${sizeClasses}`}>
      <span className={`w-2 h-2 rounded-full ${dot} animate-pulse`}></span>
      {level}
    </span>
  );
}
