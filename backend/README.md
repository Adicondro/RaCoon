# 🦝 RaCoon — Radar Terminal for Crypto & Forex

> **RaCoon** adalah market behavior detection backend untuk trader discretionary.
> Bukan bot trading. Bukan signal seller. Bukan HFT system.
> RaCoon membantu trader menjawab satu pertanyaan: **"Asset mana yang layak diperhatikan sekarang?"**

---

## Daftar Isi

- [Tentang RaCoon](#tentang-racoon)
- [Pertanyaan yang Dijawab](#pertanyaan-yang-dijawab)
- [Arsitektur](#arsitektur)
- [Tech Stack](#tech-stack)
- [Struktur Project](#struktur-project)
- [Cara Instalasi](#cara-instalasi)
- [Cara Menjalankan](#cara-menjalankan)
- [Fitur](#fitur)
- [API Endpoints](#api-endpoints)
- [Panduan Penggunaan](#panduan-penggunaan)
- [Konfigurasi](#konfigurasi)
- [Testing](#testing)
- [Docker](#docker)
- [Roadmap](#roadmap)
- [Batasan & Disclaimer](#batasan--disclaimer)

---

## Tentang RaCoon

RaCoon adalah **radar terminal** — sebuah backend engine yang:

1. Fetch data OHLCV dari market secara terjadwal
2. Menghitung indikator kuantitatif (volume anomaly, volatility, relative strength, breakout quality, correlation)
3. Mendeteksi anomali behavioral per asset
4. Mengklasifikasi regime market secara keseluruhan
5. Mengekspos hasil analisis ke frontend melalui REST API

RaCoon **tidak**:
- Melakukan eksekusi order atau koneksi ke broker
- Memberikan sinyal beli/jual
- Menjalankan strategi otomatis
- Menggunakan paid API (semua data 0 cost)

---

## Pertanyaan yang Dijawab

RaCoon dirancang untuk menjawab 7 pertanyaan utama discretionary trader:

| # | Pertanyaan | Indikator |
|---|---|---|
| 1 | Asset mana yang layak diperhatikan sekarang? | Anomaly Score (0–100) |
| 2 | Apakah volume abnormal? | Volume Z-Score |
| 3 | Apakah volatility sedang expanding? | ATR Ratio, Realized Volatility |
| 4 | Apakah asset ini leading atau lagging? | Relative Strength vs Benchmark |
| 5 | Seberapa kuat kualitas breakout? | Breakout Quality Score |
| 6 | Apa kondisi market saat ini? | Market Regime Engine |
| 7 | Adakah anomali behavioral yang perlu diteliti? | Alert System |

---

## Arsitektur

```text
backend/
├── app/
│   ├── api/routes/          # FastAPI route handlers
│   ├── core/                # config, constants, logger
│   ├── database/            # async SQLAlchemy setup
│   ├── models/              # ORM models
│   ├── repositories/        # DB access layer
│   ├── schemas/             # Pydantic request/response contracts
│   ├── scheduler/           # APScheduler pipeline runner
│   └── services/            # market data, indicators, engines
├── tests/                   # pytest coverage for indicators/engines/providers
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Dokumentasi Tambahan

- [docs/PRESENTATION_GUIDE.md](docs/PRESENTATION_GUIDE.md): panduan mempresentasikan RaCoon saat interview, termasuk pitch, API flow, architecture, quant pipeline, demo script, limitations, roadmap, dan Q&A teknis.
