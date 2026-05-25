# Prototipe UTS Cloud — Microservice Resource Configuration

**Paper:** Mekki, M., Toumi, N., & Ksentini, A. — _Microservices Configurations and the Impact on the Performance in Cloud Native Environments_ — IEEE LCN 2022

---

## Struktur Project

```
microservice-mlfq/
├── docker-compose.yml          ← Orkestrasi semua container
├── prometheus.yml              ← Konfigurasi monitoring
├── app/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app.py                  ← Flask microservice (CPU-intensive API)
├── load-gen/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── load_test.py            ← Load generator (kirim request ke app)
└── grafana/
    └── provisioning/           ← Dashboard auto-load (tidak perlu setting manual)
        ├── datasources/
        │   └── prometheus.yml
        └── dashboards/
            ├── dashboard.yml
            └── uts-cloud.json  ← Dashboard sudah jadi
```

---

## Cara Menjalankan (Mac M3 / Linux / Windows WSL2)

### Prasyarat

- Docker Desktop sudah terinstall dan berjalan
- Port 3000, 5000, 9090 tidak terpakai

### 1. Jalankan semua container

```bash
cd microservice-mlfq
docker compose up --build
```

Tunggu hingga muncul log seperti:

```
microservice-app  | Running on http://0.0.0.0:5000
load-generator    | app-service siap!
load-generator    |    Req |    Latency |        P95 |        Avg | Errors
```

### 2. Akses Dashboard

| Service        | URL                   | Login         |
| -------------- | --------------------- | ------------- |
| **Grafana**    | http://localhost:3000 | admin / admin |
| **Prometheus** | http://localhost:9090 | —             |
| **App API**    | http://localhost:5000 | —             |

Di Grafana: klik **Dashboards** → **UTS Cloud — Microservice Resource Configuration**

---

## 🧪 Cara Eksperimen (Inti Paper)

Edit file `docker-compose.yml`, ubah nilai `cpus`:

```yaml
deploy:
  resources:
    limits:
      cpus: "0.1" # ← Ubah ini: 0.1, 0.25, 0.5, 0.75, 1.0
      memory: 128M # ← Ubah ini: 64M, 128M, 256M, 512M
```

Lalu restart:

```bash
docker compose down && docker compose up --build
```

Amati perubahan **P95 Latency** di dashboard Grafana!

### Tabel Eksperimen (sesuai paper):

| CPU Limit | Prediksi Latency | Status       |
| --------- | ---------------- | ------------ |
| 0.1       | ~840ms           | 🔴 Kritis    |
| 0.25      | ~420ms           | 🟠 Buruk     |
| 0.5       | ~195ms           | 🔵 Threshold |
| 0.75      | ~140ms           | 🟢 Optimal   |
| 1.0       | ~125ms           | 🟢 Optimal   |

---

## Stop Project

```bash
docker compose down
```

---

## Referensi

- Paper: DOI 10.1109/LCN53696.2022.9843385
- Full text gratis: https://zenodo.org/records/6907619
