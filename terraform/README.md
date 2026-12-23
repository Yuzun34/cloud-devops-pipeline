# Terraform ile altyapı

[Proje ana sayfası](../README.md) · [PowerShell ile dağıtım](../docs/DEPLOYMENT.md) · [Değişkenler](variables.tf) · [Çıktılar](outputs.tf)

Bu yapılandırma Google Cloud API’lerini etkinleştirir ve Artifact Registry deposunu, çalışma zamanı servis hesabını, IAM rollerini ve Cloud Run servisini yönetir. Cloud Run başlangıçta ve çalışma sırasında `/health` adresini kontrol eder.

> [!IMPORTANT]
> PowerShell betiğiyle zaten oluşturulmuş kaynaklarınız varsa aynı projeye boş bir Terraform state dosyasıyla `apply` çalıştırmayın. Kaynakları içe aktarın ve planı inceleyin veya ayrı bir proje kullanın.

## Yerel doğrulama

Terraform 1.5 veya üzeri ile bu dizinde çalıştırın. Bu kontroller bulut kaynağı oluşturmaz.

```bash
terraform fmt -check -recursive
terraform init -backend=false
terraform validate
```

## Yeni bir proje için ilk dağıtım

Google Cloud kimlik bilgilerinizi Terraform’un kullanabileceği şekilde yapılandırın. `terraform.tfvars.example` dosyasını `terraform.tfvars` adıyla kopyalayıp `project_id` alanını doldurun. Varsayılan `allow_public_access = true` anonim isteklere izin verir. Özel erişim için ilk plandan önce `false` seçin.

1. Önce imajın yükleneceği depoyu oluşturun. Aşağıdaki hedefli işlem ilk kuruluma özgüdür. Terraform onay istemeden önce planı gözden geçirin.

   ```bash
   terraform init
   terraform apply -target=google_artifact_registry_repository.docker_repo
   terraform output -raw artifact_registry_repository_url
   ```

2. Depo adresini kullanarak uygulama imajını yükleyin. Aşağıdaki Bash örneği varsayılan servis adı ve bölge içindir. `image_tag` değişkenini `v1` olarak ayarlayın.

   ```bash
   registry=$(terraform output -raw artifact_registry_repository_url)
   gcloud auth configure-docker europe-west1-docker.pkg.dev
   docker build --platform linux/amd64 -t "$registry/cloud-devops-pipeline:v1" ..
   docker push "$registry/cloud-devops-pipeline:v1"
   ```

3. Tüm kaynaklar için planı inceleyin. Yalnızca beklenen kaynaklar listeleniyorsa uygulayın.

   ```bash
   terraform plan -out=tfplan
   terraform apply tfplan
   terraform output -raw cloud_run_service_url
   ```

## GitHub Actions

[Terraform iş akışı](../.github/workflows/terraform.yml) pull request’lerde biçim ve yapılandırma kontrolü yapar. Bulutta işlem yapılması için ayrıca şu ayarlar gerekir.

- [providers.tf](providers.tf) içindeki `backend "gcs"` bloğunu etkinleştirin. Önceden oluşturulmuş, yalnızca yetkili hesapların erişebildiği bir Cloud Storage bucket kullanın. Mevcut yerel state varsa önce aynı backend’e taşıyın.
- GitHub Actions’ta `TF_STATE_BUCKET` değişkenine bucket adını girin. [Dağıtım rehberindeki](../docs/DEPLOYMENT.md) iki secret da gereklidir. Hesap hem state’e hem yönetilen kaynaklara erişebilmelidir.
- İş akışı `terraform.tfvars` dosyanızı almaz. Otomasyonun kullandığı varsayılan imaj etiketi `latest` olduğundan hedef deponuzda bu etiketin bulunduğundan emin olun.

Bu ayarlarla `main` dalında elle başlatılan iş akışı plan oluşturur. `terraform/` altındaki değişiklikler `main` dalına gönderildiğinde plan otomatik uygulanır. Uygulama imajı ve erişim ayarları için iki farklı dağıtım yöntemini birlikte kullanıyorsanız sonraki planın önceki ayarları geri getirmediğini kontrol edin.
