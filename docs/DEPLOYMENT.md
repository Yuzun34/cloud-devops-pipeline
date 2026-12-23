# Google Cloud Run’a dağıtım

[Proje ana sayfası](../README.md) · [PowerShell betiği](../deploy-cloud-run.ps1) · [Terraform ile kurulum](../terraform/README.md)

Google Cloud projenizde faturalandırmanın etkin olduğunu kontrol edin. Cloud Run kullanımı ve Artifact Registry’de saklanan imajlar ücret oluşturabilir.

## Windows ve Docker Desktop

Docker Desktop’ı Linux konteynerleriyle başlatın. Google Cloud CLI kurulu olmalıdır. İlk kurulumda API etkinleştirme, Docker deposu ve servis hesabı oluşturma, imaj yükleme ve Cloud Run’a dağıtım yetkileri gerekir.

Proje klasöründe PowerShell açın. Aşağıdaki komutlar gerekirse Google oturumu açar ve Docker ile faturalandırmayı kontrol eder.

```powershell
$project = Read-Host 'Google Cloud proje kimliği'
.\deploy-cloud-run.ps1 -ProjectId $project -CheckOnly
```

Erişim şekline göre **bir** komut seçin.

| Erişim | PowerShell |
| --- | --- |
| Yetkili Google hesapları | `.\deploy-cloud-run.ps1 -ProjectId $project` |
| Herkese açık demo | `.\deploy-cloud-run.ps1 -ProjectId $project -Public` |

Betik `europe-west1` bölgesinde `cloud-devops-repo` deposunu ve uygulamanın servis hesabını gerekirse oluşturur. Docker imajını `linux/amd64` için derler ve UTC zaman damgasıyla etiketler. Ardından `cloud-devops-pipeline` servisini günceller ve `/health` yanıtını kontrol eder. Eski imajlar depoda kalır.

Herkese açık serviste `/docs` adresini paylaşabilirsiniz. Herkes kayıt ekleyip silebilir. Özel serviste doğrudan tarayıcı isteği 403 döndürebilir.

## Servisi geçici olarak kapatma ve açma

Google Cloud Console’da **Cloud Run → Services → cloud-devops-pipeline → Scaling** sekmesini açın. Kapatmak için **Manual scaling** seçip örnek sayısını `0` yapın. Yeniden açmak için **Auto-scaling** seçin. Değişiklikleri **View diff & deploy → Deploy changes** ile uygulayın.

PowerShell kullanıyorsanız aynı oturumda önce şu değişkenleri tanımlayın.

```powershell
$project = Read-Host 'Google Cloud proje kimliği'
$cli = "$env:LOCALAPPDATA\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
if (-not (Test-Path $cli)) { $cli = 'gcloud.cmd' }
$target = @('cloud-devops-pipeline', '--region=europe-west1', "--project=$project")
```

**Durdurmak için**

```powershell
& $cli run services update @target --scaling=0
```

**Yeniden açmak için**

```powershell
& $cli run services update @target --scaling=auto
```

**Çalışan servisin durumunu kontrol etmek için**

```powershell
$url = & $cli run services describe @target --format='value(status.url)'
$token = & $cli auth print-identity-token
Invoke-RestMethod "$url/health" -Headers @{Authorization = "Bearer $token"}
```

| Yanıt | İlk kontrol |
| --- | --- |
| `200` ve `healthy` | Servis isteğe yanıt veriyor. |
| `401` veya `403` | Oturum açtığınız hesabın servisi çağırma iznini kontrol edin. |
| `503` | Önce ölçeklendirme ayarına bakın. Manuel değer sıfır değilse Cloud Run günlüklerini inceleyin. |

Otomatik ölçeklendirmede minimumun sıfır olması, yeni istek geldiğinde servisin çalışmasına izin verir. Manuel sıfır, servis adresine yeni istekleri durdurur. Durdurma işlemi imajları silmez. Bellekteki demo kayıtları kaybolabilir.

## GitHub Actions

[API & Docker](../.github/workflows/ci-cd.yml) önce Ruff ve pytest çalıştırır. Ardından Docker imajını derler ve konteynerin `/health` ile `/docs` adreslerini kontrol eder. Pull request ve elle başlatılan çalıştırmalarda buluta yükleme yapmaz.

Otomatik dağıtım isteğe bağlıdır. Hedef projede Docker deposu ve `<servis-adı>-sa` servis hesabı önceden bulunmalıdır. **Settings → Secrets and variables → Actions** altında aşağıdaki değerleri tanımlayın.

| Tür | Ad | Değer |
| --- | --- | --- |
| Secret | `GCP_PROJECT_ID` | Hedef projenin kimliği |
| Secret | `GCP_SA_KEY` | Dağıtım hesabına ait JSON kimlik bilgisi |
| Variable | `GCP_REGION` | Varsayılan `europe-west1` |
| Variable | `GAR_REPOSITORY` | Varsayılan `cloud-devops-repo` |
| Variable | `SERVICE_NAME` | Varsayılan `cloud-devops-pipeline` |

> [!WARNING]
> İki secret tanımlandığında `main` dalına gönderilen uygulama değişiklikleri **herkese açık** dağıtımı tetikler. Özel servisler için önce iş akışının erişim ayarını ve HTTP testlerini değiştirin. Anahtar dosyalarını depoya eklemeyin.

Dağıtım hesabı imaj yazabilmeli, Cloud Run servisi ile erişim politikasını güncelleyebilmeli ve çalışma zamanı hesabını kullanabilmelidir. İş akışı test edilen imajı commit kimliği ve `latest` ile etiketler, Cloud Run’a commit etiketini gönderir. Terraform işlemleri [ayrı yapılandırılır](../terraform/README.md).

[Cloud Run ölçeklendirme](https://docs.cloud.google.com/run/docs/configuring/services/manual-scaling) · [Özel servise erişim](https://docs.cloud.google.com/run/docs/authenticating/developers)
