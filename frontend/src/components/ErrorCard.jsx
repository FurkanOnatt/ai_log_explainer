import React from 'react';
import SeverityBadge from './SeverityBadge';
import AIExplanation from './AIExplanation';

export default function ErrorCard({ entry, provider }) {
  return (
    <div className="rounded-xl border border-gray-700/50 bg-gray-900/50 p-4 hover:border-gray-600/50 transition-all">
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-3 mb-2">
            <SeverityBadge level={entry.level} size="sm" />
            {entry.timestamp && (
              <span className="text-xs text-gray-500 font-mono">{entry.timestamp}</span>
            )}
            {entry.source && (
              <span className="text-xs text-gray-500 bg-gray-800 px-2 py-0.5 rounded">
                {entry.source}
              </span>
            )}
            <span className="text-xs text-gray-600">Satır #{entry.line_number}</span>
          </div>
          <p className="text-sm text-gray-200 font-mono break-all leading-relaxed">
            {entry.message}
          </p>
        </div>
      </div>

      <AIExplanation entryId={entry.id} provider={provider} />
    </div>
  );
}
