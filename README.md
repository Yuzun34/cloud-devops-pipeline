# Cloud DevOps Pipeline

[![API ve Docker](https://github.com/Yuzun34/cloud-devops-pipeline/actions/workflows/ci-cd.yml/badge.svg?branch=main)](https://github.com/Yuzun34/cloud-devops-pipeline/actions/workflows/ci-cd.yml)
[![Terraform](https://github.com/Yuzun34/cloud-devops-pipeline/actions/workflows/terraform.yml/badge.svg?branch=main)](https://github.com/Yuzun34/cloud-devops-pipeline/actions/workflows/terraform.yml)
![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)

FastAPI ile yazılmış bir dağıtım kayıt servisi. Docker ile aynı uygulamayı bilgisayarınızda ve Google Cloud Run üzerinde çalıştırabilir, GitHub Actions ile her değişiklikte kodu ve konteyneri test edebilirsiniz.

**[Canlı demo · Swagger UI](https://cloud-devops-pipeline-182006795656.europe-west1.run.app/docs)** · [Sağlık kontrolü](https://cloud-devops-pipeline-182006795656.europe-west1.run.app/health) · [Dağıtım rehberi](docs/DEPLOYMENT.md) · [Terraform](terraform/README.md)

> [!NOTE]
> Demo sunumlar dışında kapalı olabilir. `503` yanıtı alırsanız aşağıdaki Docker komutlarıyla aynı API’yi yerelde deneyebilirsiniz. Herkese açık demoda kayıtlar ortaktır. Kişisel bilgi veya parola girmeyin.

## Docker ile hızlı başlangıç

Docker Desktop veya Docker Engine ve Compose eklentisi yeterli. Yerel kullanım için Google Cloud hesabı gerekmez.

```bash
git clone https://github.com/Yuzun34/cloud-devops-pipeline.git
cd cloud-devops-pipeline
docker compose up --build -d --wait
```

[Swagger UI](http://127.0.0.1:8080/docs) sayfasında **GET /health → Try it out → Execute** adımlarını izleyin. Başarılı yanıtta `"status": "healthy"` görürsünüz.

Yeni bir dağıtım kaydı denemek için **POST /api/v1/items** bölümünde **Try it out** düğmesine basın. İstek gövdesine aşağıdaki örneği yapıştırıp **Execute** düğmesine basın.

```json
{
  "name": "İlk Docker dağıtımı",
  "environment": "staging",
  "priority": 2
}
```

`201 Created` yanıtındaki `id` ile kaydı okuyabilir ve silebilirsiniz. İşiniz bitince proje klasöründe `docker compose down` çalıştırın.

## API

| Metot | Yol | İşlev |
| --- | --- | --- |
| GET | `/` | Sürümü ve bağlantıları gösterir. |
| GET | `/health` | Servis durumunu ve çalışma süresini döndürür. |
| GET | `/api/v1/info` | Servis adını, revizyonu ve bölgeyi gösterir. |
| GET | `/api/v1/items` | Dağıtım kayıtlarını listeler. |
| POST | `/api/v1/items` | Yeni kayıt oluşturur. Öncelik 1 ile 5 arasındadır. |
| GET | `/api/v1/items/{item_id}` | Kaydı getirir. Kayıt bulunamazsa `404` döndürür. |
| DELETE | `/api/v1/items/{item_id}` | Kaydı siler ve `204` döndürür. |

Kayıtlar işlem belleğinde tutulur. Konteyner yeniden başladığında yalnızca başlangıçtaki örnekler yüklenir. Kayıt oluşturmak gerçek bir bulut dağıtımı başlatmaz.

## Koddan Cloud Run’a

```mermaid
flowchart LR
    A[FastAPI] --> B[Ruff ve pytest]
    B --> C[Docker ve HTTP testleri]
    C -->|main ve Google Cloud ayarları| D[Artifact Registry]
    D --> E[Cloud Run]
    E --> F["/health ve /docs"]
```

[GitHub Actions](.github/workflows/ci-cd.yml) pull request’lerde ve uygulama değişikliklerinde testleri çalıştırır. Google Cloud bilgileri tanımlanmamışsa imaj yükleme ve dağıtım adımlarını atlar. [PowerShell betiği](deploy-cloud-run.ps1) ile bilgisayarınızdan da dağıtım yapabilirsiniz.

| İhtiyaç | Dosya veya rehber |
| --- | --- |
| API kodu ve veri doğrulama | [Uç noktalar](app/main.py) · [Veri modelleri](app/models.py) |
| Yerel çalışma ortamı | [Dockerfile](Dockerfile) · [Compose](docker-compose.yml) |
| Test senaryoları | [pytest](tests/test_main.py) |
| Cloud Run’a yükleme, durdurma ve yeniden açma | [Dağıtım rehberi](docs/DEPLOYMENT.md) |
| Bulut kaynaklarını kodla yönetme | [Terraform rehberi](terraform/README.md) |

## Python ile geliştirme

Python 3.11 ile proje kökünde `python -m venv .venv` çalıştırın. PowerShell’de `.\.venv\Scripts\Activate.ps1`, Bash’te `source .venv/bin/activate` ile ortamı etkinleştirin.

```bash
python -m pip install -r requirements-dev.txt
ruff check app tests
python -m pytest --cov=app --cov-report=term-missing
python -m uvicorn app.main:app --reload --port 8080
```

Docker zaten 8080 portunu kullanıyorsa önce `docker compose down` çalıştırın veya Uvicorn için farklı bir port seçin.
