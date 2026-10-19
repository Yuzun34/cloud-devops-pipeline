# 🚀 Cloud DevOps Pipeline (`cloud-devops-pipeline`)

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Multi--Stage-2496ED?logo=docker&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-CI%2FCD-2088FF?logo=github-actions&logoColor=white)
![Google Cloud Run](https://img.shields.io/badge/Google_Cloud_Run-Serverless-4285F4?logo=google-cloud&logoColor=white)
![Terraform](https://img.shields.io/badge/Terraform-IaC-7B42BC?logo=terraform&logoColor=white)

Bu proje; **Python (FastAPI)** ile geliştirilmiş bir mikroservisin **Docker** ile konteynerize edilmesini, **GitHub Actions** üzerinden otomatik lint/test ve imaj derleme (CI/CD) süreçlerinden geçirilerek **Google Cloud Run**'a dağıtılmasını ve ikinci aşamada tüm bulut altyapısının **Terraform (Infrastructure as Code)** ile yönetilmesini kapsayan uçtan uca bir Cloud DevOps referans projesidir.

---

## 📌 İçindekiler

1. [Mimari Şema](#-mimari-şema)
2. [CI/CD Pipeline Akışı](#-cicd-pipeline-akışı)
3. [Ekran Görüntüleri](#-ekran-görüntüleri)
4. [Proje Dizin Yapısı](#-proje-dizin-yapısı)
5. [API Uç Noktaları (Endpoints)](#-api-uç-noktaları-endpoints)
6. [Yerel Kurulum ve Docker ile Çalıştırma](#-yerel-kurulum-ve-docker-ile-çalıştırma)
7. [Aşama 1: GitHub Actions ile Google Cloud Run Dağıtımı](#-aşama-1-github-actions-ile-google-cloud-run-dağıtımı)
8. [Aşama 2: Terraform ile Altyapıyı Kodla Yönetme (IaC)](#-aşama-2-terraform-ile-altyapıyı-kodla-yönetme-iac)

---

## 🏗 Mimari Şema

Aşağıdaki diyagram; geliştirici iş akışı, GitHub Actions CI/CD katmanı, Terraform durum yönetimi ve Google Cloud Platform (GCP) üzerindeki çalışma zamanı bileşenleri arasındaki ilişkiyi göstermektedir:

```mermaid
flowchart TB
    subgraph Dev["👨‍💻 Geliştirici Ortamı"]
        Code["Python FastAPI Kodu\n(app/ & tests/)"]
        TFCode["Terraform Konfigürasyonu\n(terraform/*.tf)"]
    end

    subgraph GitHub["🐙 GitHub & GitHub Actions"]
        Repo["GitHub Repository\n(cloud-devops-pipeline)"]
        CI["Job 1: Lint & Test\n(Ruff + Pytest)"]
        Build["Job 2: Docker Build & Push\n(Multi-stage Image)"]
        CD["Job 3: Deploy & Smoke Test\n(deploy-cloudrun@v2)"]
        TFPipeline["Terraform Workflow\n(fmt / validate / plan / apply)"]
    end

    subgraph GCP["☁️ Google Cloud Platform (europe-west1)"]
        IAM["IAM & Service Account\n(Least-Privilege Runtime SA)"]
        GAR["Google Artifact Registry\n(Docker Container Repo)"]
        CloudRun["Google Cloud Run v2\n(0-5 Autoscaling Instances)"]
        Logging["Cloud Logging & Monitoring\n(/health Startup & Liveness Probes)"]
    end

    Users(["🌐 Son Kullanıcılar / İstemciler"])

    Code -->|git push| Repo
    TFCode -->|git push| Repo
    Repo --> CI
    CI -->|Testler Başarılı| Build
    Build -->|docker push :sha & :latest| GAR
    Build --> CD
    CD -->|Yeni Revizyon Dağıtımı| CloudRun
    GAR -.->|İmaj Çekme| CloudRun

    Repo --> TFPipeline
    TFPipeline -->|Altyapı Kurulumu| GAR
    TFPipeline -->|Rol & Yetki Tanımı| IAM
    TFPipeline -->|Servis & Ölçekleme Ayarları| CloudRun

    IAM -.->|Çalışma Zamanı Kimliği| CloudRun
    CloudRun --> Logging
    Users -->|HTTPS (Port 443 -> 8080)| CloudRun
```

---

## 🔄 CI/CD Pipeline Akışı

`main` dalına (branch) yapılan her `push` veya açılan her `Pull Request` sonrasında devreye giren otomasyon adımları aşağıdaki sırayla çalışır:

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Geliştirici
    participant GH as GitHub Actions
    participant Pytest as Ruff & Pytest
    participant GAR as Artifact Registry
    participant CR as Google Cloud Run

    Dev->>GH: git push origin main
    activate GH
    GH->>Pytest: Kod kalitesi (Ruff) ve Birim Testleri (Pytest) çalıştır
    activate Pytest
    Pytest-->>GH: ✓ Tüm testler geçti (%98+ kapsama)
    deactivate Pytest

    GH->>GH: Multi-stage Dockerfile ile imaj derle
    GH->>GAR: Docker imajını etiketle (:git-sha ve :latest) ve gönder
    activate GAR
    GAR-->>GH: ✓ İmaj kaydedildi
    deactivate GAR

    GH->>CR: Yeni Cloud Run revizyonunu dağıt (deploy-cloudrun@v2)
    activate CR
    CR->>CR: /health başlangıç (startup) kontrolünü doğrula
    CR-->>GH: ✓ Servis URL'si aktif (%100 trafik yönlendirildi)
    deactivate CR

    GH->>CR: Canlı ortam Smoke Test (GET /health)
    CR-->>GH: HTTP 200 OK {"status": "healthy"}
    deactivate GH
```

---

## 📸 Ekran Görüntüleri

### 1. GitHub Actions Otomatik Test, Build ve Dağıtım Süreci
![GitHub Actions Pipeline](./docs/images/github-actions-pipeline.svg)

### 2. FastAPI Swagger UI (`/docs`) ve Canlı Sağlık Kontrolü Yanıtı
![Swagger UI Screenshot](./docs/images/swagger-ui-screenshot.svg)

### 3. Google Cloud Run Servis Paneli ve Terraform Çıktısı
![Cloud Run Dashboard](./docs/images/cloud-run-dashboard.svg)

---

## 📂 Proje Dizin Yapısı

```text
cloud-devops-pipeline/
├── .github/
│   └── workflows/
│       ├── ci-cd.yml                  # Otomatik Test, Docker Build ve Cloud Run Deploy iş akışı
│       └── terraform.yml              # Terraform fmt, validate, plan ve apply iş akışı
├── app/
│   ├── __init__.py                    # Paket sürüm bilgisi
│   ├── main.py                        # FastAPI uygulama çekirdeği ve API uç noktaları
│   └── models.py                      # Pydantic veri doğrulama şemaları
├── docs/
│   └── images/                        # README mimari ve arayüz ekran görüntüleri
│       ├── cloud-run-dashboard.svg
│       ├── github-actions-pipeline.svg
│       └── swagger-ui-screenshot.svg
├── terraform/
│   ├── main.tf                        # GCP API'leri, Artifact Registry, IAM ve Cloud Run v2 kaynakları
│   ├── outputs.tf                     # Dağıtım sonrası üretilen servis URL ve kayıt defteri çıktıları
│   ├── providers.tf                   # Google Cloud sağlayıcı ve sürüm ayarları
│   ├── terraform.tfvars.example       # Örnek değişken yapılandırma dosyası
│   └── variables.tf                   # Parametrik altyapı değişkenleri
├── tests/
│   ├── __init__.py
│   └── test_main.py                   # Pytest birim ve entegrasyon testleri
├── .dockerignore                      # Docker imaj boyutunu küçülten dışlama kuralları
├── .gitignore                         # Git takip dışı dosyalar
├── Dockerfile                         # Çok aşamalı (multi-stage), non-root üretim Dockerfile'ı
├── docker-compose.yml                 # Yerel geliştirme için Docker Compose tanımı
├── pyproject.toml                     # Pytest ve Ruff yapılandırması
├── requirements-dev.txt               # Test ve lint bağımlılıkları
├── requirements.txt                   # Üretim ortamı bağımlılıkları
└── README.md                          # Proje dokümantasyonu
```

---

## 🔌 API Uç Noktaları (Endpoints)

| Metot | Uç Nokta | Açıklama | Başarılı Yanıt |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Servis genel bilgisi ve yönlendirme bağlantıları | `200 OK` |
| `GET` | `/health` | Docker ve Cloud Run sağlık/hazırlık kontrolü (uptime, sürüm) | `200 OK` |
| `GET` | `/api/v1/info` | Cloud Run çalışma zamanı (`K_SERVICE`, `K_REVISION`, bölge) bilgileri | `200 OK` |
| `GET` | `/api/v1/items` | Kayıtlı tüm dağıtım öğelerini listeler | `200 OK` |
| `GET` | `/api/v1/items/{id}` | Belirtilen ID'ye sahip öğeyi getirir | `200 OK` / `404` |
| `POST` | `/api/v1/items` | Yeni bir dağıtım öğesi oluşturur (Pydantic doğrulamalı) | `201 Created` |
| `DELETE` | `/api/v1/items/{id}` | Belirtilen ID'ye sahip öğeyi siler | `204 No Content` |
| `GET` | `/docs` | Etkileşimli OpenAPI / Swagger UI arayüzü | `200 OK` |

---

## 💻 Yerel Kurulum ve Docker ile Çalıştırma

### 1. Python Sanal Ortamı ile Çalıştırma

```bash
# Sanal ortam oluştur ve aktif et
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

# Geliştirme bağımlılıklarını yükle
pip install -r requirements-dev.txt

# Linter ve birim testlerini çalıştır
ruff check app/ tests/
pytest --cov=app

# Uygulamayı yerel olarak başlat
uvicorn app.main:app --reload --port 8080
```

### 2. Docker ile Paketleme ve Çalıştırma

```bash
# Docker imajını derle
docker build -t cloud-devops-pipeline:local .

# Konteyneri 8080 portunda çalıştır
docker run --rm -p 8080:8080 -e APP_ENV=development cloud-devops-pipeline:local

# Veya Docker Compose ile başlat
docker compose up --build
```

Uygulama ayağa kalktıktan sonra:
- **Swagger UI:** `http://localhost:8080/docs`
- **Health Check:** `http://localhost:8080/health`

---

## 🚀 Aşama 1: GitHub Actions ile Google Cloud Run Dağıtımı

[`.github/workflows/ci-cd.yml`](./.github/workflows/ci-cd.yml) dosyası her `push` işleminde otomatik olarak testleri çalıştırır, Docker imajını derler, Google Artifact Registry'ye yükler ve Cloud Run'a dağıtır.

### GitHub Repository Secrets & Variables Tanımlama

GitHub deponuzda **Settings → Secrets and variables → Actions** bölümüne giderek aşağıdaki değerleri ekleyin:

| Tür | Ad | Açıklama |
| :--- | :--- | :--- |
| **Secret** | `GCP_PROJECT_ID` | Google Cloud proje kimliğiniz (örn. `my-cloud-project-123`) |
| **Secret** | `GCP_SA_KEY` | Dağıtım yetkisine sahip GCP Service Account JSON anahtarı |
| **Variable** | `GCP_REGION` | Hedef GCP bölgesi (varsayılan: `europe-west1`) |
| **Variable** | `GAR_REPOSITORY` | Artifact Registry depo adı (varsayılan: `cloud-devops-repo`) |
| **Variable** | `SERVICE_NAME` | Cloud Run servis adı (varsayılan: `cloud-devops-pipeline`) |

> **Not:** CI/CD Service Account hesabına `roles/run.admin`, `roles/artifactregistry.writer` ve `roles/iam.serviceAccountUser` rollerinin tanımlanmış olması gerekir.

---

## 🛠 Aşama 2: Terraform ile Altyapıyı Kodla Yönetme (IaC)

[`terraform/`](./terraform/) dizini içerisindeki kodlar şunları otomatik olarak oluşturur ve yönetir:
1. Gerekli GCP API servislerinin (`run.googleapis.com`, `artifactregistry.googleapis.com`, `iam.googleapis.com`) etkinleştirilmesi.
2. Son 10 sürümü koruma politikasına sahip **Google Artifact Registry** Docker deposu.
3. En az ayrıcalık (Least-Privilege) prensibine göre yapılandırılmış özel **Cloud Run Service Account** (`roles/logging.logWriter` ve `roles/monitoring.metricWriter`).
4. Otomatik ölçekleme (`0–5` örnek), CPU/Bellek sınırları ve `/health` üzerinde başlangıç/canlılık probları tanımlanmış **Google Cloud Run v2** servisi.

### Terraform Komutları

```bash
cd terraform

# Örnek değişken dosyasını kopyalayın ve GCP proje ID'nizi girin
cp terraform.tfvars.example terraform.tfvars

# Terraform eklentilerini başlatın
terraform init

# Biçimlendirme ve sözdizimi doğrulaması yapın
terraform fmt -check
terraform validate

# Oluşturulacak bulut kaynaklarının planını inceleyin
terraform plan -out=tfplan

# Altyapıyı Google Cloud üzerinde oluşturun
terraform apply tfplan
```

Kurulum tamamlandığında Terraform, canlı Cloud Run HTTPS adresini (`cloud_run_service_url`) ve Artifact Registry dizinini (`artifact_registry_repository_url`) çıktı olarak verir.
