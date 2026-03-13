import React, { useState } from 'react';
import { explainEntry } from '../api/client';
import { Sparkles, AlertTriangle, Lightbulb, Wrench, Loader2 } from 'lucide-react';

export default function AIExplanation({ entryId, provider }) {
  const [explanation, setExplanation] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [expanded, setExpanded] = useState(false);

  const handleExplain = async () => {
    if (explanation) {
      setExpanded(!expanded);
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const data = await explainEntry(entryId, provider);
      setExplanation(data);
      setExpanded(true);
    } catch (err) {
      setError(err.response?.data?.detail || 'AI bağlantısı kurulamadı');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mt-2">
      <button
        onClick={handleExplain}
        disabled={loading}
        className="inline-flex items-center gap-2 px-3 py-1.5 rounded-lg text-sm font-medium
                   bg-purple-600/20 text-purple-300 border border-purple-500/30
                   hover:bg-purple-600/30 hover:text-purple-200 transition-all
                   disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {loading ? (
          <Loader2 className="w-4 h-4 animate-spin" />
        ) : (
          <Sparkles className="w-4 h-4" />
        )}
        {loading ? 'AI Analiz Ediyor...' : explanation ? (expanded ? 'Gizle' : 'Göster') : 'AI ile Açıkla'}
      </button>

      {error && (
        <div className="mt-2 p-3 rounded-lg bg-red-900/20 border border-red-700/30 text-red-400 text-sm">
          {error}
        </div>
      )}

      {explanation && expanded && (
        <div className="mt-3 space-y-3 animate-in fade-in duration-300">
          {/* Ne Oldu */}
          <div className="p-4 rounded-xl bg-gray-800/50 border border-gray-700/50">
            <div className="flex items-center gap-2 text-red-400 font-semibold mb-2">
              <AlertTriangle className="w-4 h-4" />
              Ne Oldu?
            </div>
            <p className="text-gray-300 text-sm leading-relaxed whitespace-pre-wrap">
              {explanation.what_happened}
            </p>
          </div>

          {/* Neden Oldu */}
          <div className="p-4 rounded-xl bg-gray-800/50 border border-gray-700/50">
            <div className="flex items-center gap-2 text-yellow-400 font-semibold mb-2">
              <Lightbulb className="w-4 h-4" />
              Neden Oldu?
            </div>
            <p className="text-gray-300 text-sm leading-relaxed whitespace-pre-wrap">
              {explanation.why_happened}
            </p>
          </div>

          {/* Ne Yapılmalı */}
          <div className="p-4 rounded-xl bg-gray-800/50 border border-gray-700/50">
            <div className="flex items-center gap-2 text-green-400 font-semibold mb-2">
              <Wrench className="w-4 h-4" />
              Ne Yapılmalı?
            </div>
            <p className="text-gray-300 text-sm leading-relaxed whitespace-pre-wrap">
              {explanation.what_to_do}
            </p>
          </div>

          {explanation.cached && (
            <p className="text-xs text-gray-500 italic">
              Önbellekten yüklendi ({explanation.provider})
            </p>
          )}
        </div>
      )}
    </div>
  );
}
