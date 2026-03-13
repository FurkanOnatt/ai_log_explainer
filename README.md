# AI Log Explainer

Log dosyalarini analiz edip kritik hatalari ayiklayan ve AI ile "ne oldu, ne yapilmali" diye aciklayan sistem.

## Ozellikler

- **Otomatik log formati tespiti**: Syslog, Nginx/Apache, Python/Java/.NET uygulama loglari
- **Kritik hata ayiklama**: CRITICAL, ERROR, WARNING seviyelerini otomatik siniflandirma
- **Benzer hata gruplama**: Tekrarlayan hatalari gruplandirma
- **AI ile aciklama**: Her hata icin "Ne oldu?", "Neden oldu?", "Ne yapilmali?" aciklamasi
- **Coklu AI destegi**: OpenAI, Google Gemini, Ollama (lokal)

## Kurulum

### Backend

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env   # API anahtarlarinizi duzenleyin
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Tarayicida `http://localhost:5173` adresini acin.

## AI Provider Ayarlari

### OpenAI
`.env` dosyasinda `OPENAI_API_KEY` degerini girin.

### Google Gemini
`.env` dosyasinda `GEMINI_API_KEY` degerini girin.

### Ollama (Ucretsiz, Lokal)
1. [Ollama](https://ollama.com) indirin ve kurun
2. `ollama pull llama3` ile model indirin
3. `ollama serve` ile sunucuyu baslatın

## Ornek Log Dosyalari

`sample_logs/` klasorunde test icin ornek log dosyalari bulunmaktadir:
- `sample_syslog.log` - Linux sistem loglari
- `sample_nginx.log` - Nginx web sunucu loglari
- `sample_app.log` - Python uygulama loglari
