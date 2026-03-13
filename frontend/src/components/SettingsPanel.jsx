import React, { useState, useEffect } from 'react';
import { getSettings, saveSettings, testProvider } from '../api/client';
import {
  X, Settings, Save, CheckCircle, XCircle, Loader2,
  Zap, Bot, Server, Eye, EyeOff
} from 'lucide-react';

const PROVIDERS = [
  {
    id: 'openai',
    name: 'OpenAI',
    icon: <Zap className="w-5 h-5" />,
    color: 'emerald',
    description: 'GPT-4o-mini, GPT-4o, GPT-3.5-turbo',
    models: ['gpt-4o-mini', 'gpt-4o', 'gpt-4-turbo', 'gpt-3.5-turbo'],
    needsKey: true,
  },
  {
    id: 'gemini',
    name: 'Google Gemini',
    icon: <Bot className="w-5 h-5" />,
    color: 'blue',
    description: 'Gemini Flash, Gemini Pro (kota aşılırsa model değiştirin)',
    models: ['gemini-2.0-flash-lite', 'gemini-2.0-flash', 'gemini-1.5-flash', 'gemini-1.5-pro', 'gemini-pro'],
    needsKey: true,
  },
  {
    id: 'ollama',
    name: 'Ollama (Lokal)',
    icon: <Server className="w-5 h-5" />,
    color: 'purple',
    description: 'Llama 3, Mistral, CodeLlama (Ücretsiz, sınırsız)',
    models: ['llama3', 'llama3.1', 'mistral', 'codellama', 'gemma2', 'phi3'],
    needsKey: false,
  },
];

const COLORS = {
  emerald: {
    selected: 'border-emerald-500 bg-emerald-500/10',
    ring: 'ring-emerald-500/30',
    text: 'text-emerald-400',
    badge: 'bg-emerald-600/20 text-emerald-400',
  },
  blue: {
    selected: 'border-blue-500 bg-blue-500/10',
    ring: 'ring-blue-500/30',
    text: 'text-blue-400',
    badge: 'bg-blue-600/20 text-blue-400',
  },
  purple: {
    selected: 'border-purple-500 bg-purple-500/10',
    ring: 'ring-purple-500/30',
    text: 'text-purple-400',
    badge: 'bg-purple-600/20 text-purple-400',
  },
};

