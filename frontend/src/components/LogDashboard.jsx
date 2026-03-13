import React, { useState, useEffect } from 'react';
import { getLogDetail, getLogErrors, getProviders } from '../api/client';
import ErrorCard from './ErrorCard';
import SeverityBadge from './SeverityBadge';
import {
  AlertTriangle, FileText, ArrowLeft, Filter,
  BarChart3, Shield, AlertOctagon, Info, Settings
} from 'lucide-react';

export default function LogDashboard({ logData, onBack, onOpenSettings }) {
  const [entries, setEntries] = useState([]);
  const [allEntries, setAllEntries] = useState([]);
  const [filter, setFilter] = useState('ALL');
  const [providers, setProviders] = useState([]);
  const [selectedProvider, setSelectedProvider] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, [logData.id]);

  const loadData = async () => {
    setLoading(true);
    try {
      const [detail, provList] = await Promise.all([
        getLogDetail(logData.id),
        getProviders(),
      ]);

      const errorEntries = detail.entries.filter(
        e => ['CRITICAL', 'ERROR', 'WARNING'].includes(e.level)
      );
      setAllEntries(errorEntries);
      setEntries(errorEntries);
      setProviders(provList);

      const defaultProv = provList.find(p => p.is_default && p.available);
      if (defaultProv) setSelectedProvider(defaultProv.name);
    } catch (err) {
      console.error('Veri yüklenirken hata:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (filter === 'ALL') {
      setEntries(allEntries);
    } else {
      setEntries(allEntries.filter(e => e.level === filter));
    }
  }, [filter, allEntries]);

  const stats = {
    critical: logData.critical_count || 0,
    error: logData.error_count || 0,
    warning: logData.warning_count || 0,
    total: logData.total_lines || 0,
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <button
            onClick={onBack}
            className="p-2 rounded-lg bg-gray-800 hover:bg-gray-700 transition-colors"
          >
            <ArrowLeft className="w-5 h-5" />
          </button>
          <div>
            <h2 className="text-xl font-bold flex items-center gap-2">
              <FileText className="w-5 h-5 text-purple-400" />
              {logData.filename}
            </h2>
            <p className="text-sm text-gray-500 mt-0.5">
              {logData.log_type} format &middot; {stats.total} satır
            </p>
          </div>
        </div>

        {/* AI Provider Selector + Settings */}
        <div className="flex items-center gap-3">
          <span className="text-sm text-gray-400">AI Provider:</span>
          <select
            value={selectedProvider || ''}
            onChange={(e) => setSelectedProvider(e.target.value)}
            className="bg-gray-800 border border-gray-700 text-gray-200 rounded-lg px-3 py-1.5 text-sm
                       focus:border-purple-500 focus:outline-none"
          >
            {providers.map(p => (
              <option key={p.name} value={p.name} disabled={!p.available}>
                {p.name} {p.available ? '' : '(kullanılamıyor)'}
              </option>
            ))}
          </select>
          <button
            onClick={onOpenSettings}
            className="p-2 rounded-lg bg-gray-800 border border-gray-700 hover:border-purple-500/50
                       hover:bg-gray-700 transition-all text-gray-400 hover:text-purple-300"
            title="AI Ayarları"
          >
            <Settings className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-4 gap-4">
        <StatCard
          icon={<AlertOctagon className="w-5 h-5" />}
          label="Kritik"
          value={stats.critical}
          color="red"
        />
        <StatCard
          icon={<AlertTriangle className="w-5 h-5" />}
          label="Hata"
          value={stats.error}
          color="orange"
        />
        <StatCard
          icon={<Shield className="w-5 h-5" />}
          label="Uyarı"
          value={stats.warning}
          color="yellow"
        />
        <StatCard
          icon={<BarChart3 className="w-5 h-5" />}
          label="Toplam Satır"
          value={stats.total}
          color="blue"
        />
      </div>

      {/* Error Groups Summary */}
      {logData.error_groups && logData.error_groups.length > 0 && (
        <div className="rounded-xl bg-gray-900/50 border border-gray-700/50 p-4">
          <h3 className="text-sm font-semibold text-gray-300 mb-3 flex items-center gap-2">
            <BarChart3 className="w-4 h-4 text-purple-400" />
            Hata Grupları (Benzer hatalar)
          </h3>
          <div className="space-y-2">
            {logData.error_groups.slice(0, 5).map((g, i) => (
              <div key={i} className="flex items-center justify-between text-sm py-2 px-3 rounded-lg bg-gray-800/50">
                <div className="flex items-center gap-3 flex-1 min-w-0">
                  <SeverityBadge level={g.level} size="sm" />
                  <span className="text-gray-300 truncate font-mono text-xs">{g.pattern}</span>
                </div>
                <span className="text-gray-400 font-mono ml-3">{g.count}x</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Filter */}
      <div className="flex items-center gap-2">
        <Filter className="w-4 h-4 text-gray-500" />
        <span className="text-sm text-gray-400">Filtre:</span>
        {['ALL', 'CRITICAL', 'ERROR', 'WARNING'].map(level => (
          <button
            key={level}
            onClick={() => setFilter(level)}
            className={`px-3 py-1 rounded-lg text-sm font-medium transition-all ${
              filter === level
                ? 'bg-purple-600/30 text-purple-300 border border-purple-500/30'
                : 'bg-gray-800 text-gray-400 border border-gray-700 hover:border-gray-600'
            }`}
          >
            {level === 'ALL' ? 'Tümü' : level} ({
              level === 'ALL'
                ? allEntries.length
                : allEntries.filter(e => e.level === level).length
            })
          </button>
        ))}
      </div>

      {/* Error Entries */}
      {loading ? (
        <div className="text-center py-12 text-gray-500">
          Veriler yükleniyor...
        </div>
      ) : entries.length === 0 ? (
        <div className="text-center py-12">
          <Info className="w-12 h-12 text-gray-600 mx-auto mb-3" />
          <p className="text-gray-500">Bu filtrede hata bulunamadı</p>
        </div>
      ) : (
        <div className="space-y-3">
          {entries.map(entry => (
            <ErrorCard
              key={entry.id}
              entry={entry}
              provider={selectedProvider}
            />
          ))}
        </div>
      )}
    </div>
  );
}

function StatCard({ icon, label, value, color }) {
  const colors = {
    red: 'bg-red-600/10 border-red-700/30 text-red-400',
    orange: 'bg-orange-600/10 border-orange-700/30 text-orange-400',
    yellow: 'bg-yellow-600/10 border-yellow-700/30 text-yellow-400',
    blue: 'bg-blue-600/10 border-blue-700/30 text-blue-400',
  };

  return (
    <div className={`rounded-xl border p-4 ${colors[color]}`}>
      <div className="flex items-center gap-2 mb-2">
        {icon}
        <span className="text-sm font-medium">{label}</span>
      </div>
      <p className="text-3xl font-bold">{value.toLocaleString()}</p>
    </div>
  );
}
