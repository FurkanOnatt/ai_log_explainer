import axios from 'axios';

const API = axios.create({
  baseURL: '/api',
  timeout: 120000,
});

export async function uploadLog(file) {
  const formData = new FormData();
  formData.append('file', file);
  const res = await API.post('/logs/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return res.data;
}

export async function listLogs() {
  const res = await API.get('/logs/');
  return res.data;
}

export async function getLogDetail(logId) {
  const res = await API.get(`/logs/${logId}`);
  return res.data;
}

export async function getLogErrors(logId) {
  const res = await API.get(`/logs/${logId}/errors`);
  return res.data;
}

export async function explainEntry(entryId, provider = null) {
  const res = await API.post('/analysis/explain', {
    entry_id: entryId,
    provider,
  });
  return res.data;
}

export async function explainBulk(logFileId, provider = null, maxEntries = 10) {
  const res = await API.post('/analysis/explain-bulk', {
    log_file_id: logFileId,
    provider,
    max_entries: maxEntries,
  });
  return res.data;
}

export async function getProviders() {
  const res = await API.get('/analysis/providers');
  return res.data;
}

// Settings
export async function getSettings() {
  const res = await API.get('/settings/');
  return res.data;
}

export async function saveSettings(settings) {
  const res = await API.post('/settings/', settings);
  return res.data;
}

export async function testProvider(settings) {
  const res = await API.post('/settings/test', settings);
  return res.data;
}