export default function SettingsPanel({ isOpen, onClose }) {
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [testing, setTesting] = useState(false);
  const [testResult, setTestResult] = useState(null);
  const [showKeys, setShowKeys] = useState({});

  const [selectedProvider, setSelectedProvider] = useState('openai');
  const [openaiKey, setOpenaiKey] = useState('');
  const [openaiModel, setOpenaiModel] = useState('gpt-4o-mini');
  const [geminiKey, setGeminiKey] = useState('');
  const [geminiModel, setGeminiModel] = useState('gemini-2.0-flash');
  const [ollamaUrl, setOllamaUrl] = useState('http://localhost:11434');
  const [ollamaModel, setOllamaModel] = useState('llama3');

  const [openaiKeySet, setOpenaiKeySet] = useState(false);
  const [geminiKeySet, setGeminiKeySet] = useState(false);

  useEffect(() => {
    if (isOpen) {
      loadSettings();
    }
  }, [isOpen]);

  const loadSettings = async () => {
    setLoading(true);
    try {
      const data = await getSettings();
      setSelectedProvider(data.ai_provider || 'openai');
      setOpenaiModel(data.openai_model || 'gpt-4o-mini');
      setGeminiModel(data.gemini_model || 'gemini-2.0-flash');
      setOllamaUrl(data.ollama_base_url || 'http://localhost:11434');
      setOllamaModel(data.ollama_model || 'llama3');
      setOpenaiKeySet(data.openai_api_key_set);
      setGeminiKeySet(data.gemini_api_key_set);
    } catch (err) {
      console.error('Ayarlar yüklenemedi:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    setSaving(true);
    setTestResult(null);
    try {
      const payload = {
        ai_provider: selectedProvider,
        openai_model: openaiModel,
        gemini_model: geminiModel,
        ollama_base_url: ollamaUrl,
        ollama_model: ollamaModel,
      };
      if (openaiKey) payload.openai_api_key = openaiKey;
      if (geminiKey) payload.gemini_api_key = geminiKey;

      const result = await saveSettings(payload);
      setOpenaiKeySet(result.openai_api_key_set);
      setGeminiKeySet(result.gemini_api_key_set);
      setOpenaiKey('');
      setGeminiKey('');
      setTestResult({ success: true, message: 'Ayarlar kaydedildi!' });
    } catch (err) {
      setTestResult({ success: false, message: 'Ayarlar kaydedilemedi' });
    } finally {
      setSaving(false);
    }
  };

  const handleTest = async () => {
    setTesting(true);
    setTestResult(null);
    try {
      const payload = { ai_provider: selectedProvider };
      if (selectedProvider === 'openai' && openaiKey) payload.openai_api_key = openaiKey;
      if (selectedProvider === 'gemini' && geminiKey) payload.gemini_api_key = geminiKey;
      if (selectedProvider === 'ollama') payload.ollama_base_url = ollamaUrl;

      const result = await testProvider(payload);
      setTestResult(result);
    } catch (err) {
      setTestResult({ success: false, message: err.response?.data?.detail || 'Test başarısız' });
    } finally {
      setTesting(false);
    }
  };

  const toggleShowKey = (key) => {
    setShowKeys(prev => ({ ...prev, [key]: !prev[key] }));
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center">
      {/* Backdrop */}
      <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" onClick={onClose} />

      {/* Modal */}
      <div className="relative w-full max-w-2xl mx-4 bg-gray-900 border border-gray-700 rounded-2xl shadow-2xl max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="sticky top-0 z-10 flex items-center justify-between p-6 pb-4 bg-gray-900 border-b border-gray-800 rounded-t-2xl">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-xl bg-purple-600/20">
              <Settings className="w-5 h-5 text-purple-400" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-gray-100">AI Ayarları</h2>
              <p className="text-sm text-gray-500">Provider seçin ve API key yapıştırın</p>
            </div>
          </div>
          <button onClick={onClose} className="p-2 rounded-lg hover:bg-gray-800 transition-colors">
            <X className="w-5 h-5 text-gray-400" />
          </button>
        </div>

        {loading ? (
          <div className="flex items-center justify-center py-20">
            <Loader2 className="w-8 h-8 text-purple-400 animate-spin" />
          </div>
        ) : (
          <div className="p-6 space-y-6">
            {/* Provider Selection */}
            <div>
              <label className="block text-sm font-semibold text-gray-300 mb-3">
                AI Provider Seçin
              </label>
              <div className="grid grid-cols-3 gap-3">
                {PROVIDERS.map(p => {
                  const colors = COLORS[p.color];
                  const isSelected = selectedProvider === p.id;
                  const keyReady = p.id === 'openai' ? openaiKeySet : p.id === 'gemini' ? geminiKeySet : true;

                  return (
                    <button
                      key={p.id}
                      onClick={() => setSelectedProvider(p.id)}
                      className={`relative p-4 rounded-xl border-2 transition-all text-left ${
                        isSelected
                          ? `${colors.selected} ring-2 ${colors.ring}`
                          : 'border-gray-700 bg-gray-800/50 hover:border-gray-600'
                      }`}
                    >
                      <div className={`mb-2 ${isSelected ? colors.text : 'text-gray-400'}`}>
                        {p.icon}
                      </div>
                      <div className="text-sm font-semibold text-gray-200">{p.name}</div>
                      <div className="text-xs text-gray-500 mt-1">{p.description}</div>
                      {keyReady && (
                        <span className={`absolute top-2 right-2 text-xs px-1.5 py-0.5 rounded-full ${colors.badge}`}>
                          <CheckCircle className="w-3 h-3 inline -mt-0.5" /> Hazır
                        </span>
                      )}
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Provider-specific settings */}
            <div className="rounded-xl border border-gray-700 bg-gray-800/30 p-5 space-y-4">
              {selectedProvider === 'openai' && (
                <>
                  <h3 className="text-sm font-semibold text-emerald-400 flex items-center gap-2">
                    <Zap className="w-4 h-4" /> OpenAI Ayarları
                  </h3>
                  <div>
                    <label className="block text-xs text-gray-400 mb-1.5">API Key</label>
                    <div className="relative">
                      <input
                        type={showKeys.openai ? 'text' : 'password'}
                        value={openaiKey}
                        onChange={(e) => setOpenaiKey(e.target.value)}
                        placeholder={openaiKeySet ? '••••••• (zaten kayıtlı, değiştirmek için yeni key girin)' : 'sk-... API anahtarınızı yapıştırın'}
                        className="w-full bg-gray-900 border border-gray-600 rounded-lg px-4 py-2.5 pr-10
                                   text-sm text-gray-200 placeholder-gray-500
                                   focus:border-emerald-500 focus:outline-none focus:ring-1 focus:ring-emerald-500/30
                                   font-mono"
                      />
                      <button
                        type="button"
                        onClick={() => toggleShowKey('openai')}
                        className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-300"
                      >
                        {showKeys.openai ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                      </button>
                    </div>
                  </div>
                  <div>
                    <label className="block text-xs text-gray-400 mb-1.5">Model</label>
                    <select
                      value={openaiModel}
                      onChange={(e) => setOpenaiModel(e.target.value)}
                      className="w-full bg-gray-900 border border-gray-600 rounded-lg px-4 py-2.5 text-sm text-gray-200
                                 focus:border-emerald-500 focus:outline-none"
                    >
                      {PROVIDERS[0].models.map(m => (
                        <option key={m} value={m}>{m}</option>
                      ))}
                    </select>
                  </div>
                </>
              )}

              {selectedProvider === 'gemini' && (
                <>
                  <h3 className="text-sm font-semibold text-blue-400 flex items-center gap-2">
                    <Bot className="w-4 h-4" /> Google Gemini Ayarları
                  </h3>
                  <div>
                    <label className="block text-xs text-gray-400 mb-1.5">API Key</label>
                    <div className="relative">
                      <input
                        type={showKeys.gemini ? 'text' : 'password'}
                        value={geminiKey}
                        onChange={(e) => setGeminiKey(e.target.value)}
                        placeholder={geminiKeySet ? '••••••• (zaten kayıtlı, değiştirmek için yeni key girin)' : 'API anahtarınızı yapıştırın'}
                        className="w-full bg-gray-900 border border-gray-600 rounded-lg px-4 py-2.5 pr-10
                                   text-sm text-gray-200 placeholder-gray-500
                                   focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500/30
                                   font-mono"
                      />
                      <button
                        type="button"
                        onClick={() => toggleShowKey('gemini')}
                        className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-300"
                      >
                        {showKeys.gemini ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                      </button>
                    </div>
                  </div>
                  <div>
                    <label className="block text-xs text-gray-400 mb-1.5">Model</label>
                    <select
                      value={geminiModel}
                      onChange={(e) => setGeminiModel(e.target.value)}
                      className="w-full bg-gray-900 border border-gray-600 rounded-lg px-4 py-2.5 text-sm text-gray-200
                                 focus:border-blue-500 focus:outline-none"
                    >
                      {PROVIDERS[1].models.map(m => (
                        <option key={m} value={m}>{m}</option>
                      ))}
                    </select>
                  </div>
                </>
              )}

              {selectedProvider === 'ollama' && (
                <>
                  <h3 className="text-sm font-semibold text-purple-400 flex items-center gap-2">
                    <Server className="w-4 h-4" /> Ollama Ayarları
                  </h3>
                  <div>
                    <label className="block text-xs text-gray-400 mb-1.5">Sunucu URL</label>
                    <input
                      type="text"
                      value={ollamaUrl}
                      onChange={(e) => setOllamaUrl(e.target.value)}
                      placeholder="http://localhost:11434"
                      className="w-full bg-gray-900 border border-gray-600 rounded-lg px-4 py-2.5
                                 text-sm text-gray-200 placeholder-gray-500
                                 focus:border-purple-500 focus:outline-none focus:ring-1 focus:ring-purple-500/30
                                 font-mono"
                    />
                  </div>
                  <div>
                    <label className="block text-xs text-gray-400 mb-1.5">Model</label>
                    <select
                      value={ollamaModel}
                      onChange={(e) => setOllamaModel(e.target.value)}
                      className="w-full bg-gray-900 border border-gray-600 rounded-lg px-4 py-2.5 text-sm text-gray-200
                                 focus:border-purple-500 focus:outline-none"
                    >
                      {PROVIDERS[2].models.map(m => (
                        <option key={m} value={m}>{m}</option>
                      ))}
                    </select>
                  </div>
                  <p className="text-xs text-gray-500">
                    Ollama bilgisayarınızda çalışmalı. Terminalde: <code className="text-purple-400">ollama serve</code> ve <code className="text-purple-400">ollama pull llama3</code>
                  </p>
                </>
              )}
            </div>

            {/* Test Result */}
            {testResult && (
              <div className={`flex items-center gap-2 p-3 rounded-lg text-sm ${
                testResult.success
                  ? 'bg-emerald-900/20 border border-emerald-700/30 text-emerald-400'
                  : 'bg-red-900/20 border border-red-700/30 text-red-400'
              }`}>
                {testResult.success
                  ? <CheckCircle className="w-4 h-4 shrink-0" />
                  : <XCircle className="w-4 h-4 shrink-0" />
                }
                {testResult.message}
              </div>
            )}

            {/* Actions */}
            <div className="flex items-center gap-3 pt-2">
              <button
                onClick={handleSave}
                disabled={saving}
                className="flex-1 flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl
                           bg-purple-600 hover:bg-purple-500 text-white font-medium text-sm
                           transition-all disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {saving ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
                {saving ? 'Kaydediliyor...' : 'Kaydet'}
              </button>
              <button
                onClick={handleTest}
                disabled={testing}
                className="flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl
                           bg-gray-700 hover:bg-gray-600 text-gray-200 font-medium text-sm
                           transition-all disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {testing ? <Loader2 className="w-4 h-4 animate-spin" /> : <Zap className="w-4 h-4" />}
                {testing ? 'Test ediliyor...' : 'Bağlantıyı Test Et'}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
