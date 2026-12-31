# Freehand DG: genel bakış ve kılavuz

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Bu kılavuz dört bölümden oluşur: Freehand DG'nin ne olduğu, Windows sürümünün ekledikleri, önerilen birkaç iş akışı ve kısa sorun giderme notları. Upstream FreeHand v0.2.2 ve Freehand DG 0.2.2-win.4 sürümlerini açıklar. Kılavuz dilini değiştirmek için **Ayarlar → Görünüm → Dil** bölümüne gidin, yirmi dilden birini (İngilizce, İbranice, Basitleştirilmiş Çince, Geleneksel Çince, Fransızca, Almanca, İtalyanca, Japonca, Rusça, İspanyolca, Korece, Brezilya Portekizcesi, Lehçe, Felemenkçe, Endonezce, Türkçe, Ukraynaca, Vietnamca, Arapça ve Hintçe) seçin ve **Yardım → Freehand DG Kılavuzu** (F1) bölümünü tekrar açın.


> Geri Al ve dosya geri yükleyen geri sarma, Git yok sayma kuralları veya dallar değiştiğinde önceden var olan yok sayılan dosyaları korur. Varsayılan Değişiklikler çıktısı içeriklerini ifşa etmez. Yeterli kanıt içermeyen geçmiş kontrol noktaları belirsiz dosyaları korur veya geri yüklemeyi reddeder; tur sonu eksikse geri yükleme reddedilir. Dosyalarınızı yedekleyin ve geri yüklemeden önce önerilen değişiklikleri inceleyin. Gerekli kontrol noktaları veya kayıtlı içerik kullanılamıyorsa dosyalar veya konuşma geçmişi değiştirilmeden geri yükleme reddedilir. Kontrol noktaları, depo temizliği sırasında kaybolabilen proje Git nesnelerine bağlı olabilir; yedek değildir. Windows kontrol noktası bekleme süresi on saniyeyle sınırlıdır. Yeni anlık görüntüler yaygın kısmi indirmeleri ve 10 MiB üzerindeki tekil dosyaları atlar. Birleşik değişen içerik bütçesi tur başına 100 MiB'dir; yetersiz disk alanı veya tur bütçesinin aşılması bir turu kurtarılabilir kontrol noktası olmadan bırakabilir. Her oturum en fazla 100 kontrol noktası tutar ve yeni kontrol noktası veya kayıtlı tur sonu olmadan dosya geçmişi 30 gün sonra sona erer. Var olmaya devam eden mesaj commit'i, süresi dolan veya atılan kontrol noktasının dosya geri yüklemeyi hâlâ kapsadığını kanıtlamaz. Geri Al geçmişi yedek değildir. Başarılı bir geri yüklemede meşru biçimde tüketilen tamamlanmış kontrol noktaları sonraki sağlıklı Geri Al işlemini artık engellemez. Geri yükleme geçmişi tamamlanamıyorsa sonraki dosya geri yükleme reddedilir; dosyalar veya konuşma geçmişi zaten değişmiş olabilir. Yeniden Geri Al işleminden önce çalışma alanını ve geçmişi inceleyin; geri yüklemeyi tekrarlamayın. Push normalde dal farklı adlı bir dalı izlese bile seçilen uzak depodaki geçerli dal adını hedefler. Açık upstream veya izleme ayarlarına uyulur. Push ve pull request onayları tam push hedefini, Pull ise izlenen dalı gösterir.

## İçindekiler

