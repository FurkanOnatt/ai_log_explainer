import React, { useState, useRef } from 'react';
import { uploadLog } from '../api/client';
import { Upload, FileText, Loader2, CheckCircle } from 'lucide-react';

export default function LogUploader({ onUploadComplete }) {
  const [dragging, setDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState(null);
  const fileInput = useRef(null);

  const handleFile = async (file) => {
    if (!file) return;

    setUploading(true);
    setError(null);

    try {
      const result = await uploadLog(file);
      onUploadComplete(result);
    } catch (err) {
      setError(err.response?.data?.detail || 'Dosya yüklenirken hata oluştu');
    } finally {
      setUploading(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files[0];
    handleFile(file);
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    setDragging(true);
  };

  const handleDragLeave = () => {
    setDragging(false);
  };

  const handleClick = () => {
    fileInput.current?.click();
  };

  const handleInputChange = (e) => {
    const file = e.target.files[0];
    handleFile(file);
  };

  return (
    <div
      onClick={handleClick}
      onDrop={handleDrop}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      className={`
        relative cursor-pointer rounded-2xl border-2 border-dashed p-12
        transition-all duration-300 text-center
        ${dragging
          ? 'border-purple-400 bg-purple-500/10 scale-[1.02]'
          : 'border-gray-700 bg-gray-900/30 hover:border-gray-500 hover:bg-gray-900/50'
        }
        ${uploading ? 'pointer-events-none opacity-70' : ''}
      `}
    >
      <input
        ref={fileInput}
        type="file"
        onChange={handleInputChange}
        className="hidden"
      />

      <div className="flex flex-col items-center gap-4">
        {uploading ? (
          <Loader2 className="w-12 h-12 text-purple-400 animate-spin" />
        ) : (
          <div className="w-16 h-16 rounded-2xl bg-gray-800 flex items-center justify-center">
            <Upload className="w-8 h-8 text-gray-400" />
          </div>
        )}

        <div>
          <p className="text-lg font-semibold text-gray-200">
            {uploading ? 'Analiz Ediliyor...' : 'Log Dosyası Yükle'}
          </p>
          <p className="text-sm text-gray-500 mt-1">
            {uploading
              ? 'Dosya parse ediliyor ve hatalar sınıflandırılıyor'
              : 'Sürükle & bırak veya tıklayarak seç (tüm dosya biçimleri desteklenir)'}
          </p>
        </div>
      </div>

      {error && (
        <div className="mt-4 p-3 rounded-lg bg-red-900/20 border border-red-700/30 text-red-400 text-sm">
          {error}
        </div>
      )}
    </div>
  );
}
