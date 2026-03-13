import React, { useState, useEffect } from 'react';
import LogUploader from './components/LogUploader';
import LogDashboard from './components/LogDashboard';
import SettingsPanel from './components/SettingsPanel';
import { listLogs } from './api/client';
import { Terminal, FileText, Clock, Settings } from 'lucide-react';

export default function App() {
  const [currentLog, setCurrentLog] = useState(null);
  const [recentLogs, setRecentLogs] = useState([]);
  const [settingsOpen, setSettingsOpen] = useState(false);

  useEffect(() => {
    loadRecentLogs();
  }, []);

  const loadRecentLogs = async () => {
    try {
      const logs = await listLogs();
      setRecentLogs(logs);
    } catch (err) {
      // API not ready yet
    }
  };

  const handleUploadComplete = (result) => {
    setCurrentLog(result);
    loadRecentLogs();
  };

  const handleBack = () => {
    setCurrentLog(null);
    loadRecentLogs();
  };

  const handleSelectLog = (log) => {
    setCurrentLog(log);
  };

  if (currentLog) {
    return (
      <div className="min-h-screen bg-gray-950">
        <div className="max-w-6xl mx-auto px-6 py-8">
          <LogDashboard logData={currentLog} onBack={handleBack} onOpenSettings={() => setSettingsOpen(true)} />
        </div>
        <SettingsPanel isOpen={settingsOpen} onClose={() => setSettingsOpen(false)} />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-950">
      <div className="max-w-4xl mx-auto px-6 py-12">
        {/* Top Bar */}
        <div className="flex justify-end mb-4">
          <button
            onClick={() => setSettingsOpen(true)}
            className="flex items-center gap-2 px-4 py-2 rounded-xl
                       bg-gray-800 border border-gray-700 hover:border-purple-500/50
                       hover:bg-gray-800/80 transition-all text-sm text-gray-300 hover:text-purple-300"
          >
            <Settings className="w-4 h-4" />
            AI Ayarları
          </button>
        </div>

        {/* Hero */}
        <div className="text-center mb-12">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-purple-600/20 border border-purple-500/30 mb-6">
            <Terminal className="w-8 h-8 text-purple-400" />
          </div>
          <h1 className="text-4xl font-bold bg-gradient-to-r from-purple-400 via-pink-400 to-red-400 bg-clip-text text-transparent">
            AI Log Explainer
          </h1>
          <p className="text-gray-400 mt-3 text-lg">
            Log dosyalarını yükle, kritik hataları bul, AI ile &quot;ne oldu, ne yapılmalı&quot; açıklaması al
          </p>
        </div>

        {/* Upload Area */}
        <LogUploader onUploadComplete={handleUploadComplete} />

        {/* Recent Logs */}
        {recentLogs.length > 0 && (
          <div className="mt-12">
            <h2 className="text-lg font-semibold text-gray-300 mb-4 flex items-center gap-2">
              <Clock className="w-5 h-5 text-gray-500" />
              Son Yüklenen Loglar
            </h2>
            <div className="space-y-2">
              {recentLogs.map(log => (
                <button
                  key={log.id}
                  onClick={() => handleSelectLog(log)}
                  className="w-full flex items-center justify-between p-4 rounded-xl
                             bg-gray-900/50 border border-gray-800 hover:border-gray-600
                             transition-all text-left group"
                >
                  <div className="flex items-center gap-3">
                    <FileText className="w-5 h-5 text-gray-500 group-hover:text-purple-400 transition-colors" />
                    <div>
                      <p className="text-sm font-medium text-gray-200">{log.filename}</p>
                      <p className="text-xs text-gray-500">
                        {log.log_type} &middot; {log.total_lines} satır &middot;{' '}
                        {new Date(log.uploaded_at).toLocaleDateString('tr-TR')}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-3 text-xs">
                    {log.critical_count > 0 && (
                      <span className="px-2 py-1 rounded bg-red-600/20 text-red-400">
                        {log.critical_count} kritik
                      </span>
                    )}
                    {log.error_count > 0 && (
                      <span className="px-2 py-1 rounded bg-orange-600/20 text-orange-400">
                        {log.error_count} hata
                      </span>
                    )}
                    {log.warning_count > 0 && (
                      <span className="px-2 py-1 rounded bg-yellow-600/20 text-yellow-400">
                        {log.warning_count} uyarı
                      </span>
                    )}
                  </div>
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Footer */}
        <div className="mt-16 text-center text-xs text-gray-600">
          OpenAI / Google Gemini / Ollama destekli &middot; Tüm log türleri
        </div>
      </div>

      <SettingsPanel isOpen={settingsOpen} onClose={() => setSettingsOpen(false)} />
    </div>
  );
}