1. [Freehand DG nedir](#1-freehand-dg-nedir)
2. [Windows için Freehand DG](#2-windows-için-freehand-dg-adadpfreehand-dg)
3. [Önerilen iş akışları](#3-önerilen-iş-akışları)
4. [Sorun giderme](#4-sorun-giderme)

---

## 1. Freehand DG nedir

Logo pencere açıldığında ve yeni konuşma başlattığınızda canlanır. Windows azaltılmış hareket isterse bunun yerine statik logo gösterilir. Bu tercihi denetlemek için Windows Ayarları → Erişilebilirlik → Görsel efektler → Animasyon efektleri bölümünü açın.

Freehand DG, Microsoft Research'ün ajan çalışma ortamı FreeHand'in ADADP tarafından geliştirilen topluluk Windows derlemesidir. İleri düzey bir modele ortamının kısa açıklamasını (yaklaşık 200 sözcük), tek araç (`bash`) ve kendi bağlamı üzerinde denetim sağlar. Bir şey istersiniz ve model bunu nasıl yapacağına karar verir: hangi dosyaları okuyacağı, hangi komutları çalıştıracağı ve belleğinde ne tutacağı.

DG masaüstünü, tarayıcısını ve paketlenmiş CLI'sını üç şekilde kullanabilirsiniz. Aynı DG veri diziniyle başlatıldığında oturumları ve ayarları paylaşırlar. Microsoft FreeHand de PATH üzerindeyse DG'nin paketlenmiş `freehand.exe` dosyasını kullanın:

- **Masaüstü uygulaması:** konuşmanın yanında **Dosyalar**, **Değişiklikler**, **Git** ve **Önizleme** panelleri, ayrıca terminal çekmecesi bulunan pencere.
- **Tarayıcı arayüzü:** aynı arayüzü `127.0.0.1` üzerinden tarayıcıda açmak için `freehand web` çalıştırın.
- **Terminal arayüzü:** proje klasöründe `freehand` çalıştırın. `freehand -p "task"` etkileşimsiz tek görev çalıştırır.

### Konuşma nasıl çalışır?

```mermaid
flowchart TD
    U["Siz: konuşmadaki istek"] --> C["Freehand DG bağlam ekler: klasör, işletim sistemi,<br/>AGENTS.md, beceri listesi, MCP sunucusu adları"]
    C --> M["Model"]
    M -- "bash komutu çalıştırır" --> B["Kabuk: dosyalar, git, testler, derlemeler"]
    B -- "freehand mcp call" --> X["MCP sunucuları"]
    B -- "SKILL.md okur" --> S["Beceriler"]
    X --> B
    S --> B
    B -- "çıktı" --> M
    M -- "yanıt" --> R["Sonuç: yanıt, değişen dosyalar, fark"]
    R --> U
```

- **Klasörler ve projeler.** Kenar çubuğu **Projeler**i, çalıştığınız klasörleri ve oturumlarını listeler. **Konuşmalar**, projesiz oturumları tutar; bunlar `~/.freehand-dg/workspaces/` altında Freehand DG'nin oluşturduğu klasörde çalışır. Bir klasörde ilk kez çalıştığınızda Freehand DG *"Bu klasördeki dosyalara güveniyor musunuz?"* diye sorar. Yanıt yalnızca klasörün `AGENTS.md` dosyasının ve proje becerilerinin modele verilip verilmeyeceğini belirler.
- **Modeller ve hizmetler.** ChatGPT planıyla oturum açabilir veya API anahtarı kullanabilirsiniz. Hizmetler OpenAI, Anthropic, GitHub Copilot (deneysel), Amazon Bedrock, Azure, Google Vertex AI, OpenAI uyumlu uç noktalar ve ağ geçitlerini içerir. `/model` veya gönderme düğmesinin yanındaki model etiketi modeli değiştirir. Ayarlar → **Modeller** kayıtlı bağlantıları yönetir.
- **Araçlar.** Modelin tek aracı `bash` vardır ve gerek duyduklarını bununla oluşturur. MCP sunucularına `freehand mcp tools` ve `freehand mcp call` ile ulaşır.
- **Beceriler.** Beceri `SKILL.md` dosyası bulunan klasördür. Model her becerinin adını, açıklamasını ve yolunu görür ve görev eşleştiğinde dosyayı okur. `/NAME` yazmak modelden bu beceriyi kullanmasını ister.
- **AGENTS.md.** Kendi `~/.freehand-dg/AGENTS.md` dosyanız ve güvenilir klasördeki `AGENTS.md` dosyaları ilk mesaja eklenir.
- **Onay istemi yok.** Freehand DG'de korumalı alan yoktur ve komut çalışmadan önce hiçbir şey size sormaz. Komutlar hesabınızın izinleriyle çalışır. Güvenmediğiniz kod için örneğin kapsayıcı veya VM ile Freehand DG'nin etrafında sınır oluşturun. `config.json` içindeki `pre_bash` kancası komutları reddedebilir ve Geri Al dosyaları eski hâline getirebilir.

### Temel yetenekler

- Akışlı yanıtlar, **Esc** ile kesme ve model çalışırken mesaj gönderme. Mesaj, sonraki adımına gider veya OpenAI GPT-6 modellerinde yazılmakta olan yanıtı yönlendirir.
- Geri Al ve geri sarma. Her mesajınızdan önce dosyaların anlık görüntüsü alınır; **Bunları geri al** veya `/undo` dosyaları geri yükler. Geri yükleme kullanılabilir geçerli kontrol noktası ve kayıtlı içerik gerektirir.
- Son mesajınızdan bu yana nelerin değiştiğini gösteren fark, dosya üzerinde **Yorum / geri bildirim** ile. Yorum doğrudan modele değil, taslağınıza gider.
- Uygulamada Git: durum, farklar, stage, commit, dallar, fetch, pull, push ve `gh` üzerinden pull request.
- Çalışma ağaçları, tümleşik terminal, dosyaların ve yerel sitelerin önizlemeleri.
- Oturumlar: arama, yeniden adlandırma, sabitleme, arşivleme, web sayfası olarak dışa aktarma ve içinden geri yükleyebileceğiniz çöp kutusu.
- v0.1.4'te yeni: yanıtlardaki matematik daha iyi işlenir, önizlemede görüntüler arasında ilerleyebilir ve kaydırabilirsiniz, Geri Al ve geri sarma düzenlemelerinizi korur. ACP oturumları (`freehand acp`) düzenleyicilerin ve diğer araçların oturum başına MCP sunucularıyla Freehand DG'yi yönetmesini sağlar. Windows derlemesinde de win.2'den beri çalışırlar. Tarayıcı arayüzü oturum belirtecini artık çerezde tutmaz; sayfa onu adresten kaldırır ve başlıkta gönderir (upstream #289).

### Mesaj göndermeden önce konuşmayı saklayın

Yeni konuşmanın başlığına tıklayın, **F2** tuşuna basın veya bir şey göndermeden adlandırmak için `/rename` kullanın. Bu işlem, mesaj göndermeden yerel olarak kaydeder. Yeni Git çalışma ağacı sıraya alındıysa göndermeden adlandırmadan önce bu seçimi temizleyin.

Konuşmaya başlık verin veya sabitleyin. Kenar çubuğundaki olağan bölümünde görünür ve **Ara** veya **Herhangi bir yere git** aracılığıyla bulunabilir. Dokunulmamış boş konuşma geçmiş dışında kalır. Arşivlenen konuşmalar aramada görünmeye devam eder. **Proje yok** konuşmasının içeriğini projeye kopyaladığınızda veya taşıdığınızda özgün çalışma klasörü korunur; klasörü açmak için **Dosyalar → Klasör işlemleri → Çalışma klasörünü aç** kullanın.

### Ayarlar bölümleri

| Bölüm | İşlevi |
|---|---|
| Genel | Konuşmaların davranışı, dosyaların açıldığı düzenleyici, bildirimler ve Windows derlemesinde kapatırken bildirim alanına küçültme, **Başlangıç** (ekranı kaplayarak veya tam ekran başlatma) ve **Güncellemeler** (otomatik denetim ve indirme) |
| Görünüm | Tema (Sistem, Açık, Koyu ve Windows derlemesinde CAB Parchment ile Omarchy), yazı tipi, yoğunluk, dil (yirmi dil) |
| Kısayollar | Yaygın işlemlerin tuşlarını değiştirin |
| Modeller | Varsayılan model ve bağlantılar, oturum açma |
| Bağlam | Uzun konuşmaların isteğe bağlı otomatik özetlenmesi (varsayılan olarak kapalı) |
| MCP sunucuları | MCP sunucusu ekleyin, denetleyin ve kaldırın |
| Beceriler | Becerileriniz: yükleyin, içe aktarın, yazın, düzenleyin, kaldırın |
| GitHub | Windows derlemesi: gh, Git for Windows, GitHub oturumu, GitHub MCP sunucusu |
| Kullanım | Belirteç kullanımından tahmini maliyet |
| Çalışma alanları | Freehand DG'nin projesiz konuşmalar için oluşturduğu klasörler |
| Çöp kutusu | Silinen konuşmalar |
| Hakkında | Sürüm, hizmet durumu ve (Windows derlemesi) **Yenilikler** |
| Freehand DG Kılavuzu | Windows derlemesi: bu kılavuzu ayrı pencerede açar |

### Tuşlar ve eğik çizgi komutları

| Tuş (masaüstü uygulaması / tarayıcı) | İşlem |
|---|---|
| `Ctrl+N` | Yeni oturum |
| `Ctrl+O` (masaüstü uygulaması) | Klasör aç |
| `Ctrl+K` | Herhangi bir yere git / oturum ara |
| `Ctrl+B` | Kenar çubuğunu göster veya gizle |
| `Ctrl+,` | Ayarlar |
| `Ctrl+F`, `Ctrl+G` | Konuşmada bul, sonraki eşleşme |
| `Alt+1` … `Alt+3` (masaüstü uygulaması) | Dosyalar, Git, Terminal panelleri |
| `Enter` / `Shift+Enter` / `Ctrl+Enter` | Gönder / yeni satır / takip mesajını sıraya al |
| `Esc` | Modeli durdur |

| Eğik çizgi komutu | İşlem |
|---|---|
| `/new`, `/resume`, `/rename` | Oturum başlat, sürdür veya adlandır |
| `/model`, `/effort` | Modeli veya akıl yürütme çabasını değiştir |
| `/diff`, `/undo` | Değişiklikleri gör, dosyaları eski hâline getir |
| `/mcp`, `/skills` | MCP sunucuları veya Beceriler ayarlarını aç |
| `/login`, `/settings`, `/help` | Oturum aç, ayarları aç, komutları listele |
| `/NAME` | Modelden NAME adlı beceriyi kullanmasını iste |

Terminal arayüzünde `/init`, `/review` ve `/export` gibi daha fazla tuş ve komut bulunur. `?` ve `/help` ile listelenir.

---


## 2. Windows için Freehand DG (adadp/freehand-dg)

> Freehand DG, Microsoft'un FreeHand projesinin ADADP AI LTD tarafından bağımsız olarak sürdürülen Windows sürümüdür. ADADP'nin Microsoft ile bağlantısı yoktur. Microsoft bu sürüme sponsor olmaz veya onay vermez.

Microsoft FreeHand macOS ve Linux'u destekler. [v0.2.0 önizlemesi](https://github.com/microsoft/FreeHand/releases/tag/v0.2.0) ayrıca resmi yerel Windows x64 masaüstü yükleyicisi, CLI ve tarayıcı arayüzü sunar. [Windows kılavuzuna](https://github.com/microsoft/FreeHand/blob/v0.2.0/docs/windows.md) bakın. Kaynaktan derlemek isteğe bağlıdır.

Freehand DG 0.2.2-win.4, upstream v0.2.2 tabanlı bağımsız Windows sürümüdür. Her iki yerel sürüm WSL olmadan Git for Windows kullanır. DG isteğe bağlı Delivery Guard, doğrulanabilir teslimat kanıtları ve insan onay kayıtları, İbranice ve Arapça için sağdan sola destekli yirmi dilli arayüz, ek temalar, yerelleştirilmiş kılavuzlar ve kendi Windows masaüstü ve güncelleyici geliştirmelerini ekler. DG sorunlarını [adadp/freehand-dg](https://github.com/adadp/freehand-dg/issues) adresine; Microsoft FreeHand sorunlarını upstream projeye bildirin.

**Yükseltmeler için önemli:** Freehand DG 0.2.2-win.4, Microsoft FreeHand'in `%USERPROFILE%\.freehand` dizininden ayrı olarak `%USERPROFILE%\.freehand-dg` kullanır. Eski DG sürümlerinden yükseltme, yeni ana dizin zaten yoksa yeni veri profili başlatır. Eski konuşmalar, taslaklar, beceriler, ayarlar ve oturum verileri taşınmaz veya silinmez. Yalnızca kayıtlı masaüstü dili ve teması mevcut olmayan varsayılan DG ana dizinine aktarılır; var olan yeni ana dizin ayarları ve açık geçersiz kılma profillerinin üzerine yazılmaz. Boş konuşma listesi veri kaybı anlamına gelmez. Eski klasörü ve yedeğinizi saklayın. Açık `FREEHAND_HOME` varsayılanın yerine geçer; iki sürümü aynı veri klasörüne yönlendirmeyin. Paylaşılan `~/.agents/skills` kataloğu, Windows Kimlik Bilgisi Yöneticisi ve harici Git/GitHub kimlik bilgileri bu klasörle yalıtılmaz; açık varsayılan dışı profiller paylaşılan becerileri keşfetmez.

**0.1.6-win.4'ten yükseltmeden önce:** Özgün DG kurulumu ve özgün veri profilini kullanırken daha sonra okumak istediğiniz konuşmaları HTML olarak (ana bilgisayar makbuzu özetleri dahil) dışa aktarın. Mühürlü Delivery Guard kanıtı için Markdown raporunu ayrıca kaydetmek üzere Kanıt → Dışa aktar kullanın. Bunlar başvuru kopyalarıdır, içe aktarılabilir profiller veya eksiksiz makbuz günlükleri değildir. Paylaşmadan önce inceleyin. İki sürümden de çıkın ve eski veri klasörü ile DG masaüstü tercihlerinin özel bir yedeğini tutun. `auth.json`, kimlik bilgileri veya tüm eski klasörü yeni profile kopyalamayın; iki sürümü aynı ana dizine yönlendirmeyin. Geri dönmek için DG'den çıkın ve doğrulanmış eski yükleyiciyi özgün konumunda geri yükleyin; iki veri klasörünü de saklayın ve eski ana dizini yalnızca Microsoft FreeHand'in onu kullanmadığını doğruladıktan sonra kullanın. Yükseltme sonrasında eski verilere erişim gerekirse özgün verileri koruyun ve önce ayrı kopyada geri yüklemeyi doğrulayın. Test edilen senaryolar için [birlikte çalışma ve kurtarma kontrollerine](https://github.com/adadp/freehand-dg/blob/main/docs/EDITION-ACCEPTANCE.md) bakın.

### Kurulum

1. **Git for Windows gereklidir.** İsteğe bağlı Kurulum seçeneğinden yükleyin veya aşağıdaki [Git for Windows'u kurun](#git-for-windowsu-kurun-gerekli) bölümünü izleyin.
2. [En son sürümden](https://github.com/adadp/freehand-dg/releases/latest) `Freehand-DG-Windows-<version>-x64-Setup.exe` (0.1.6-win.4 öncesi sürümler `Freehand-Unofficial-Windows-<version>-x64-Setup.exe` kullanıyordu) ve `SHA256SUMS.txt` dosyalarını **indirin**.
3. **İndirmeyi denetleyin:** PowerShell'de `Get-FileHash .\Freehand-*-Windows-*.exe` çalıştırın ve özeti `SHA256SUMS.txt` içindeki o dosyanın satırıyla karşılaştırın.
4. **Doğrulamadan sonra yükleyiciyi çalıştırın.** Dijital olarak imzalanmış yükleyici bile SmartScreen'i tetikleyebilir. GitHub sürümünde beklenen imzalama durumunu, yayımlayıcıyı ve sağlama toplamını doğrulayın; eşleşmezse durun. Kurulum kullanıcı başına kurulum sunar ve klasörü seçmenize olanak verir. 0.2.2-win.4'de yeni kullanıcı başına kurulum varsayılanı `%LOCALAPPDATA%\Programs\freehand-dg` olur. Yükseltmeler geçerli ayrı DG kurulum klasörünü korur. Microsoft'un `freehand-desktop` dizinini asla seçmeyin. Kurulum karma kurulum veya çözümlenmemiş eski kayıt bildirirse durun ve kurtarma rehberliği alın; iki profilden birini kaldırmayın. Etkin çalışmayı bitirip Freehand DG'den çıkın; arka plan hizmeti boşta kalana dek etkin olabilir. Kurulum ve kaldırma, DG'nin kendi yürütülebilir dosyası veya arka ucu çalışırken zorla durdurmak yerine reddeder.
5. Git for Windows hazır olduktan sonra Başlat menüsünden **Freehand DG'yi başlatın**, ardından oturum açın. (Yükseltilmiş kurulum, yeni ad doluysa mevcut yönetilen kısayolunu koruyabilir.)

### Git for Windows'u kurun (gerekli)

Freehand DG depolar, dosya değişikliği izleme ve kabuk komutları için hem **Git** hem **Git Bash** kullanır. Freehand DG'nin doğru çalışması için Git for Windows gereklidir. Son kurulum sayfasındaki işaretlenmemiş isteğe bağlı Git yükleme seçeneği, Git eksik olduğunda yeni kurulumda görünür. Görünürse Freehand DG kurulumunu bitirin, Git'in kendi yükleyicisini tamamlayın, sonra Başlat'tan Freehand DG'yi başlatın. WinGet'in resmi `winget` kaynağındaki `Git.Git` girdisini, etkileşimli seçimleri ve otomatik yükseltmesiz kurulumu kullanır. WinGet Microsoft'un sürdürdüğü katalogdur, Git for Windows projesi tarafından sürdürülmez. WinGet eksikse [resmi Git for Windows indirmesini](https://git-scm.com/download/win) kullanın. İptal, çevrimdışı mod ve atlama Freehand DG kurulumunu geri almaz. Freehand DG kullanmadan önce Git yükleyin. Git kısmen yapılandırıldıysa körü körüne yeniden yüklemek yerine aşağıdaki rehberliği izleyin.

Git kurulumu çok sayıda seçenek gösterdiğinde bu önerileri kullanın. Seçenekler yükleyici sürümüne göre biraz değişebilir; [resmi GUI ayarları başvurusuna](https://gitforwindows.org/mapping-between-git-installer-gui-settings-and-command-line-arguments.html) bakın.

| Kurulum sayfası | Önerilen seçim | Neden |
|---|---|---|
| Hedef / bileşenler | Git Bash dahil normal Git for Windows konumunu ve varsayılan bileşenleri koruyun. Kısayollar, Git GUI, dosya ilişkilendirmeleri ve Git LFS kişisel seçimlerdir. | Standart algılama çalışır; WSL bash bunun yerini tutmaz. |
| Varsayılan düzenleyici | Nano, veya zaten yüklüyse Visual Studio Code / tercih ettiğiniz düzenleyici. | Commit mesajları için kullanabileceğiniz düzenleyiciyi seçin; Vim gerekli değildir. |
| İlk dal adı | `main` ile geçersiz kılın. | Yalnızca yeni depoları etkiler; mevcut dallar değişmez. |
| PATH | **Git from the command line and also from 3rd-party software** (orta seçenek, güvenilir Freehand DG kullanımı için gerekli). | Freehand DG, PATH üzerinde `git.exe` gerektirir; Windows sistem komutlarını Unix araçlarıyla genel olarak değiştirmekten kaçının. |
| SSH yürütülebilir dosyası | Paketlenen OpenSSH. | Ayrı SSH kurulumu olmadan çalışır. Mevcut yönetilen SSH yapılandırması bunun yerine harici OpenSSH kullanabilir. |
| HTTPS aktarımı | Yerel Windows Secure Channel kitaplığı (Schannel); OpenSSL de desteklenir. | Özellikle yönetilen bilgisayarlarda kullanışlı olan Windows sertifika güvenini kullanır. TLS doğrulamasını asla kapatmayın. |
| Satır sonları | Olduğu gibi checkout, Unix tarzı satır sonlarıyla commit (platformlar arası kod için önerilir). | İstenmeyen dönüştürmelerden kaçının; deponun `.gitattributes` dosyasına ve proje politikasına daima uyun. |
| Git Bash terminali | MinTTY (varsayılan) veya tercih ederseniz Windows konsolu. | Freehand DG'nin iç terminalini değil, etkileşimli Git Bash pencerenizi etkiler. |
| Varsayılan `git pull` davranışı | Yalnızca fast-forward (önerilir). | Dallar ayrışırsa Git durur ve karar vermenizi ister; sessizce birleştirme veya rebase yapmaz. |
| Kimlik bilgisi yardımcısı | Git Credential Manager. | Gerektiğinde güvenli tarayıcı tabanlı oturum açma. GitHub CLI ayrı ve isteğe bağlıdır; gizli bilgileri asla sohbetlere yapıştırmayın. |
| Ek / deneysel seçenekler | Dosya sistemi önbelleğini etkinleştirin; proje açıkça gerek duymadıkça ve ana bilgisayar desteklemedikçe sembolik bağlantıları kapalı bırakın. Deneysel seçenekleri varsayılanlarında bırakın. | Ek Windows değişikliklerinden ve izin gereksinimlerinden kaçının. |

Git kurulumundan sonra terminalinizi kapatıp yeniden açın. **Yeni PowerShell** içinde denetleyin:

```powershell
git --version
where.exe git
```

Sonra Başlat'tan **Git Bash** açıp çalıştırın:

```bash
bash --version
git --version
```

İkisi de sürüm döndürmelidir. PowerShell Git'i bulamıyorsa Git yükleyicisini yeniden açıp orta PATH seçeneğini seçin veya yöneticinize danışın. Git Bash kullanılamıyorsa normal Git for Windows dağıtımını yükleyin. Freehand DG'yi yeniden başlatın ve **Ayarlar → GitHub → Araçlar** bölümünü denetleyin. Kuruluşunuzun onaylı kurulum ve güvenlik politikalarına uyun. Mevcut Git ayarları, depolar, kimlik bilgileri ve Git kurulumları Freehand DG kurulumu veya kaldırıcısı tarafından değiştirilmez ya da kaldırılmaz.

### Güncellemeler size nasıl ulaşır?

Yeni Microsoft sürümlerinin otomatik denetimi (`watch-upstream`) şu anda kapalıdır. ADADP, GitHub'da DG sürümü yayımladığında masaüstü uygulaması, ayarlarınıza göre denetleyip indirebilir.

```mermaid
flowchart TD
    RL["ADADP GitHub’da Freehand DG sürümü yayımlar"]
    RL --> A["Uygulama başlangıçtan 15 sn sonra<br/>ve her saat (anahtar açıksa) sessizce<br/>veya Yardım → Güncellemeleri denetle… ile denetler"]
    A --> Q{"Daha yeni<br/>sürüm?"}
    Q -- "hayır" --> Z["Bir şey gösterilmez<br/>(güncelleme penceresi güncel der)"]
    Q -- "evet" --> D{"Arka planda<br/>indirme açık mı?"}
    D -- "hayır" --> AV["Bildirim: Güncelleme mevcut.<br/>İndir"]
    AV --> V
    D -- "evet" --> V["Sessizce indir, latest.yml<br/>içindeki SHA-512 özetini denetle"]
    V --> RS["Bildirim: Güncelleme hazır.<br/>Güncellemek için yeniden başlat"]
    RS --> IN["Arka plan hizmeti durabildiğinde<br/>yeniden başlatma veya çıkışta yüklenir"]
    IN --> WN["Yeni sürümün ilk başlangıcı:<br/>Yenilikler bir kez açılır"]
```

Uygulama yalnızca adadp/freehand-dg sürümlerini okur, Microsoft sürüm akışlarını asla okumaz. 0.1.5-win.3'ten beri diğer masaüstü uygulamaları gibi güncellenir: sessizce denetler ve indirir, güncelleme hazır olduğunda kenar çubuğunun alt bilgisi üzerinde küçük bildirim gösterir; **Güncellemek için yeniden başlat** yükler ve Freehand DG'den çıktığınızda da yüklenebilir. Ayarlar → **Genel** → **Güncellemeler** bölümündeki iki anahtar (**Güncellemeleri otomatik denetle**, **Güncellemeleri arka planda otomatik indir**) varsayılan olarak açıktır. Yardım → **Güncellemeleri denetle…**, denetimi, yeni sürümü ve notlarını, indirme ilerlemesini ve **Güncellemek için yeniden başlat** seçeneğini gösteren güncelleme penceresini açar.

Otomatik indirmeler kapalıyken bildirim **Güncelleme mevcut** der ve **İndir** sunar. Güncelleme penceresinde **Daha sonra** indirilmiş güncellemeyi sonraki başlatma veya çıkış için korur. Güncelleme sonrasında **Yenilikler** penceresi kendi kendine bir kez açılır: **Yardım → Yenilikler** ile aynı penceredir; tüm sürümler solda listelenir ve en yenisi seçilir (aşağıdaki tabloya bakın).

### Freehand DG'yi kapatma ve güvenli yükseltme

- **Simge durumuna küçült** (`–`) Freehand DG'yi görev çubuğunda bırakır. **Kapat** (`X`) varsayılan olarak pencereyi bildirim alanında gizler.
  Geri getirmek için bildirim alanı simgesine tıklayın. Ayarlar → **Genel** bölümünde **Kapatırken bildirim alanına küçült** seçeneğini kapatırsanız
  son pencereyi kapatmak masaüstü uygulamasından çıkar.
- **Dosya → Freehand'den tamamen çık** (Ctrl+Q) veya bildirim alanı menüsünün tam çıkış seçeneği taslakları kaydeder ve boşta olan yerel hizmeti durdurur. Çalışma veya tümleşik terminaller sürüyorsa önce bunları bitirin. Normal pencere kapatma hizmeti çalışır bırakır.
- Varsayılan olarak hizmet **10 dakika etkinlik olmadığında** durur. Konuşma görevi veya terminal çalışırken ya da
  bir Freehand DG sayfası başka tarayıcı sekmesi dahil güncellemeleri dinlemeye devam ederken geri sayım işlemez.
  Masaüstü penceresini kapatmak sabit on dakikalık geri sayımı başlatmaz.
- Yükseltmeden önce etkin görevleri bitirin, taslaklarınızı ve terminal çalışmanızı kaydedin, işiniz bitince çalışan terminalleri durdurun
  ve diğer Freehand DG sayfalarını kapatın. Uygulama içi güncelleme için **Güncellemek için yeniden başlat** seçin. İndirilmiş güncelleme ayrıca
  çıkışta kurulabilir. Hizmet meşgulse veya güvenli biçimde durdurulamazsa Freehand DG kurulumu erteler.
- Bağımsız yükseltmede yükleyiciyi çalıştırmadan önce **Dosya → Freehand'den tamamen çık** veya bildirim alanındaki **Freehand'den tamamen çık** seçeneğini kullanın. Eğer
  Freehand DG'nin hâlâ çalıştığını söylerse yükseltmeyi erteleyin, açık pencere veya sayfaları ve etkin çalışmayı denetleyin ve
  arka plan hizmetine kendiliğinden durması için zaman tanıyın. İstemi aşmak için süreci zorla kapatmayın.
- **0.2.0 tabanlı sürüme yükseltme:** yükseltmeden önce bu bölümün başındaki ayrı ana dizin bildirimini okuyun. Eski veri profili otomatik taşınmaz.
- **Eski kurulumlar.** Yükleyici 0.1.6-win.4'te yeniden adlandırıldı. 0.1.6-win.2 veya öncesini kullanıyorsanız önce eski profili yedekleyin, ardından en yeni DG yükleyicisini elle indirip doğrulayın ve çalıştırın.

### Yerel portun özellikleri

- **Git Bash.** Model komutları, `!commands` ve kancalar Git for Windows'un `bash.exe` dosyasında çalışır. WSL `bash.exe` asla kullanılmaz. Windows yolları kabuk içinde `/c/...` gibi görünür.
- **ConPTY.** Tümleşik terminal, pywinpty olmadan upstream yerel Windows ConPTY kullanır. Önce `FREEHAND_TERMINAL_SHELL`, sonra desteklenen `SHELL`, Git Bash, PowerShell ve en son cmd ayarına uyar. Kullanıcının işlettiği bu terminal ajanın Git Bash aracından farklıdır.
- **ACP.** `freehand acp` Windows'ta Linux ve macOS'taki gibi çalışır: stdin ve stdout üzerinden JSON-RPC. Windows kanalları yoklanamaz; arka plan iş parçacığı stdin okur ve yazmalar engelleyicidir. Windows'taki Python'da Unix soketi yoktur; modelin `freehand mcp` komutlarının oturum MCP sunucularına ulaşmasını sağlayan aracı loopback portunda dinler ve her istek oturumun kendi klasöründe saklanan gizli anahtarı taşır. Bu sunucular kendi süreç gruplarında gizli başlar ve `taskkill /T` ile durdurulur.
- **Gizli konsollar.** Arka plan süreçleri (git, bash, kancalar, MCP sunucuları) konsolsuz başlar; pencere parlamaz. win.2'den beri masaüstü uygulamasının başlattığı başlatıcının hiç konsolu yoktur.

### Windows derlemesinin eklediği özellikler

| Özellik | Tıklama yolu | İşlevi |
|---|---|---|
| GitHub | Ayarlar → **GitHub** | **Araçlar:** gh ve Git for Windows'un yüklü olup olmadığını sürümleriyle gösterir; komutu gösterip onay istedikten sonra **winget ile yükle…** sunar.<br/>**Hesap:** **GitHub ile oturum aç** `gh auth login --web --git-protocol https` çalıştırır. Tek kullanımlık kod **Kodu kopyala** ile gösterilir ve github.com/login/device açılır. Oturum açıldığında **Git kimlik bilgilerini yapılandır** (`gh auth setup-git`) ve **Oturumu kapat…** sunulur.<br/>**MCP:** **GitHub MCP sunucusu ekle** anahtarı `https://api.githubcopilot.com/mcp/` ekler. Başlığı `Bearer ${gh:token}` olduğu için Freehand DG her seferinde gh'ye belirteci sorar ve asla saklamaz. |
| MCP yükleyicisi | Ayarlar → **MCP sunucuları** → **Kayıt defterinden / depodan ekle** | Resmi MCP Kayıt Defteri'nde arar veya GitHub depo URL'si alır. npm (`npx`), PyPI (`uvx`), Docker görüntüleri ve uzak sunucuları (akışlı HTTP, SSE) destekler. Siz onaylamadan hiçbir şey çalışmaz. |
| Beceri yükleyicisi | Ayarlar → **Beceriler** → **Yükle…** | GitHub deposu, `tree/<branch>/<path>` klasörü veya `.zip` okur. Bulduğu becerileri listeler, ön bilgilerini denetler ve **Yükle** seçtikten sonra her birini bütün olarak beceri klasörüne yükler. |
| İçe aktar… | Ayarlar → **Beceriler** → **İçe aktar…** | Tek `SKILL.md` için. win.3'ten beri burada seçilen `.zip` Yükle… önizlemesini açar. Diğer metin olmayan dosyalar mesajla reddedilir. Ad, ön bilgilerden veya dosya adından oluşturulan kısa addan gelir. |
| Kapatırken bildirim alanına küçült | Ayarlar → **Genel** | **Varsayılan olarak açık.** Pencereyi kapatmak onu bildirim alanı simgesine gizler. Geri getirmek için simgeye tıklayın. Simgenin menüsünde **Freehand DG'yi göster**, **Güncellemeleri denetle…** ve **Freehand'den tamamen çık** vardır. İlk seferinde bildirim Freehand DG'nin bildirim alanında çalıştığını söyler. Açık tam çıkış, taslakları kaydettikten sonra boşta olan hizmeti durdurur; etkin çalışma veya tümleşik terminaller engeller. |
| Hakkında | **Yardım → Freehand DG hakkında** | Derleme sürümü, upstream sürümü ve commit'i, gayriresmî bildirim, telif hakkı ve depo, lisans ile üçüncü taraf bildirimleri bağlantıları içeren ayrı pencere. Temayı ve dili izler, `Esc` veya başlık çubuğu kapatma düğmesiyle kapanır. |
| Güncellemeler | Otomatik; **Yardım → Güncellemeleri denetle…**; Ayarlar → **Genel** → **Güncellemeler** | Başlangıçtan 15 saniye sonra ve uygulama açıkken her saat (bilgisayar uykudan uyandığında da) sessizce denetler, arka planda indirir ve kenar çubuğunda **Güncelleme hazır → Güncellemek için yeniden başlat** gösterir; çıkarken de kurulabilir. **Güncellemeleri denetle…**, güncelleme penceresini açar (denetleniyor, güncel, yeni sürüm ve notları, ilerleme, yeniden başlatma veya hata nedeni). İki anahtar varsayılan olarak açık: otomatik denetimler ve otomatik indirmeler. |
| Başlangıç seçenekleri | Ayarlar → **Genel** → **Başlangıç** | İkisi de **varsayılan olarak kapalı**: **Freehand DG'yi ekranı kaplayacak şekilde başlat** ve **Freehand DG'yi tam ekran başlat**. Sonraki başlangıçta uygulanır; pencere yine tema renginde gizli açılır ve sayfa çizildiğinde ekranı kaplamış veya tam ekran görünür. İkisi birlikte uygulanamaz: birini açmak diğerini kapatır (ayar dosyasında ikisi varsa tam ekran önceliklidir). `F11` tam ekrandan çıkar. Pencerenin son olağan konumu hatırlanır; böylece ekran kaplamayı veya tam ekranı bitirince geri gelir, artık bağlı olmayan ekranın konumu bırakılır. |
| Yenilikler | Güncellemeden sonraki ilk başlatmada kendi kendine açılır; **Yardım → Yenilikler**; Ayarlar → **Hakkında** → **Yenilikler** | Hakkında ve güncelleme penceresi gibi pencere (temalı, İbranice'de sağdan sola, parlamasız, `Esc` veya başlık çubuğuyla kapanır). Her sürümü solda listeler; en yeni başta ve seçili; seçilen sürüm için iki bölüm gösterir: **özgün FreeHand'in değişiklikleri** (her upstream sürümüne dayanan ilk sürümle gösterilir) ve **bu Windows derlemesinin değişiklikleri** (eklenen, değiştirilen, düzeltilen). Güncelleme sonrasında kendiliğinden veya menüden açıldığında aynı görünür ve çalışır. Alt bilgideki **Sonraki açılışta tekrar göster** kutusu her açılışta kapalıdır; pencereyi herhangi bir şekilde kapatmak notları görülmüş işaretler ve yalnızca kutu işaretlenirse sonraki başlangıçta görünürler. Yeni kurulum hiçbir şey göstermez. |
| Freehand DG Kılavuzu | **Yardım → Freehand DG Kılavuzu** (`F1`) veya Ayarlar → **Freehand DG Kılavuzu** → **Kılavuzu aç** | Kılavuzu ayrı pencerede açar. Çevrimdışı çalışır: Markdown görüntüleyici ve Mermaid diyagramları uygulamayla paketlenir; internetten hiçbir şey yüklenmez. Soldaki İçindekiler listesi ve `#` bağlantıları sayfa içinde atlar, web bağlantıları varsayılan tarayıcıda açılır, renkler uygulama temasını izler (pencere beyaz parlama olmadan bu temayla açılır). |
| İbranice | Ayarlar → **Görünüm** → **Dil** → **עברית** | Arayüz metnini (kenar çubuğu, ayarlar, paneller, düğmeler, araç ipuçları) çevirir. Freehand DG, MCP, GitHub, Git, gh, `SKILL.md` ve `AGENTS.md` gibi adlar İngilizce kalır. Masaüstü menüleri (Dosya, Düzenle, Görünüm, Pencere, Yardım), bildirim alanı menüsü, güncelleme ve kurtarma iletişim kutuları ve **Freehand DG hakkında** penceresi de dili izler; dil değiştirirken menüler anında değişir. 0.1.5-win.2'den beri tüm sayfa sağdan sola yerleşir, kenar çubuğu sağdadır ve dil değişince anında değişir. Kod, yollar, terminaller ve diyagramlar soldan sağa kalır; her sohbet mesajı kendi metnini izler, dolayısıyla İngilizce yanıt soldan sağa okunur. Kılavuz İbranice (`FREEHAND-MANUAL.he.md`) sağdan sola açılır; dosya eksikse İngilizceye döner. Model listesinde ve gönder düğmesinin yanındaki model etiketinde modelin marka simgesi, hem İbranice hem İngilizce'de adından önce boşluğu korur. |
| Temalar | Ayarlar → **Görünüm** → **Tema** | Sistem, Açık ve Koyu dışında: **CAB Parchment**, sıcak kâğıt teması ve **Omarchy (Tokyo Night)**, koyu mavi tema; ikisi de ADADP CAB uygulamasının renklerini kullanır. Sayfayı, Ayarlar'ı, açılır listeleri, kılavuzu ve diyagramlarını, ayrıca Hakkında'yı renklendirir. |

```mermaid
flowchart TD
    S["Ayarlar → MCP sunucuları →<br/>Kayıt defterinden / depodan ekle"] --> Q["MCP Kayıt Defteri’nde arayın<br/>veya GitHub depo URL’si yapıştırın"]
    Q --> C["Sunucu seçin"]
    C --> W["Nasıl çalıştırılacağını seçin:<br/>npx, uvx, docker veya uzak"]
    W --> F["Ayarları doldurun; gizli bilgiler<br/>parola alanlarına girilir"]
    F --> P{"Çalışma zamanı yüklü mü?<br/>Node.js, uv, Docker"}
    P -- "hayır" --> WI["winget ile yükle…<br/>(onaydan sonra)"]
    WI --> RV
    P -- "evet" --> RV["İncele ve ekle…: tam komut,<br/>kaynak, gizli bilgilerin yeri"]
    RV -- "iptal" --> S
    RV -- "Ekle ve test et" --> ST["Gizli bilgiler Windows Kimlik Bilgisi<br/>Yöneticisi’nde Freehand/NAME olarak kayıtlı"]
    ST --> CF["Sunucu config.json’a yazılır;<br/>yalnızca gizli bilgilerin adını içerir"]
    CF --> TT["Test: sunucunun araçlarını listele"]
```

### İsteğe bağlı Anthropic önbellek yenilemesi

Windows ücretli önbellek yenilemeyi varsayılan olarak kapalı bırakır. Normal Anthropic oturumunda uzun komut sırasında önbelleğe alınmış istemi yenilemek, yanıt görünmese bile sağlayıcı ücreti doğurabilir. Oturum toplamı bu ücretleri içerir ve ayrı kaydeder. Delivery Guard bu yenilemeleri her zaman devre dışı bırakır.

Etkinleştirmek için `config.json` dosyasındaki mevcut JSON nesnesine `"cache_keepalive_s": 240` alanını ekleyin. Sıfırdan büyük, 300 saniyeden küçük aralık seçin. Kapatmak için `0` veya `null` yapın. Kayıtlı oturum açıkça yapılandırılmış aralığı koruyabilir.

Önbellek yenilemesi kapalı örnek yapılandırma:

```json
{"cache_keepalive_s": 0}
```

### Delivery Guard 0.3.0

**Buradan başlayın.** Değişen kod ve değişen test beklentisinin açıkça etiketlenmiş rehberli simülasyonları için **Delivery Guard'ı deneyin** seçeneğini kullanın. Bu örnekler model çağrısı, dosya veya teslimat kararı oluşturmaz. Gerçek bir inceleme için **Değişikliklerimi incele** seçeneğini kullanın ve Git'te mevcut bir metin diff'i seçin. Bilerek göndermeden önce gereksinimi, gönderilecek metni ve yolu inceleyin. Stage edilmiş bir diff'i incelemeden önce amaçlanan değişiklikleri stage edin.

Tamamlanan incelemenin ardından **Kanıtı görüntüle** seçeneğini seçip tam olarak o inceleme makbuzu için mühür oluşturun. Form hataları seçilen incelemeyi ve girilen alanları korur. İncelemeye bağlı onay, incelemesiz manuel onay ve geçmiş kararlar farklı etiketlere sahiptir; başarılı kontrol kabul değildir. Bağlı kanıt değişirse yeni inceleme yapıp yeni makbuzu mühürleyin. Son kontrol zamanı sürekli izleme değil, bir gözlem belirtir. Karar vermeden önce güncel durumu kontrol edin. Kabul, belirli bulguyu çözmeden veya teslimatı onaylamadan kabul eder. İsteğe bağlı Commit tavsiyesi, onay sırasında yeni tarama yapmadan veya Git'i engellemeden son kaydedilen kanıtı ve doğrulanmamış kapsamı bildirir.

[İnceleme demosunu izleyin](https://freehand.adadp.com/#demo) (35 saniye) · [Faturalama örneğini izleyin](https://freehand.adadp.com/#evidence) (42 saniye)

Faturalama örneğinde inceleme `return subtotal + tax` ifadesini kapsar. Siz kanıtı mühürlemeden önce biri `+ tax` kısmını kaldırır. Delivery Guard değişikliği algılar ve **Onayı kaydet** seçeneğini devre dışı bırakır. Karar vermeden önce güncellenmiş farkı inceleyip yeni makbuzu mühürleyin. Model yanıtı senaryoludur. Yerel kanıt kontrolü test amaçlı Git projesinde çalışır.

**Rota ve makbuz.** Gönder'in yanındaki gösterge Normal sohbet, korumalı Review veya yerel Probe, Work ya da Verify gösterir.
Gönderilecek metnin önizlemesi seçilen bağlantıyı, süre sınırını ve deneme sınırını tanımlar; başlık
Review gövdesinin parçası değildir. Gönderdiğinizde ana bilgisayar yeniden denetler. Engellenen veya geçersiz komut taslağı değiştirmez. Makbuz
izin verilen, ayrılan ve gönderilen denemeleri, yerel temizliği, gözlemlenen kullanımı ve kabul HOLD durumunu ayırt eder.
Eksik kullanım Bilinmiyor'dur. Git'in Seçilen farkı incele işlemi açık inceleme önizlemesi açar; gereksinim ekleyin ve
göndermeden önce seçilen metni ve tarafı denetleyin. Fark değişirse yenileyip tekrar seçin. Kopyala, dolu
taslağı korur. Son kontrol noktasından sonraki değişiklikler paneli Git durumuyla değil, konuşma kontrol noktasıyla karşılaştırır;
elle düzenlemeler de dahildir. Depo değişikliklerini görmek için Git değişikliklerini görüntüle kullanın. Freehand DG görüntüleme adı
mevcut yüklü ürün veya profil kimliğini değiştirmez.

**Ekle** yanındaki **Delivery Guard** kalkanını seçin. Panel **Probe**, **Review**, **Work** ve **Verify** listeler. Kalkan, yerel yetenek kontrolü olan Probe üzerinde açılır. Eğik çizgi menüsünden `/adadp-delivery-guard` seçmek göndermeden aynı paneli açar. Her iki Probe biçimi için **Parametreler ve sınırlar** bölümünü genişletin. **Örnek ekle** uygun boş oluşturucuyu hiçbir şey göndermeden doldurur; örneği düzenleyin ve açıkça **Gönder** seçin. Oluşturucuda metin (boşluklar bile), ek varsa veya meşgulse bunun yerine **Kopyala** kullanın. Paneli açmak veya kapatmak Guard'ı etkinleştirmez ya da taslağı değiştirmez.

Delivery Guard'ı planı denetlemek, eksik gereksinimi fark etmek veya dosyalarınıza dokunmadan küçük metin değişikliğini deneyip doğrulamak için kullanın. Paketlenmiştir ve varsayılan olarak kapalıdır. Yalnızca doğrudan sohbet kutusundan gönderdiğiniz komut onu başlatır. Normal sohbet değişmez; her komut bir tur için geçerlidir.

**Probe ile başlayın.** Bunlardan birini ayrı satıra yapıştırın. Model çağırmadan yerel yetenekleri denetler. İkinci biçim eğik çizgi önerileri olmasa bile çalışır.

~~~text
/adadp-delivery-guard DG/1 probe
~~~

~~~text
DG/1 invoke=adadp-delivery-guard probe
~~~

**Metni inceleyin.** Komutu ilk karakterden başlatın, seçenekler arasında boşluk kullanın ve isteği sonraki satıra koyun. Ana bilgisayar inceleme metninizi sabit talimatlarla gönderir. Önceki sohbeti, proje talimatlarını ve ekleri dışarıda bırakır. Normal Freehand DG model bağlantınızı kullanın. Araçlar, alt ajanlar, geri dönüş veya otomatik yeniden deneme olmadan en fazla bir model denemesi yapar. İlgili gereksinimleri veya kontrol noktasını metne dahil edin.

~~~text
/adadp-delivery-guard DG/1 mode=review wall=30s calls=1 tools=0 agents=0 require=timer,calls,tools,agents
Ticket IDs must remain exact and distinct. Does this diff meet that requirement?
-Maya=0042
+Maya=42
 Leo=42
~~~

**Satır içi Work ve Verify.** Yeni konuşmada önce Work, sonra aynı konuşmada ayrı mesaj olarak Verify gönderin. Work sağladığınız metinde tek tam eşleşmeyi değiştirir ve yerel konuşmada özel aday kaydeder. Verify tam kayıtlı adayı beklenen metninizle karşılaştırır. Verify örneği bu örneğin özetini zaten içerir; kendi metniniz için Work makbuzundan aday özetini kopyalayın. Hiçbir komut model çağırmaz veya proje dosyası açmaz. Bu örneklere gizli bilgi yapıştırmayın.

~~~text
/adadp-delivery-guard DG/1 mode=work order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"baseline":"state=draft","find":"draft","replace":"ready","expected":"state=ready"}
~~~

~~~text
/adadp-delivery-guard DG/1 mode=verify order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"candidate":"444cd35535a17281c7002994c0df5f1d131a95415fe9073ddc6a45be050f8828"}
~~~

| Seçenek | Anlamı |
|---|---|
| `mode` | Metin incelemesi için `review`, tek tam metin değişikliği için `work`, kayıtlı sonucu denetlemek için `verify`. |
| `wall` | Bu turun süre sınırı: ardından `s` (saniye) veya `m` (dakika) gelen pozitif tam sayı. |
| `calls`, `tools`, `agents` | Üçünü de ekleyin. Review için `1/0/0`, Work veya Verify için `0/1/0` kullanın. Tek satır içi işlem yerel metin işlemidir, araç çalıştırma izni değildir. |
| `order`, `batch` | Yalnızca Work ve Verify için gerekli. Her ada ASCII harf veya rakamla başlayın; yalnızca harf, rakam, alt çizgi veya kısa çizgi kullanın (en fazla 64 karakter). Adayı doğrularken aynı emir, grup ve tahsisi yeniden kullanın. |
| `allocation` | Work/Verify için gerekli ve emir için sabit. Üç pozitif tam sayı: toplam işlem süresinin milisaniyesi, toplam ana bilgisayar işlemleri ve en fazla Work grubu. `30000:10:5`, 30 saniye, 10 işlem ve 5 grup anlamına gelir. Work ve yeni Verify birer işlem harcar. Tam kayıtlı kontrolü yeniden kullanmak hiçbir işlem harcamaz. |
| `require`, `tokens` | Review'daki isteğe bağlı `require`, ana bilgisayarın uygulaması gereken virgülle ayrılmış denetimleri listeler (örneğin `timer,calls,tools,agents`). `tokens` eklemeyin: kesin belirteç sınırları desteklenmez. Kullanılamayan zorunlu denetim HOLD döndürür. |

**Tıkanmalar ve bütçeler.** Bu kurallar tüm projeye değil, tek konuşmadaki tek emre uygulanır. İki farklı düzeltme kontrolde başarısız olursa veya iki grup hâlâ denetlenmediyse yeni Work bekletilir. Bütçe elverirse mevcut adayları hâlâ doğrulayabilirsiniz. En çok kullanılan bütçe boyutu **%70**'te bir uyarı tetikler ve **%85**'te yeni Work'ü engeller. Toplam süre sonuna (**%100**) ulaşıldığında etkin işlem başarıya ulaşamaz. İşlem hakkı doluysa ücretlendirilen yeni işlemler engellenir; grup hakkı doluysa yeni gruplar engellenir, aksi hâlde uygun Verify engellenmez. Tam kayıtlı kontrol yeniden kullanılabilir. Genel proje Work/Verify ve proje genelindeki bütçeler desteklenmez.

**Makbuzu okuyun.** `FINISHED` ana bilgisayarın adımı tamamladığı anlamına gelir; Verify eşleşmeme bildirebilir ve tam eşleşme bile sürüm onayı değildir. `HOLD` bir ön koşulun eksik olduğu veya ana bilgisayarın adımı reddettiği anlamına gelir. İlk satırı denetleyin, ekleri kaldırın ve Verify için aynı emir, grup ve özeti kullanın. Kişisel becerinin adı aynıysa ikisi de çalışmaz; yeniden denemeden önce ad çakışmasını çözün. `TIMEOUT` veya `CANCELLED`: yeniden göndermeden önce yerel temizliği bekleyin; ana bilgisayar sağlayıcının ne zaman durduğunu doğrulayamaz. `BUDGET_STOP`: engellenen grubu tekrar denemek yerine izin veriliyorsa önceden kayıtlı sonucu denetleyin. `INCOMPLETE` veya `ERROR`: makbuzu inceleyin; kayıtlı kesintili rezervasyon yeniden açmada sıfırlanmaz. Değişmemiş çalışmayı tekrar denemeyin veya yalnızca sınırı sıfırlamak için yeni emir başlatmayın.

**Doğrulanabilir teslimat kanıtı (isteğe bağlı, 0.1.6-win.4'ten beri).** Bu yerel komutlar ne istendiğini, neyin incelendiğini ve kimin karar verdiğini kaydeder. Asla model veya ağ çağırmazlar ve komutu göndermedikçe hiçbir şey kaydedilmez. Her biri parmak izlerini **Kanıt** bölümünde gösteren ana bilgisayar makbuzu yazar; kabul HOLD olarak kalır.

```text
/adadp-delivery-guard DG/1 evidence=seal
{"requirement":"Ticket IDs stay distinct.","scope":"src/","exclusions":"docs/","files":["src/billing.py"]}
```

- `evidence=seal`, gereksinimin, beyan edilen kapsamın, hariç tutulanların ve proje durumunun (Git HEAD, değişiklikler ve seçilen dosyalar) SHA-256 parmak izlerini kaydeder. Tamamlanmış bir Review makbuzuna bağlamak için `"review":"<run>"` ekleyin. Ana bilgisayar, modeli çağırmadan önce süreyle sınırlı bir ilk çalışma alanı gözlemini tamamlar ve ayrı bir son gözlemi kaydeder. Modelin süre sınırı uzatılmaz. Mühürleme, başlangıç, bitiş ve mühürleme gözlemlerinin tutarlı ve eksiksiz olmasını gerektirir; inceleme sırasında veya mühürlemeden önceki değişiklikler ayrışmaya, kullanılamayan, tutarsız ya da tamamlanmamış gözlemler ise eksik kanıta yol açar. Tamamlanmamış, güncel olmayan, ayrışmış veya eksik bağlı kanıtın onaylanması reddedilir. Modele gönderilen girdi, gözlemlenen çalışma alanı durumu ve mühürlenen kapsam birbirinden ayrıdır; bir dosyanın mühürde bulunması, modelin o dosyayı incelediğinin kanıtı değildir. Bağımsız mühür `CAPTURED` durumudur, model incelemesi değildir.
- `evidence=status` son mührü (veya `{"seal":"<run>"}`) projenin şimdiki durumuyla karşılaştırır ve commit, çalışma ağacı değişiklikleri veya incelenen dosya değiştiyse kanıtı **güncel değil** işaretler. Gereksinimin hâlâ mühürlenmiş olan olduğunu denetlemek için `{"requirement":"..."}` ekleyin.
- `{"decision":"approved"}` veya `{"decision":"rejected"}` ile `evidence=approve`, yerel operatör kararını ana bilgisayar sonucundan ayrı kaydeder. Makbuz UTC zamanını, yerel işlemin kaynağını, tam mührü, bağlı incelemeyi (varsa), kanıt parmak izini ve mevcut tavsiye niteliğindeki kayıtları birbirine bağlar. Kimlik bağımsız olarak doğrulanmaz; eski kayıtlar özgün atıflarını korur. Güncel olmayan, ayrışmış, eksik veya tamamlanmamış bağlı incelemeler ve son eksik tavsiye niteliğindeki kontroller onaylanamaz. Hiç çalıştırılmamış tavsiye niteliğindeki kontroller isteğe bağlıdır. Karar GitHub birleştirmelerini yetkilendirmez.
- `evidence=status` çıktısındaki tam `seal`, `check` makbuzu ve `finding` kimliği ile `evidence=acknowledge` kullanın; isteğe bağlı `note` ekleyebilirsiniz. Kabul bildirimi, kayıtlı belirli bulgunun kabulüdür; çözümünün veya teslimat onayının kanıtı değildir. Yeni bir kontrol veya mühür bu bildirimi devralmaz. Kabul bildirimi isteğe bağlıdır; eksik kontroller hâlâ onayı engeller.
- `evidence=checkwash`, yerel CheckWash motorunu değil, mevcut deneysel yerel test bütünlüğü kontrollerini çalıştırır. `evidence=checkwashrun`, paketlenmiş CheckWash 0.13.2'yi açıkça çağırır; `{"seal":"<run>","base":"<full base commit>","head":"<full head commit>"}` sağlayın veya kanıt çekmecesinden CheckWash çalıştır seçeneğini seçin. Güncel, temiz bir Git mührü, commit edilmiş tam ham baytlar, boş olmayan bir ata commit aralığı ve desteklenen normal Git for Windows nesne deposu gerektirir. Her iki commit kimliği de tam ve küçük harfli olmalıdır. Geçici yerel kopya yok sayılan ve izlenmeyen içeriği dışarıda bırakır, arındırılmış ortam ve sabit Git yolu kullanır; bulguları hiçbir zaman yüklemez. Ortak 30 saniyelik süre sınırı, 6.000 nesne/yol sınırı, 32 MiB nesne/paket sınırları, 256 KiB çıktı sınırı ve 200 bulgu sınırı geçerlidir. Sığ/alternatif/promisor nesne depoları, bağlı çalışma ağaçları, yeniden ayrıştırma noktaları, alt modüller, doğrulanmamış filtreler veya kodlama, okunamayan girdiler ve desteklenmeyen veya boş aralıklar reddedilir ya da açıkça eksik/uygulanamaz olarak belirtilir. Kabul edilmiş ancak eksik sonuç, eksiksiz bir tekrar çalıştırmaya kadar onayı engeller. Yerel motorun başarılı sonucu tavsiye niteliğinde bulgular içerebilir; sessizlik doğruluğu veya hedefin incelendiğini kanıtlamaz.
- `evidence=offscript`, operatör tarafından sağlanan ve tam mühürle bağlantılı bir kaydı içe aktarır. Eski `commit` ve `result` (`PASS` veya `FAIL`) biçimi hâlâ desteklenir. Daha kapsamlı `record`, `base`, `head`, `exit_code`, isteğe bağlı `contract_sha256` ve `adapter` (schema_version, gate, version, verdict ve findings) içerir. Gerçek kayıt ve adaptör özetleri, beyan edilen harici karma değerlerden ayrı tutulur. Görevden bağımsız kaynak adaptörü `scripts/offscript-checkwash-adapter.py --repo CHECKOUT --base BASE --head HEAD`, OffScript protokolü v1 (allow/0, flag/1, error/2) çıktısını üretir; görev sözleşmeleri desteklenmez. Geçit sonucu onay değildir; içe aktarılan kaynak bilgisi operatör tarafından sağlanır, bağımsız doğrulanmaz. Kör deney derlemi veya puanlama dahil değildir.
- Kanıt çekmecesi, yerel CheckWash ve kabul bildirimi dahil olmak üzere aynı yerel işlemleri sunar. Çekmeceyi açmak, normal sohbet, yeniden oynatma veya kanıt içe aktarma motoru asla başlatmaz. Çalışan kontrol, ilgisiz konuşma işlemlerini kesmeden iptal edilebilir.
- `evidence=export` mühürlenmiş commit'e bağlı **PR'ye hazır yerel raporu** (Markdown) konuşma klasöründe `delivery-guard-evidence/` altına yazar. Yazmadan raporu görmek için `{"preview": true}` ekleyin. Kaydetme önizlenen raporun SHA-256 özeti olan `"expected_digest"` gerektirir; önizlemeden sonra kanıt değiştiyse kaydetme reddedilir, hiçbir şey yazılmaz ve değişen raporu tekrar önizlersiniz; kayıtlı dosya tam olarak önizlediğinizdir. Pull request için etiketlemek üzere `{"pull_request":12}` ekleyin; onsuz dosya yerel commit'e sabitlenmiş alternatiftir. Belirteçler, gizli bilgiler ve mutlak yerel yollar kaldırılır, ancak gizleme mümkün olduğu ölçüde yapılır: paylaşmadan önce raporu önizleyip denetleyin. GitHub'a hiçbir şey yüklenmez veya yazılmaz.

**Teslimat kanıtı çekmecesi.** Konuşma başlığındaki **Kanıt** düğmesiyle veya Delivery Guard makbuzundaki **Kanıtı görüntüle** ile açın. Yirmi dil ve dört temada da görünür kalan konuşmanın yanında durur. Kanıtın güncel, güncel olmayan veya eksik olduğunu, ana bilgisayar sonucunu (Yakalandı veya bağlı inceleme sonucu) kararınızdan (Bekliyor, Onaylandı veya Reddedildi) ayrı ve mühürlenen girdileri, parmak izlerini ve kapsamı **Parmak izleri ve kapsam ayrıntıları** altında gösterir. **Tavsiye niteliğindeki kontroller** (**Onay değil** işaretli) altında test bütünlüğü kontrolünü çalıştırabilir ve OffScript kaydı ekleyebilirsiniz. **Güncel durumu denetle**, **Yeni mühür...**, **Onayı kaydet...**, **Reddet...** ve **Dışa aktar...** düğmeleri yazılan komutlarla aynı yerel işlemleri çalıştırır; **Dışa aktar...** kaydetmeden veya kopyalamadan önce PR'ye hazır yerel rapor önizlemesini gösterir. Onay ve ret yalnızca siz onayladığınızda gerçekleşir. Makbuzda **Kanıtı görüntüle** kendi mührünü, inceleme makbuzunda incelemeye bağlı son mührü açar. Çekmece istekleri ve onayları konuşmaya ve seçilen mühür ya da incelemeye bağlıdır; konuşma, mühür veya incelemeyi değiştirmek başka konuşmanın veya seçimin kanıtını asla göstermez ya da değiştirmez. Henüz mührü olmayan inceleme makbuzunda **Kanıtı görüntüle**, sonraki ilgisiz mühür yerine **Bu inceleme için mühür yok** gösterir ve mühür formunda o incelemeyi önceden seçer. İlk mühürden önce çekmece ilk mührün bağlanabileceği inceleme makbuzlarını listeler.

Kanıt mühürlendiği konuşmada kalır. Parmak izi içeriğin değişmediğini kanıtlar; onay değildir.

### Sürümler ve sürüm geçmişi

Sürüme `<upstream version>-win.<n>` adı verilir ve `v<version>` etiketi konur. Örneğin `0.1.3-win.3`, FreeHand v0.1.3'ün üçüncü Windows derlemesidir.

| Sürüm | Tarih | Başlıca değişiklikler |
|---|---|---|
| 0.1.3-win.1 | 9 Ara 2026 | FreeHand v0.1.3'ün ilk yerel Windows derlemesi, bu depodan güncellenir |
| 0.1.3-win.2 | 9 Ara 2026 | Kapatırken bildirim alanına küçültme, Freehand DG hakkında, Ayarlar → GitHub, MCP ve beceri yükleyicileri. Düzeltmeler: başlangıç cmd penceresi, yinelenen model grupları, okunamayan açılır listeler, beceri kaldırma |
| 0.1.3-win.3 | 9 Ara 2026 | İçe aktar… `.zip` dosyasını beceri yükleyicisine gönderir ve ikili dosyaları reddeder. CI Beceriler sayfasını yönetir |
| 0.1.3-win.4 | 9 Ara 2026 | **Yardım → Freehand DG Kılavuzu** (`F1`) ve Ayarlar → **Freehand DG Kılavuzu**: bu kılavuz diyagramlı çevrimdışı görüntüleyicide. Ayarlar → Görünüm → Dil bölümünde İbranice (עברית) |
| 0.1.4-win.1 | 9 Ara 2026 | FreeHand v0.1.4 tabanlı: çerezdeki belirteç güvenlik düzeltmesi, matematik ve görüntü önizlemesi, düzenlemelerinizi koruyan Geri Al. Windows yaması, paketlenmiş CLI MCP çalışanlarına taşındı; `freehand acp` henüz yok |
| 0.1.4-win.2 | 9 Ara 2026 | `freehand acp` (ACP oturumları) Windows'ta çalışır. İbranice artık masaüstü menüleri, bildirim alanı, iletişim kutuları ve Hakkında penceresini, 138 ek arayüz dizesini ve İbranice kılavuzu (görüntüleyicide sağdan sola) kapsar |
| 0.1.4-win.3 | 9 Ara 2026 | ACP: Windows engelleyici yazma zaman aşımı ve süreç/yol/kilit testi düzeltmeleri; her iki upstream ACP paketi Windows CI'da zorunlu. |
| 0.1.5-win.1 | 10 Ara 2026 | FreeHand v0.1.5 tabanlı: geri dönüş sıkıştırması, terminalde kaçış dizisi güvenliği ve daha iyi fare kopyalama, özel `~/.freehand`, MCP ve Geri Al düzeltmeleri. Windows yaması taşındı; özel ana dizin kontrolü artık Windows'u bozmaz; yeni sıkıştırma notu için İbranice |
| 0.1.5-win.2 | 11 Ara 2026 | Arayüz sürümü: Kılavuz beyaz parlamadan koyu açılır, her dize için İbranice, İbranice sayfa sağdan sola, CAB Parchment ve Omarchy (Tokyo Night) temaları ve tasarlanmış Hakkında penceresi |
| 0.1.5-win.3 | 11 Ara 2026 | Sessiz otomatik güncellemeler (denetim, arka planda indirme, Güncellemek için yeniden başlat, çıkışta yükle), Ayarlar'da iki anahtar ve mesaj kutuları yerine güncelleme penceresi. İbranice model seçici simgeden sonra boşluk bırakır; Hakkında daha geniş ve Kapat düğmesiz |
| 0.1.5-win.4 | 11 Ara 2026 | **Ayarlar → Genel → Başlangıç** (ekranı kaplayarak başlat, tam ekran başlat), pencere konumu daha iyi korunur; güncelleme sonrası ve **Yardım → Yenilikler** üzerinden **Yenilikler** penceresi, geldiğinizden sonraki her sürüm için özgün FreeHand ve bu derlemenin değişikliklerini içerir; bu kılavuz güncellendi |
| 0.1.5-win.5 | 12 Ara 2026 | Uygulama açıkken artık her saat (önceden dört saatte bir) ve uykudan sonra güncellemeleri denetler. Arka planda: güncellemelerin derlenme, denetlenme ve yayımlanma biçimi (overlay tabanlı kaynak hazırlığı, kaynak kimliği denetimleri, sabitlenmiş araçlar, önce taslak yayımlama). Uygulamanın çalışması değişmez |
| 0.1.5-win.6 | 12 Ara 2026 | Güvenlik güçlendirme: uzak MCP sunucuları başka adreste veya düz HTTP üzerinden kimlik bilgilerinizi alamaz, MCP sunucusu ekleme tam onaylanmış şeyi yükler, daha katı beceri içe aktarma, Windows gizli bilgileri yalnızca Kimlik Bilgisi Yöneticisi'nde, daha katı güncelleme meta veri kontrolleri ve yükleyicilerin imzasız olduğunu belirten daha açık notlar. Yeni özellik yok |
| 0.1.5-win.7 | 15 Ara 2026 | Depo **adadp/freehand-windows** konumuna taşındı (bağlantılar, Hakkında ve güncelleme adresi orayı gösterir; yüklü kopyalar güncellenmeye devam eder). Güncelleme sonrası **Yenilikler** artık **Yardım → Yenilikler** ile aynı tam penceredir, her sürüm soldadır. Tüm uygulama pencerelerinde ince, sade Ayarlar gezinme çubuğu kullanılır. Başka değişiklik yok |
| 0.1.5-win.8 | 15 Ara 2026 | Uygulama genelinde ince, oksuz kaydırma çubukları. **Yenilikler** ayrıntı kaydırma çubuğu pencere kenarındadır, sürüm listesinin kaydırma çubuğu yanında daha fazla boşluk vardır. Windows karşıtlık temaları yerel kaydırma çubuklarını korur. |
| 0.1.6-win.1 | 20 Ara 2026 | FreeHand v0.1.6 tabanlı. Delivery Guard 0.3.0, Windows bağlam menüleri ve isteğe bağlı Anthropic önbellek yenilemesi ekler. Windows klasör işlemlerini ve adlandırılan veya sabitlenen konuşmaların keşfini düzeltir. |
| 0.1.6-win.2 | 22 Ara 2026 | Freehand DG markası, Şerit simgesi, Delivery Guard önizlemesi ve seçilen Git farkının incelenmesi, gelişmiş dosya seçimi ve kontrol noktası Değişiklikler, adlandırılmış taslak konuşmalar ve isteğe bağlı Git for Windows kurulumu. |
| 0.1.6-win.3 | 24 Ara 2026 | Freehand DG Şerit görseli kurulumun hoş geldiniz, bitiş ve başlık sayfalarında, kurulum ve kaldırma programlarında. Delivery Guard Review çevrimdışı önizlemede kayıtlı yenilenebilir ChatGPT oturumunu kabul eder ve açık Gönder'de süresi dolmuş erişim belirtecini yeniler. İnceleme önizlenen bağlantıyı ve hesabı korur; göndermeden önce oturumu kapatmak veya bağlantıyı değiştirmek başka kimlik bilgisi kullanmak yerine durdurur. Kurulum kimliği, klasörler, kısayollar ve kurulum dosyası adı değişmez. |
| 0.1.6-win.4 | 24 Ara 2026 | Hoş geldiniz sayfası iki satırlı sloganı gösterir: "Yapay zekâ ajanlarınıza özgürlük tanıyın." / "Son söz sizin olsun.", İbranice'de eşleşen yazıyla. Kurulum dosyası `Freehand-DG-Windows-<version>-x64-Setup.exe` olarak adlandırılır; güncelleyici önceki adı da kabul eder. Delivery Guard isteğe bağlı yerel kanıt komutları ekler: SHA-256 makbuz parmak izleri, ayrı ana bilgisayar sonucu ve insan onayı, güncel olmayan kanıt işareti, önizlemeli PR'ye hazır yerel rapor, yerel test bütünlüğü kontrolleri (deneysel) ve operatörün sağladığı isteğe bağlı OffScript kayıtları. Mühür Delivery Guard inceleme makbuzuna bağlanabilir; aksi hâlde durum kaydıdır (`CAPTURED`). Eksik kanıt varsayılan olarak reddedilir. Daraltılabilir Teslimat kanıtı çekmecesi kanıtı konuşma yanında gösterir. |
| [0.2.0-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.1) | 27 Ara 2026 | Yerel ConPTY ile Microsoft FreeHand v0.2.0 Önizleme tabanlı. DG ayrı `.freehand-dg` profili kullanır. Eski konuşmalar otomatik içe aktarılmadan yerinde kalır. |
| [0.2.0-win.2](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.2) | 28 Ara 2026 | Arayüz, kılavuzlar ve Yenilikler dokuz dilde mevcut. Yeni kurulumlar varsayılan olarak ayrı DG klasörü kullanır. Kurulum çalışan DG süreçlerini denetler. |
| [0.2.1-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.1-win.1) | 30 Ara 2026 | Geri Al güvenliği, 13 dil, dijital imzalı yükleyici ve bağımsız kabul kaydı. |
| 0.2.2-win.1 | 30 Ara 2026 | Microsoft v0.2.2 geçişi, 18 dil desteği ve sınırlı kontrol noktası depolaması; DG korumaları korundu. |
| 0.2.2-win.2 | 2026-12-31 | Delivery Guard inceleme bağlantısı ve yerel karar atfı, bulgu kabul bildirimi, isteğe bağlı CheckWash ve OffScript kanıtı, güncelleyici notları düzeltmesi. |
| 0.2.2-win.3 | 2026-12-31 | Daha açık Delivery Guard makbuzları sonucu, yerel kararın tam kaynağını ve güncel onay uygunluğunu birbirinden ayırır. Teknik ayrıntılar korunur; pasif durum okumaları konuşmayı doldurmadan denetlenmeye devam eder. |
| 0.2.2-win.4 | 2027-01-01 | Arapça ve Hintçe eklendi; masaüstü arayüzü, kılavuzlar, sürüm geçmişi, erişilebilirlik ve karşılama görselleri artık 20 dili destekliyor. Delivery Guard deneme ekranı belirgin örnek kartları, daha iyi boşluklar, klavye odağı ve temaya uyumlu stille yeniden tasarlandı. Modal pencere açıkken kullanılamayan yerel komutlar devre dışı bırakılıyor ve kapandığında geri yükleniyor. |

### Veriler ve gizli bilgiler nerede tutulur?

| Konum | İçerik |
|---|---|
| `%USERPROFILE%\.freehand-dg\` (veya `%FREEHAND_HOME%`) | Oturumlar, `config.json` (ayarlar ve MCP sunucuları), `auth.json` (model oturumu ve anahtarlar), `skills\`, `AGENTS.md`, anlık görüntüler |
| Windows Kimlik Bilgisi Yöneticisi, `Freehand/<NAME>` | MCP yükleyicisinin kaydettiği gizli bilgiler. `config.json` yalnızca `${secret:NAME}` tutar |
| gh'nin kendi deposu | GitHub belirteci. Freehand DG gerektiğinde `gh auth token` ile okur |
| `%APPDATA%\Freehand (Unofficial Windows)\state.json` | Masaüstü tercihleri: pencere konumu, kısayollar, `minimizeToTray` |

### Bilinen sınırlar

- Modelin kabuğu Git Bash'tir; yollar `/c/...` gibi görünür.
- Kalıcı MCP sunucuları her çağrıda yeniden başlar.
- Windows'taki ACP, istemcisine engelleyici yazmalarla yazar; okumayı durduran istemci onu duraklatabilir; Linux ve macOS'ta bunu algılar ve durur.
- Pano görüntülerini destekleyen terminallerde Ctrl+V, metin yapıştırılmıyorsa görüntü ekleyebilir. Gerçek renkli terminaller destekledikleri renkleri kullanır.
- MCP yükleyicisi sunucunun kodunu çalıştırır; yalnızca güvendiğiniz sunucuları ekleyin. Yalnızca stdio paketleri ve uzak sunucular desteklenir, depodan tahmin edilen komutun düzenlenmesi gerekebilir.
- winget yüklemeleri Windows izni isteyebilir ve Freehand DG yeni yüklenen aracı görmek için yeniden başlatma gerektirebilir.
- Sürümünüzün imzalama durumu için GitHub sürüm notlarına bakın.
- Yerel kurtarma mesaj kutuları çevrilir ancak soldan sağa yerleştirilir (güncellemelerin kendi penceresi vardır). Tarihler İngilizce biçimde yazılır ve model yazdığı dilde yanıt verir.

---


**Dağıtım güveni:** Yükleyicinin imzalama durumu için GitHub sürüm notlarını denetleyin; imzalı olduğunu varsaymayın. SHA-256 ve SHA-512 kontrolleri bağımsız yayımlayıcı kimliğini değil, güvenilir sürüm meta verilerine göre bütünlüğü doğrular. Windows kimlik bilgileri Kimlik Bilgisi Yöneticisi'ni kullanır; düz metin depolama yalnızca açık testler içindir. Kimlik bilgisi taşıyan uzak MCP bağlantıları yerel loopback dışında HTTPS gerektirir.

## 3. Önerilen iş akışları

### 3.1 GitHub deposunda çalışma

1. Bir kez oturum açın: Ayarlar → **GitHub** → **GitHub ile oturum aç**. Gösterilen kodu girin ve **Git kimlik bilgilerini yapılandır** seçin.
2. Depoyu terminalde klonlayın, örneğin `git clone https://github.com/<owner>/<repo>`.
3. Uygulamada **Dosya → Klasör aç…** (`Ctrl+O`) seçip klonu seçin. Güven sorusunu yanıtlayın.
4. Bu projede **Yeni konuşma** başlatıp görevi açıklayın. Sonuca **Değişiklikler** bölümünde bakın.
5. Commit ve push için çalışma alanı genel bakışındaki **Git işlemleri…** menüsünü veya `gh` ile pull request açmak için **Commit, push ve PR** kullanın.

```mermaid
flowchart LR
    A["Ayarlar → GitHub:<br/>oturum aç, Git kimlik bilgilerini yapılandır"] --> B["git clone"]
    B --> C["Dosya → Klasör aç…"]
    C --> D["Yeni konuşma:<br/>görevi açıkla"]
    D --> E["Değişiklikleri incele"]
    E --> F["Git işlemleri…:<br/>Commit, push ve PR"]
```

### 3.2 Kayıt defterinden MCP sunucusu ekleme

1. Ayarlar → **MCP sunucuları** açın ve **Kayıt defterinden / depodan ekle** bölümüne gidin.
2. Ad yazın veya GitHub depo URL'si yapıştırın; ardından **Ara** ve sonuç **Seç** öğelerini kullanın.
3. **Şununla çalıştır** altında nasıl çalıştırılacağını seçin ve listelenen ayarları doldurun.
4. **İncele ve ekle…** seçin. Tam komutu ve kaynağı denetleyin, sonra **Ekle ve test et**.
5. Yeni konuşmada modelden sunucuyu kullanmasını isteyin. Sunucunun araçlarını kendisi listeler.

### 3.3 Beceri yükleme ve kullanma

1. Ayarlar → **Beceriler** → **Yükle…** açın.
2. **Bir .zip seçin…** seçip becerinin `.zip` dosyasını seçin veya GitHub URL'si yapıştırıp **Oku** seçin.
3. Önizlemede istediğiniz becerileri işaretleyip **Yükle** seçin. `.zip` ile **İçe aktar…** kullandıysanız aynı önizleme açılır.
4. Konuşmada modelden beceriyi kullanmasını istemek için `/android-kotlin` yazın. Veya sadece Android görevini açıklayın; model eşleştiğinde beceriyi okur.
5. Daha sonra kaldırmak için becerinin yanındaki **Kaldır…** kullanın. Onayladıktan sonra tüm klasör silinir.

```mermaid
flowchart TD
    A["Ayarlar → Beceriler"] --> B{"Kaynak"}
    B -- "zip" --> C["Yükle… → Bir .zip seçin…"]
    B -- "GitHub URL’si" --> D["Yükle… → URL yapıştır → Oku"]
    C --> E["Önizleme: becerileri işaretle"]
    D --> E
    E --> F["Yükle"]
    F --> G["Konuşma: /android-kotlin<br/>veya görevi açıkla"]
```

### 3.4 İnceleme ve düzeltme döngüsü

Freehand DG komut çalıştırmadan önce sormaz. Farkı inceleyerek ve turları geri alarak kontrolü sizde tutarsınız.

1. Örneğin "Ayrıştırıcı için testler ekle" gibi bir değişiklik isteyin.
2. Tur bitince nelerin değiştiğini görmek için **Değişiklikler** (başlıktaki etiket) açın.
3. Dosyada **Yorum / geri bildirim** seçip neyin farklı olması gerektiğini açıklayın. Taslağınıza gider. Daha fazla yorum ekleyip gönderin.
4. Tur yanlış gittiyse **Bunları geri al** veya **Bu dosyayı geri döndür…** kullanın.
5. Fark doğru görünene kadar tekrarlayın, sonra commit edin.

### 3.5 Güncel kalın

1. Bir şey yapmayın: uygulama başlangıçtan 15 saniye sonra ve açıkken her saat sessizce denetler ve yeni sürümü arka planda indirir (iki anahtar Ayarlar → **Genel** → **Güncellemeler** bölümündedir). Şimdi aramak için **Yardım → Güncellemeleri denetle…** kullanın.
2. İndirme hazır olduğunda kenar çubuğu alt bilgisinin üzerinde **Güncelleme hazır** bildirimi görünür. **Güncellemek için yeniden başlat** seçin veya çalışmanızı bitirdikten sonra Freehand DG'den çıkın: arka plan hizmeti güvenle durabiliyorsa güncelleme yüklenir. Önce taslakları ve çalışmanızı kaydedin. Otomatik indirmeler kapalıysa bildirim **Güncelleme mevcut** der ve **İndir** sunar.
3. Güncelleme sonrasında **Yenilikler** bir kez açılır; her sürümü listeler ve en yenisini seçer. **Yardım → Yenilikler** üzerinden tekrar açın.
4. **Yardım → Freehand DG hakkında** bölümünden sürümü denetleyin.

---

## 4. Sorun giderme

| Sorun | Ne denenmeli? |
|---|---|
| SmartScreen yükleyici hakkında uyarıyor | Sürümün imzalama durumunu ve SHA-256 özetini denetleyin. Eşleşmezse veya kuruluşunuz yükleyiciyi engelliyorsa durun. |
| "Git for Windows' bash.exe was not installed" | Git for Windows yükleyin veya `FREEHAND_BASH` değerini `bash.exe` dosyasının tam yoluna ayarlayın |
| winget ile yüklenen yeni araç bulunamıyor | Yeni PATH değerini alması için Freehand DG'yi yeniden başlatın |
| MCP sunucusu eklendi ancak yanıt vermedi | İnceleme adımında ayarlarını ve Node.js, uv veya Docker'ın yüklü olduğunu denetleyin. Ayarlar → **MCP sunucuları** altında kaldırıp tekrar ekleyin |
| GitHub MCP sunucusu açılmıyor | Önce Ayarlar → **GitHub** altında oturum açın. Başka sunucunun adı `github` ise kaldırın |
| Freehand DG istemediğiniz hâlde ekranı kaplayarak veya tam ekran açılıyor | Ayarlar → **Genel** → **Başlangıç** altında kapatın. `F11` tam ekrandan çıkar; ekran kaplamayı bitirmek pencereyi önceki boyutuna getirir |
| Yenilikler penceresi tekrar açılıyor veya onu geri istiyorsunuz | Güncellemeden sonra bir kez veya kapatmadan önce **Sonraki açılışta tekrar göster** işaretlediyseniz tekrar açılır. **Yardım → Yenilikler** aracılığıyla istediğiniz zaman açın |
| Pencereyi kapattığınızda kayboldu | Bildirim alanındadır (varsayılan açık). Simgeye tıklayın veya Ayarlar → **Genel** → **Kapatırken bildirim alanına küçült** seçeneğini kapatın |
| Model istemediğiniz dosyaları değiştirdi | **Bunları geri al**, **Bu dosyayı geri döndür…** kullanın veya mesajlarınızdan birinin öncesine geri sarın |

---

*ADADP AI tarafından geliştirilen topluluk Windows sürümü. Microsoft ile bağlantılı değildir.*
