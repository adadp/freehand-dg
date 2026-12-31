# Değişiklik günlüğü

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Gayriresmî Windows derlemesindeki değişiklikler. Upstream değişiklikleri [FreeHand değişiklik günlüğünde](https://github.com/microsoft/FreeHand/blob/main/CHANGELOG.md) yer alır. Sürümler `<upstream>-win.<n>` biçimindedir (README'ye bakın).

## [0.2.2-win.4] - 2027-01-01

- Arapça ve Hintçe eklendi; masaüstü arayüzü, kılavuzlar, sürüm geçmişi, erişilebilirlik ve karşılama görselleri artık 20 dili destekliyor.
- Delivery Guard deneme ekranı belirgin örnek kartları, daha iyi boşluklar, klavye odağı ve temaya uyumlu stille yeniden tasarlandı. Modal pencere açıkken kullanılamayan yerel komutlar devre dışı bırakılıyor ve kapandığında geri yükleniyor.
- Hakkında penceresi Freehand DG'yi ADADP AI LTD tarafından sürdürülen bağımsız bir Windows sürümü olarak tanımlıyor; Microsoft'a atıf ve bağlı olmama açıklaması korunuyor.

## [0.2.2-win.3] - 2026-12-31

- Daha açık Delivery Guard makbuzları sonucu, yerel kararın tam kaynağını ve güncel onay uygunluğunu birbirinden ayırır. Teknik ayrıntılar korunur; pasif durum okumaları konuşmayı doldurmadan denetlenmeye devam eder.
- Hatalardan sonra tam seçili incelemeyi ve form girdilerini korur. Kanıt odağa dönüldüğünde ve değişiklik algılandığında yenilenir, son kontrol zamanı gösterilir ve güncellik bilinmiyorsa onay devre dışı bırakılır. Mevcut incelemeye bağlı ret ve geri yükleme korumaları değişmez.
- Git ve Kanıt tek bir görünür yan panel alanını paylaşır. Değişikliklerimi incele, açık diff incelemesinin mevcut yolunu açar. Engellemeyen Commit tavsiyesi kayıtlı olguları ve doğrulanmamış kapsamı bildirir; onay sırasında yeni tarama yapmaz, her değişiklik parçasının kapsandığını kanıtlamaz veya teslimat politikasını uygulamaz.
- Model çağrısı, proje değişikliği veya kayıtlı karar olmadan değişen kod ve test beklentileri için isteğe bağlı, açıkça etiketlenmiş rehberli simülasyonlar ekler. On sekiz dil, dört tema ve mevcut yerel kanıt komutları desteklenmeye devam eder.
- Geri Al ve dosyaları geri yükleyen Geri Sar işlemi, önceden kaydedilmiş bir silme geri alınmalı ancak yerine gelen dosya mevcut anlık görüntü kurallarıyla hariç tutulmuşsa artık işlemin tamamını reddeder. Yerine gelen dosya, diğer dosyalar, konuşma ve kontrol noktası geçmişi korunur; engeli başka bir yere taşımak geri yüklemeye olanak tanır.

## [0.2.2-win.2] - 2026-12-31

- İncelemeye bağlı onay artık süreyle sınırlı ilk çalışma alanı kaydını bekler ve eksiksiz, tutarlı başlangıç, bitiş ve mühürleme gözlemleri gerektirir. Model girdisi, gözlemlenen çalışma alanı ve mühürlenen kapsam ayrı kalır; eksik veya değişmiş kanıt onayın reddine yol açar.
- Yerel kararlar tam mührü, incelemeyi, kanıt parmak izini, UTC zamanını, yerel işlemin kaynağını ve tavsiye niteliğindeki kayıtları birbirine bağlar. Operatör kimliği bağımsız olarak doğrulanmaz. Bir bulgunun kabul bildirimi ne çözüm ne onaydır.
- Açıkça seçilen, temiz ve commit edilmiş bir Git aralığı için isteğe bağlı yerel CheckWash 0.13.2 ve görevden bağımsız OffScript adaptörü/içe aktarma özelliği ekler. Sonuçlar yerel ve tavsiye niteliğinde kalır; eksik kontroller onayı engeller ve sessizlik hedefin incelendiğini kanıtlamaz.
- Windows güncelleyicisi sürüm notlarını gerçek hedef sürümle ilişkilendirir, ilgili dildeki tüm içeriği ve ortak ayrıntıları çalıştırılamayan okunabilir metin olarak gösterir, yüklü ve indirilen sürümleri açıkça ayırır. Mevcut imzalama, Geri Al ve birlikte çalışma korumaları sürer.

## [0.2.2-win.1] - 2026-12-30

- Microsoft FreeHand 0.2.2 Önizleme temel alınarak güncellendi. Kayıtlı araç sonuçlarını, geliştirilmiş bağlantı ve oturum açma işlemlerini, terminal iyileştirmelerini ve upstream güvenlik düzeltmelerini içerir. Bağımsız DG profili, kimliği ve isteğe bağlı Delivery Guard davranışı korunur.
- Geleneksel Çince, Endonezce, Türkçe, Ukraynaca ve Vietnamca eklendi. Arayüz, yerel Windows denetimleri, kılavuzlar, sürüm geçmişi, erişilebilirlik ve el yazısı hoş geldiniz görselleri, İbranice ve Felemenkçe de korunarak on sekiz dili destekler.
- Anlık görüntüler yaygın kısmi indirmeleri ve 10 MiB üzerindeki tekil dosyaları atlar. 100 MiB değişen içerik bütçesi bir turun tamamına uygulanır ve düşük disk alanı kontrol noktası kabulünü engelleyebilir. Geçmiş oturum başına 100 kontrol noktasıyla sınırlıdır; yeni kayıtlı sınır olmadan 30 gün sonra sona erer.
- DG doğrulanmış tanıtıcı kabulünü, yok sayılan yol korumasını ve ifşa önlemeyi, geçmiş geri yükleme kontrollerini ve hazırlanmış içerikten geri yüklemeyi korur. Atılan veya süresi dolan kontrol noktası başarıyla tüketilmiş bir kontrol noktası değildir; kapsama yetersizse dosya geri yükleyen geri sarma, dosyaları veya konuşma geçmişini değiştirmeden önce reddedilmelidir.
- Yalnızca konuşmayı geri sarma dosya taramasını beklemez. Açıkça tam çıkış, taslakları korur ve boşta olan hizmeti durdurur; süren çalışmalar veya terminaller bunu engeller. Mevcut DG yerel bildirim alanı, güncelleyicisi ve ayrı kurulum kimliği korunur.
- Delivery Guard onay bütünlüğü, inceleme bağlantısı, ilk denemede güvenilirlik, tavsiye niteliğindeki bulguların kabulü ve deneysel entegrasyonlar ayrı çalışma alanları olarak kalır; bu sürüm bunların düzeltildiğini iddia etmez.

## [0.2.1-win.1] - 2026-12-30

- Microsoft FreeHand 0.2.1 Önizleme temel alınarak güncellendi. Freehand DG ayrı Windows veri dizinini, yerel menüleri, güncelleme akışını, dokuz dili ve mevcut Delivery Guard sınırlarını korur.
- Mevcut dokuz dile Korece, Brezilya Portekizcesi, Lehçe ve Felemenkçe eklendi. Arayüz, yerel Windows menüleri ve iletişim kutuları, erişilebilirlik etiketleri, kılavuzlar, sürüm geçmişi ve el yazısı hoş geldiniz sloganları artık on üç dili destekler. Dil seçici her zaman önce dilin kendi adını, ardından İngilizce adını gösterir.
- Geri Al ve dosya geri yükleyen geri sarma, Git yok sayma kuralları veya dallar değiştiğinde önceden var olan yok sayılan dosyaları korur. Varsayılan Değişiklikler çıktısı içeriklerini ifşa etmez. Yeterli kanıt içermeyen geçmiş kontrol noktaları belirsiz dosyaları korur veya geri yüklemeyi reddeder; tur sonu yoksa geri yükleme reddedilir. Dosyalarınızı yedekleyin ve geri yüklemeden önce önerilen değişiklikleri inceleyin.
- Gerekli kontrol noktaları veya kayıtlı içerik kullanılamıyorsa, dosya veya konuşma geçmişi değiştirilmeden önce geri yükleme reddedilir. Kontrol noktaları, depo temizliği sırasında kaybolabilen proje Git nesnelerine bağlı olabilir; yedek değildir.
- Tutarsız Git durumu veya dosya envanteri algılayan çalışma alanı kaydı doğrulanmamış kalır. Eksik, güncel olmayan veya ayrışmış inceleme kanıtı hâlâ onaylanamaz. Bu güvenlik sürümü ilk denemede onay oranı iyileşmesi veya bağımsız olarak doğrulanmış operatör kimliği vadetmez.
- Windows kontrol noktası bekleme süresi on saniyeyle sınırlıdır. Başarılı bir geri yüklemede meşru biçimde tüketilen tamamlanmış kontrol noktaları sonraki sağlıklı Geri Al işlemini artık engellemez. Geri yükleme geçmişi tamamlanamıyorsa, sonraki dosya geri yükleme reddedilir; dosyalar veya konuşma geçmişi zaten değişmiş olabilir. Yeniden Geri Al işleminden önce çalışma alanını ve geçmişi inceleyin; geri yüklemeyi tekrarlamayın.
- Push normalde dal farklı adlı bir dalı izlese bile seçilen uzak depodaki geçerli dal adını hedefler. Açık upstream veya izleme ayarlarına uyulur. Push ve pull request onayları tam push hedefini, Pull ise izlenen dalı gösterir.

## [0.2.0-win.2] - 2026-12-28

- İngilizce, İbranice ve Basitleştirilmiş Çinceye Fransızca, Almanca, İtalyanca, Japonca, Rusça ve İspanyolca eklendi. Ayarlar → Görünüm bölümünde dilinizi seçin. İbranice sağdan sola düzenini korur; diğer diller soldan sağa düzen kullanır. Dil seçici etkin dilden bağımsız olarak her dilin kendi adını ve ardından İngilizce adını gösterir.
- Uygulama arayüzünü, Windows menülerini, bildirim alanını, iletişim kutularını, güncelleyiciyi ve Delivery Guard mesajlarını; sayılar ve dosya adları içeren dinamik mesajlar da dahil olmak üzere dokuz dilde yerelleştirir. Tam komutlar, proje verileri, tanımlayıcılar ve kanıt parmak izleri değişmez; dil seçimi modeli değiştirmez veya hiçbir çalışmayı yetkilendirmez.
- Hoş geldiniz sloganı, dokuz dil ve dört temada web sitesi metniyle eşleşen yazı sistemine uygun el yazısı veya kaligrafik SVG görselleri kullanır. Görseller yerel olarak paketlenir; yazı tipi yüklemesi veya uzak yazı tipi isteği gerekmez.
- Dokuz dilin tümünde eksiksiz yerelleştirilmiş kılavuzlar ve Yenilikler sürüm geçmişini içerir. Yardım → Freehand DG Kılavuzu (F1) seçilen dildeki kılavuzu açar; kılavuz yoksa uygulama çevrilmiş gibi davranmak yerine İngilizceye döndüğünü belirtir. Yerelleştirilmiş Markdown değişiklik günlükleri esas İngilizce değişiklik günlüğünü tamamlar.
- Microsoft FreeHand v0.2.0 Önizleme tabanlı kalır. Git for Windows gereklidir; bağımsız Freehand DG veri dizini (%USERPROFILE%\.freehand-dg), uygulama kimliği, üretim güncelleyicisi ve Delivery Guard 0.3.0 politikaları değişmez. Delivery Guard isteğe bağlıdır ve varsayılan olarak kapalıdır. Azure Artifact Signing doğrulanıp çalışır hâle gelene kadar yükleyici imzasız kalır.
- Yeni kullanıcı başına kurulumlar Microsoft FreeHand'den ayrı olarak %LOCALAPPDATA%\Programs\freehand-dg kullanır. Kurulum geçerli özel yükseltme yollarını korur, dolu veya karma hedefleri ve etkin DG süreçlerini reddeder ve iki veri profilinden birini kaldırmadan doğrulanmış eksik win.1 kaydını değiştirebilir.
- Kalkanlı şerit F, kenar çubuğunda, hoş geldiniz ekranında ve başlangıç animasyonunda özgün FreeHand F yüksekliğiyle eşleşecek şekilde büyütülür ve akıcı geçiş korunur.
- ADADP AI LTD'nin özgün Delivery Guard, Windows geliştirmeleri, yerelleştirme ve dokümantasyon katkılarının atfı güçlendirilir. Kaynak ve yüklü dağıtımlar hem Microsoft hem ADADP MIT bildirimlerini korur; önerilen görünür atıf gönüllüdür. MIT lisans koşulları ve üçüncü taraf hakları değişmez.

## [0.2.0-win.1] - 2026-12-27

[Microsoft FreeHand v0.2.0 Önizleme](https://github.com/microsoft/FreeHand/blob/v0.2.0/CHANGELOG.md) tabanlı.

- Yükseltmeler için önemli: Freehand DG 0.2.0-win.1, Microsoft FreeHand'in `%USERPROFILE%\.freehand` dizininden ayrı olarak `%USERPROFILE%\.freehand-dg` kullanır. Eski DG sürümlerinden yükseltme, yeni ana dizin zaten yoksa yeni veri profili başlatır. Eski konuşmalar, taslaklar, beceriler, ayarlar ve oturum verileri taşınmaz veya silinmez. Yalnızca kayıtlı masaüstü dili ve teması mevcut olmayan varsayılan DG ana dizinine aktarılır; var olan yeni ana dizin ayarları ve açık geçersiz kılma profillerinin üzerine yazılmaz. Boş konuşma listesi veri kaybı anlamına gelmez. Eski klasörü ve yedeğinizi saklayın. Açık `FREEHAND_HOME` varsayılanın yerine geçer; iki sürümü aynı veri klasörüne yönlendirmeyin. Yükseltmeden önce başvuru için HTML konuşmaları ve mühürlü kanıt raporlarını ayrı ayrı dışa aktarın ve eski profili yedekleyin. Otomatik içe aktarma yoktur. Güvenli geri dönüş için kılavuza bakın.
- Microsoft FreeHand v0.2.0 Önizleme temel alınarak güncellendi. Bağımsız DG masaüstü kimliğini, güncelleyiciyi, İngilizce/İbranice arayüzü ve dört temayı korur. Git for Windows gerekli kalır; terminal pywinpty yerine upstream yerel ConPTY kullanır.
- Delivery Guard 0.3.0 isteğe bağlı ve varsayılan olarak kapalı kalır; sınırlandırılmış Review, deterministik satır içi Work/Verify ve yerel kanıt içerir. Sınırlandırılmış Review için Persistent akıl yürütme desteklenmez. Ücretli Anthropic önbellek yenilemesi varsayılan olarak kapalı kalır ve Delivery Guard dışında tutulur.
- Windows konuşma keşfini, çalışma alanı Değişiklikler ve Geri Al özelliklerini, Git'i, ekleri, hoş geldiniz hazırlığını, yerelleştirmeyi, masaüstü yardımcılarını ve upstream güvenlik değişikliklerini uzlaştırır. Her zaman doğru olan iki kanıt testi doğrulamasını düzeltir. İbranice hoş geldiniz görseli, AI soldan sağa sıralanmış olarak Gveret Levin kullanır.
- Azure Artifact Signing doğrulanıp çalışır hâle gelene dek imzasızdır. OffScript ayrı bir pilot, daha geniş yerelleştirme ayrı bir çalışma alanıdır.

## [0.1.6-win.4] - 2026-12-24

Microsoft FreeHand v0.1.6 tabanlı.

- Yeni konuşmanın hoş geldiniz sayfası mevcut gradyan yazısıyla iki satırlı sloganı gösterir: "Yapay zekâ ajanlarınıza özgürlük tanıyın." / "Son söz sizin olsun." İbranice'de "תנו לסוכני ה־AI שלכם יד חופשית." / "המילה האחרונה היא שלכם." gösterilir; dili değiştirmek yazıyı da değiştirir.
- Windows kurulum dosyası artık `Freehand-DG-Windows-<version>-x64-Setup.exe`, yanında eşleşen `.blockmap` bulunur. 0.1.6-win.3 güncelleyicisi hem bu adı hem de önceki `Freehand-Unofficial-Windows-<version>-x64-Setup.exe` adını kabul eder. 0.1.6-win.4'e yükseltme: 0.1.6-win.3 otomatik olarak 0.1.6-win.4'e güncellenir. 0.1.6-win.2 ve öncesi kurulum dosyası yeniden adlandırıldığında otomatik güncellenemez: `Freehand-DG-Windows-0.1.6-win.4-x64-Setup.exe` dosyasını elle çalıştırın (yerinde yükseltme mevcut kurulum klasörünü ve ayarları korur) veya önce 0.1.6-win.3'e güncelleyin ve sonra otomatik olarak güncellensin. Windows derlemesi, 0.1.6-win.3'ten 0.1.6-win.4'e ve 0.1.6-win.2'den 0.1.6-win.4'e iki manuel yerinde yükseltmeyi test eder; kurulum öncesi oluşturulan bir taslak ve masaüstü tercihleri sonrasında denetlenir. Uygulama tanımlayıcısı, profil klasörleri, yürütülebilir dosya ve kaldırıcı adları, kurulum klasörü ve Publisher değişmez.
- Delivery Guard isteğe bağlı, açıkça çağrılan kanıt komutları ekler (`/adadp-delivery-guard DG/1 evidence=...`). Yerel ve deterministiktirler, model çağırmazlar ve kabulü HOLD durumunda bırakırlar.
- `evidence=seal`, gereksinimin, incelenen revizyonun (Git commit'i, çalışma ağacı değişiklikleri ve listelenen dosyalar), kapsamın ve hariç tutulanların SHA-256 parmak izlerini kaydeder. `"review": "<run>"` ile Delivery Guard inceleme makbuzuna bağlanır ve makbuz kimliğini, tam inceleme girdisini ve ana bilgisayar inceleme sonucunu (bağlı inceleme kanıtı) kaydeder. İnceleme makbuzu olmadığında bağımsız durum kaydıdır ve ana bilgisayar sonucu `CAPTURED` olur, asla `FINISHED` olmaz. Ana bilgisayar sonucu ve insan kararı ayrı kaydedilir; `evidence=approve` kararınızı kaydeder ve güncel olmayan kanıtı onaylamayı reddeder.
- Commit, çalışma ağacı değişiklikleri, incelenen dosya veya gereksinim mühürlenenden farklıysa `evidence=status` ve sonraki kanıt makbuzları kanıtı güncel değil olarak işaretler.
- `evidence=export`, mühürlenmiş commit'e bağlı **PR'ye hazır yerel rapor** (Markdown) yazar; numarasını verirseniz pull request etiketi eklenir. GitHub PR Artifacts entegrasyonu değildir: GitHub'a hiçbir şey yüklenmez veya yazılmaz. Gizli bilgilerin ve yerel yolların gizlenmesi mümkün olduğu ölçüde yapılır; dolayısıyla paylaşmadan önce raporu önizleyin (`{"preview": true}` veya çekmecede **Dışa aktar...**) ve denetleyin.
- `evidence=checkwash` isteğe bağlı **yerel test bütünlüğü kontrollerini (deneysel)** çalıştırır: atlanan testler, totolojik veya her zaman doğru doğrulamalar, kaldırılmış veya zayıflatılmış doğrulamalar, doğrulamalardaki değişmiş beklentiler (örneğin `0042` yerine `42`) ve doğrulamasız testler. Sonuçlar `NO_FINDINGS`, `FINDINGS`, `NOT_RUN` veya `INCOMPLETE` olur; sıfır bulgu testlerin doğru olduğunu kanıtlamaz ve gerçek CheckWash entegrasyonu henüz değerlendirilmemiştir.
- `evidence=offscript` operatörün sağladığı isteğe bağlı OffScript kaydını SHA-256 özeti, commit bağlantısı ve başarılı/başarısız sonucuyla ekler; başka bir commit'e aitse güncel değil olarak işaretler. Operatörün isteğe bağlı sağladığı kayıttır; kaynağı bağımsız olarak doğrulanmaz. OffScript çalıştırılmaz; adaptör win.5'e ertelendi. Harici derlem yoktur.
- Ana bilgisayar Delivery Guard incelemesinin başlangıcı civarında ve sonunda çalışma alanı durumunu (Git `HEAD`, çalışma ağacı değişikliklerinin özeti ve proje dosyalarının özeti) gözlemler. Bu kayıtlar Delivery Guard süresi dışında arka planda çalışır: sayacı kurmayı, incelemeyi iptal etmeyi veya zaman aşımı makbuzunu göstermeyi asla geciktirmez. Ana bilgisayarın gözlemlediği çalışma alanı durumu, gerçekte incelenen metinden (modele gönderilen, inceleme makbuzunda kayıtlı tam girdi) ayrı tutulur. `evidence=seal` bu makbuza bağlandığında mühürleme anındaki proje durumunu inceleme anı görüntüsüyle karşılaştırır. Proje inceleme ile mühürleme arasında değiştiyse (örneğin A revizyonu incelendi ve mühürlemeden önce dosya B olarak değiştirildi) mühür **incelemeden ayrışmış** olarak işaretlenir: güncel değildir, bu inceleme için güncel gösterilmez ve bunun tamamlanmış incelemesi olarak onaylanamaz. İncelemenin başlangıç veya bitişinde ana bilgisayarın gözlemlediği çalışma alanı durumu eksikse, kullanılamıyorsa veya kanıt mühürlendiğinde tamamlanmamışsa, bağlantı doğrulanmaz ve kanıt eksik olur. İnceleme başlangıcındaki kayıt ancak inceleme modele gönderilmeden önce tamamlanmışsa inceleme anı durumu sayılır: ana bilgisayar, kaydın gönderime ve tamamlanmaya göre zamanlamasını kaydeder; daha sonra (örneğin inceleme tamamlandıktan sonra) biten kayıt gecikmiş bir gözlemdir, doğrulanmış inceleme anı durumu değildir; bu nedenle bağlantı doğrulanmaz ve o revizyonun tamamlanmış incelemesi olarak onay reddedilir. Gönderilen tam metin bağımsız olarak bağlı kalır. Çekmece ve rapor **gerçekte incelenen metni** (modele gönderilen), inceleme civarında **ana bilgisayarın gözlemlediği çalışma alanı durumunu** ve **mühürleme anındaki proje durumunu** (daha sonra, kanıt mühürlendiğinde yakalanan) ayrı tutar.
- Onay politikası (varsayılan ret): mühür güncel değilse, incelemeden ayrıştıysa veya eksikse ve son kayıtlı tavsiye niteliğindeki kontrol (yerel test bütünlüğü kontrolleri) eksikse, bu kontrol eksiksiz biçimde yeniden çalıştırılana kadar onay reddedilir. Hiç çalıştırılmamış bir kontrol onayı engellemez. Eksik kontrol, durum yenilemeleri boyunca eksik işaretli kalır. Onay her zaman bir insan kararıdır.
- Raporu kaydetmek için önizlenen raporun SHA-256 özeti olan `expected_digest` gerekir. Önizlemeden sonra kanıt değişmişse kaydetme reddedilir, hiçbir şey yazılmaz ve rapor yeniden önizlenmelidir; kayıtlı dosya önizlenen baytların aynısıdır.
- Makbuzdaki **Kanıtı görüntüle**, makbuzun kendi mührünü açar; inceleme makbuzunda o incelemeye bağlı son mührü açar. Her çekmece isteği ve onayı konuşmasına, seçilen mühür veya incelemeye bağlıdır; böylece gecikmiş yanıt veya konuşma, mühür ya da inceleme değiştirildikten sonraki onay başka konuşmanın veya seçimin kanıtını asla göstermez veya değiştirmez. Henüz mührü olmayan inceleme makbuzunda **Kanıtı görüntüle**, sonraki ilgisiz mührü göstermek yerine **Bu inceleme için mühür yok** gösterir ve mühür formunda o incelemeyi önceden seçer. İlk mühür öncesinde çekmece ilk mührün bağlanabileceği inceleme makbuzlarını listeler.
- Kanıtta varsayılan ret geçerlidir: başarısız Git okuması veya eksik, okunamayan ya da UTF-8 olmayan test dosyası boş fark veya atlanan dosya yerine **eksik** kaydedilir; eksik kanıt onaylanamaz. Test bütünlüğü sonucunun güncelliği hem kayıtlı çalışma ağacı özetini hem commit'i karşılaştırır.
- Daraltılabilir **Teslimat kanıtı** çekmecesi, konuşma başlığındaki **Kanıt** düğmesinden veya Delivery Guard makbuzundaki **Kanıtı görüntüle** seçeneğinden açılır. İngilizce ve İbranice'de ve dört temada da konuşmayı yanında görünür tutar. Kanıtın güncel, güncel olmayan veya eksik olduğunu gösterir, ana bilgisayar sonucunu kararınızdan (bekliyor, onaylandı veya reddedildi) ayrı gösterir, parmak izlerini ve kapsamı **Parmak izleri ve kapsam ayrıntıları** altında tutar ve tavsiye niteliğindeki kontrolleri, **Güncel durumu denetle**, **Yeni mühür...**, **Onayı kaydet...**, **Reddet...** ve **Dışa aktar...** seçeneklerini sunar. Normal sohbet ve yazılı kanıt komutları önceki gibi çalışır; onay her zaman insan kararıdır.

## [0.1.6-win.3] - 2026-12-24

Microsoft FreeHand v0.1.6 tabanlı.

- Kurulum artık Freehand DG Şerit görselini gösterir: hoş geldiniz ve bitiş sayfaları Freehand DG kenar çubuğunu, diğer sihirbaz sayfaları Freehand DG başlığını kullanır; kurulum ve kaldırıcı Şerit simgesini taşır. Sihirbaz başlıkları, sayfalar ve yüklü görüntüleme adı Freehand DG der.
- Yeni kullanıcı başına kurulumun varsayılanı artık `%LOCALAPPDATA%\Programs\Adadp\Freehand-DG`. Mevcut kurulum kayıtlı klasörünü (örneğin 0.1.6-win.2'deki `%LOCALAPPDATA%\Programs\Freehand (Unofficial Windows)`) korur ve yerinde yükseltilir.
- Uygulama tanımlayıcısı, profil klasörleri, yürütülebilir dosya adı, kaldırıcı dosya adı, kurulum dosyası adı ve güncelleme akışı değişmez; mevcut kurulum verilerini ve kısayollarını korur.
- Güncelleyici yükleyiciyi hem yayımlanan `Freehand-Unofficial-Windows-<version>-x64-Setup.exe` hem de `Freehand-DG-Windows-<version>-x64-Setup.exe` adıyla kabul eder; diğer dosya adlarını reddeder. Bu sürüm hâlâ mevcut adı yayımlar.
- Delivery Guard Review çevrimdışı önizlemesinde, Ayarlar ile uyumlu olarak kayıtlı ve yenilenebilir ChatGPT oturumunu kabul eder. Açık Gönder işlemi süresi dolmuş veya eksik erişim belirtecini yeniler; yenileme başarısızsa inceleme HOLD ile durur, yeniden denemenizi veya oturum açmanızı ister.
- İnceleme, önizlemesinde gösterilen bağlantıyı ve hesabı korur. Önizleme ile Gönder arasında oturumu kapatma, hesap değiştirme veya bağlantı ayarlarını değiştirme, başka kimlik bilgisine dönmek yerine HOLD ile durur.
- Normal sohbetten ve Delivery Guard'dan gelen ChatGPT oturum değişiklikleri ve belirteç yenilemeleri serileştirilir; böylece yenileme kapatılmış bir oturumu geri yüklemez veya aynı yenileme belirtecini iki kez harcamaz.
- Windows yükleyicisi Microsoft Azure Artifact Signing doğrulanıp teyit edilene kadar imzasız kalır.

## [0.1.6-win.2] - 2026-12-22

Microsoft FreeHand v0.1.6 tabanlı. Freehand DG bağımsız olarak sürdürülen Windows sürümüdür.

- Depo ve üretim güncelleyicisi `adadp/freehand-dg` konumuna taşınır. Kurulum kimliği, profil yolları ve kurulum varlığı adı yükseltmeler için değişmez.
- Yeni kurulumlar varsayılan olarak işaretli olmayan, isteğe bağlı Git for Windows kurulum işlemi sunar. Git ve Git Bash gereklidir; güncellemeler ve sessiz kurulumlar Git indirmesi başlatmaz.
- İngilizce ve İbranice kılavuzlar önerilen Git kurulum seçimlerini açıklar.
- Özgün Microsoft FreeHand yazısını ve kalem darbesi animasyonunu, Şerit görseli ve Freehand DG sözcük markasına geçişle geri getirir.
- Delivery Guard eğik çizgi komutunu yazmak, göndermeden komut yardımını açar; yeni konuşma gönderilmeden önce adlandırılıp kaydedilebilir.
- Delivery Guard kalkanı çıkarım içermeyen Probe üzerinde açılır. Oluşturucu gerçek rotayı ve ne gönderileceğinin açık incelemesini gösterir.
- Yapılandırılmış ana bilgisayar makbuzları ve açık Seçilen farkı incele işlemi, yerel kanıtı model çıktısından ayırır.
- Git yenilemeler boyunca seçilen dosyaları korur; kontrol noktası Değişiklikler özelliği, kullanılamaz ve boş durumlar dahil olmak üzere Git değişikliklerinden ayrılır.
- Aynı proje ve dosya anlamlarıyla daha açık kopyalama ve taşıma etiketleri.
- Freehand DG yeni Şerit simgesi ve görüntüleme kimliği taşır, mevcut kurulum kimliğini korur ve ilgisiz bağlantıların üzerine yazmadan uygun yönetilen kısayolları taşır.

## [0.1.6-win.1] - 2026-12-20

[Microsoft FreeHand v0.1.6](https://github.com/microsoft/FreeHand/releases/tag/v0.1.6) tabanlı. Bu gayriresmî Windows portudur; ayrı v0.1.5-win.9 sürümü yayımlanmadı.

- Windows anlık görüntü yalıtımını korurken upstream v0.1.6 kimlik bilgisi, yönlendirme, Git ve bağımlılık güçlendirmelerini korur.
- Delivery Guard 0.3.0 açık Probe, sınırlandırılmış Review ve deterministik satır içi Work ve Verify ile varsayılan olarak kapalı kalır.
- Ücretli Anthropic önbellek yenilemesi Windows'ta varsayılan olarak kapalıdır. Normal oturumlar yapılandırmayla katılabilir; korumalı turlar bunu hiçbir zaman kullanmaz.
- Değişiklikler, tekil dosya Geri Döndür ve Geri Al işlemleri, etkin konuşmayı korur ve yenileme hatalarını boş listeden ayırır.
- Bağlantı hazırlığı ve arka plan yenilemesi bekleyen proje gezinmesini korur; İngilizce ve İbranice arasında geçiş yapıldığında Görünüm güncellenir.
- Windows bağlam menüleri, tutarlı ince kaydırma çubukları ve güncellenmiş İngilizce ve İbranice kılavuzlar içerir.

### Düzeltildi
- **Yazılım güncellemesi.** Sürüm notları bölmesi, yuvarlatılmış kart kenarından uzakta paylaşılan ince kaydırma çubuğunu kullanır. İndirme ilerlerken kaydırma konumunu korur.
- Ekle'nin yanındaki Delivery Guard kalkanı örnekler, sınırlar ve taslağı koruyan Kopyala veya Ekle işlemleriyle panel açar. Asla mesaj göndermez.
- Geçmiş sayfalarındaki Guard makbuz konumu ve İbranice'de yansıtılan görüntü ve Git denetimleri düzeltildi.
- Çalışma klasörünü aç, geçerli konuşmanın çalışma klasörünü Windows Dosya Gezgini'nde gösterir.
- Adlandırdığınız veya sabitlediğiniz konuşmalar geçmişte tutulur ve mesaj göndermeden bulunabilir. Bu, daha önce kaydedilmiş adlar için de geçerlidir.
- Git Değişiklikleri izlenmeyen metni satır içinde gösterir ve en son dosya ile fark seçimini korur.
- Bir kopyasını kaydet, proje Kopyala ve onaylı Taşı işlemleri, boşluk ve İbranice dahil mutlak Windows sürücü yollarını kabul eder.

## [0.1.5-win.8] - 2026-12-15

Hâlâ FreeHand v0.1.5 tabanlı. Bu sürüm, kaydırma çubuğu biçimini ve yerleşimini düzeltir.

### Düzeltildi
- **Kaydırma çubukları.** Artık yalnızca Ayarlar'da değil, uygulama ve kendi pencerelerinin tamamında ince, oksuz kaydırma çubukları oluşturulur. Windows karşıtlık temaları yerel kaydırma çubuklarını korur.
- **Yenilikler.** Ayrıntılar kaydırma çubuğu pencere kenarındadır; sürüm listesiyle kaydırma çubuğu arasında daha fazla boşluk vardır.

## [0.1.5-win.7] - 2026-12-15

Hâlâ FreeHand v0.1.5 tabanlı. Küçük bir uyum sürümü: depo artık `adadp` kuruluşundadır, güncellemenin açtığı Yenilikler penceresi tam penceredir ve tüm kaydırma çubukları aynı görünür.

### Değiştirildi
- **Yeni konum.** Depo `saharben/freehand-windows` adresinden [`adadp/freehand-windows`](https://github.com/adadp/freehand-windows) adresine taşındı. README, kılavuzlar, Hakkında, kurulum bildirimi ve güncelleme adresi orayı gösterir; GitHub eski adresi yönlendirdiği ve uygulama kimliği (`io.github.saharben.freehand-windows`) özellikle değiştirilmediği için yüklü kopyalar güncellemeleri bulur; Windows güncellemeyi aynı uygulama olarak görür.
- **Güncellemeden sonra Yenilikler.** Artık **Yardım → Yenilikler** ile aynı penceredir: her sürüm solda listelenir, en yenisi seçilir, görünüm aynıdır. Önceden yalnızca eski sürümünüzden sonrakiler gösteriliyordu, liste yoktu.
- **Kaydırma çubukları.** Uygulamadaki ve kendi pencerelerindeki (Yenilikler, kılavuz, Hakkında, güncelleme penceresi) her kaydırma çubuğu artık tüm temalarda Ayarlar gezinmesindeki ince, sade çubuktur; ok düğmeleri yoktur.
- Testler: Hakkında, kılavuz, güncellemeler, dil ve Yenilikler penceresi testleri yeni sahibi ve tek pencereyi izler.

## [0.1.5-win.6] - 2026-12-12

Hâlâ FreeHand v0.1.5 tabanlı. Güvenlik güçlendirme sürümü: Freehand'in güvenilmeyen girdileri işlediği yerleri daha katı hâle getirir ve güvenlik ile güncelleme belgelerini düzeltir. Yeni özellik eklemez.

### Güvenlik
- **MCP sunucuları (uzak).** Uzak MCP sunucusu artık kimlik bilgilerinizi başka bir yere gönderemez. Mesaj adresi ve tüm yönlendirmeler yapılandırdığınız kökende (şema, ana bilgisayar ve port) kalmalıdır; gömülü kullanıcı adı veya parola içeren adresler reddedilir ve kimlik bilgisi taşıyan bağlantı HTTPS kullanmalıdır (düz HTTP yalnızca `localhost` gibi yerel adresler için kabul edilir). Bu hem akışlı HTTP hem eski SSE aktarımları için geçerlidir. Hata mesajları ve kurulum günlüğü artık adresleri, başlıkları veya gizli değerleri tekrarlamaz.
- **MCP sunucusu ekleme bir kez sorar ve buna uyar.** Onayda gösterilen şey tam olarak kurulur: incelemenizden sonra ayrıntılar değişirse kurulum reddedilir ve yeniden incelersiniz. Kullanılan kayıt defteri girdisi gösterilen sürümdür.
- **Beceri arşivleri.** Beceri içe aktarma daha katıdır: Windows'un özel işlem yaptığı adlar (ayrılmış aygıt adları, sondaki noktalar veya boşluklar, alternatif veri akışları, kısa `~1` adları, `.git`), yalnızca büyük/küçük harf veya Unicode biçimi farklı girdiler, dosya ve klasör adı çakışmaları, bağlantılar ve özel girdiler, ayrıca bağlantı veya yeniden ayrıştırma noktası olan yüklü beceri klasörü, bir şey çıkarılmadan önce reddedilir. Önizlemenin süresi dolar ve yüklü beceri değiştirme başarısızsa özgün beceri korunur.
- **Windows gizli bilgileri.** Gizli bilgiler Windows Kimlik Bilgisi Yöneticisi'nde kalır. Windows'taki düz metin dosya deposu artık yalnızca test açıkça istediğinde çalışır (`FREEHAND_SECRET_STORE=file` ile birlikte `FREEHAND_TEST_FILE_SECRETS=1`); aksi takdirde Freehand bunu belirtir ve nasıl değiştirileceğini açıklar, var olan `secrets.json` dosyasını asla değiştirmez veya silmez.
- **Güncellemeler.** Güncelleme meta verileri beklenen ad, geçerli boyut ve SHA-512 ile tam bir yükleyiciyi tanımlamalıdır; başka bir şey sunulmaz. Sonraki kontrol başarısızsa önceden sunulan güncelleme denetlenmemiş verilerden artık indirilemez.

### Değiştirildi
- **Sürüm kontrolleri.** Derleme tam olarak yayımladığımızla eşleşmeyen `latest.yml` veya `SHA256SUMS.txt` dosyasını reddeder ve üretim sürümü yalnızca varsayılan daldan çalışabilir (günlük upstream izleyicisi hâlâ çalışır).
- **Belgeler.** README, Freehand Kılavuzu (İngilizce ve İbranice), SECURITY.md, yükleyicinin gayriresmî derleme bildirimi ve sürüm notları yükleyiciler ile güncellemelerin imzasız olduğunu (sağlama toplamları bütünlüğü kanıtlar, yayımlayanı değil), ajan komutlarının hesabınızın izinleriyle korumalı alan olmadan çalıştığını, otomatik güncellemelerin davranışını ve özel güvenlik açığı bildiriminin açık olduğunu açıkça söyler.
- Testler: yerel sunuculara karşı MCP köken, yönlendirme ve kimlik bilgisi testleri, MCP önizleme bağlantısı ve gizleme, beceri arşivi ve değiştirme testleri, güncelleyici meta veri ve durum testleri, ayrıca `scripts/verify-release.test.js` (artık derlemenin betik testlerinin parçası).

## [0.1.5-win.5] - 2026-12-12

Hâlâ FreeHand v0.1.5 tabanlı. Uygulamada tek küçük değişiklik (güncelleme denetimi artık saatlik), bunun dışında Windows derlemesinin nasıl hazırlandığı, denetlendiği ve yayımlandığına ilişkin arka plan sürümü.

### Değiştirildi
- **Freehand açıkken her saat güncellemeler aranır** (önceden dört saatte bir); yeni sürüm uygulamayı yeniden başlatmadan görünür. İlk sessiz kontrol hâlâ başlangıçtan 15 saniye sonra yapılır; bilgisayar uykudan uyandığında da son kontrol bir saat önceyse denetler. Kontroller **otomatik denetimler** anahtarına uyar, başka kontrol veya indirmeyle örtüşmez, güncelleme indirilip beklerken tamamen durur (**Güncellemek için yeniden başlat** bildirimi bir kez gösterilir), çevrimdışıyken sessiz kalıp sonraki saat dener ve sayaçları uygulamayı çalışır tutmaz. Sunulmuş bir güncelleme (otomatik indirmeler kapalıyken) sonraki denetimlerde ekranda kalır. Aralık, `overlay/desktop/windows/updater.js` dosyasındaki (`EVERY_MS`) testlerin geçersiz kıldığı bir sabittir.
- **Kaynak hazırlığı.** Portun eklediği dosyalar artık `overlay/` içindedir ve tek, daha küçük entegrasyon yaması upstream dosyalarını değiştirir. `scripts/prepare-source.js` ikisini de sıkı biçimde uygular ve hiçbir şey kopyalanmadan güvenli olmayan overlay yollarını reddeder: checkout dışındaki yollar, sembolik bağlantılar, `.git` ve `GIT~1` gibi 8.3 kısa adlar, Windows aygıt adları (`CON`, `NUL`, `CONIN$`, `COM¹` ve diğerleri, uzantıdan önce boşluk bulunanlar da) ve yalnızca büyük/küçük harf farkı olan adlar. Yukarıdaki güncelleme denetimi dışında hazırlanan kaynak önceki derlemeyle aynıdır (upstream v0.1.5 için win.4 ağacı `888b1e1b2cf321c2d4785a171c6393a429a54b44`; bu sürümünki `224c7233e83fccd2e5c8cba729d4aeeca6dc6895`).
- **Derleme öncesi ve sırasındaki kontroller.** Önce hızlı Linux ön kontrolü çalışır (sürüm notları, kaynak hazırlığı, sözdizimi kontrolleri, kendi betik testlerimiz). Ardından Windows derlemesi, kendi upstream etiketi klonu ve hazırlanan ağacı ön kontrolde görülenle tam eşleşmedikçe durur.
- **Sabitlenmiş derleme araçları.** Windows çalıştırıcı görüntüsü, Node.js, uv, Python ve PyInstaller tam sürümlere sabitlenir ve sürümleri günlüğe yazdırılır.
- **Yayımlama.** Sürüm taslak olarak oluşturulur, yüklenen her dosyanın adı, boyutu ve SHA-256 özeti derlenen dosyalara göre denetlenir ve ancak sonra yayımlanıp Latest işaretlenir. Başarısız çalıştırma sürüm hakkında tahmin yürütmek yerine GitHub'ın doğruladığını bildirir; mevcut sürüm veya Git etiketi üzerine asla yazılmaz.
- **Upstream izleyicisi.** Başarısız sürüm sorgusu artık "sürüm yok" sayılmak yerine çalıştırmayı durdurur; kalan taslak sürüm günlük denetimi durdurur ve sessizce başarısız olmak yerine bir izleme sorununu açar (veya günceller).
- Testler: `tests/desktop_update_window_windows.js` içindeki saatlik denetim (sahte sayaçlar: aralık, anahtar, örtüşme yok, indirilen güncellemenin kontrolleri durdurması, sessiz hatalar, uyku), `scripts/prepare-source.test.js`, `source-identity.test.js`, `publish-release.test.js` ve `report-draft-issue.test.js` (sahte `gh` ile) ve `next-version.test.js` içindeki ek vakalar.

## [0.1.5-win.4] - 2026-12-11

Hâlâ FreeHand v0.1.5 tabanlı.

### Eklendi
- **Başlangıç seçenekleri.** **Ayarlar → Genel → Başlangıç** altında iki anahtar vardır; ikisi de varsayılan olarak kapalı ve sonraki başlangıç için korunur: **Freehand'i ekranı kaplayacak şekilde başlat** ve **Freehand'i tam ekran başlat**. İkisi birlikte uygulanamaz: birini açmak diğerini kapatır ve elle düzenlenmiş `state.json` ikisini de içeriyorsa tam ekran önceliklidir. Pencere yine tema renginde gizli oluşturulur ve sayfası çizildikten sonra zaten ekranı kaplamış veya tam ekran olarak gösterilir, dolayısıyla hiçbir şey parlamaz. F11 tam ekrandan çıkar.
- **Yenilikler penceresi**, ADADP CAB Yenilikler iletişim kutusuna göre tasarlandı. Güncellemeden sonraki ilk başlatmada kendi kendine (pencere açıldıktan kısa süre sonra) ve **Yardım → Yenilikler** (ve Ayarlar → Hakkında → Yenilikler) üzerinden açılır. Hakkında ve güncelleme penceresi gibi tasarlanmıştır: temalı, İbranice'de sağdan sola, parlama yok, Kapat düğmesi yok (Esc ve başlık çubuğu kapatır).
  - Geldiğiniz sürümden sonraki her sürüm için iki bölüm listeler: **özgün Freehand değişiklikleri** (microsoft/FreeHand sürüm notları, her upstream sürümüne dayanan ilk sürümle gösterilir) ve **bu Windows derlemesinin değişiklikleri**: eklenen, değiştirilen, düzeltilen. Menüden her sürümü listeler. CAB'deki gibi sürümler notların yanındaki sütunda bulunur.
  - Notlar bu depoda `whatsnew/releases.json` dosyasındadır, İngilizce ve İbranice olarak derlemeyle uygulamaya kopyalanır; `scripts/check-whatsnew.js`, bu değişiklik günlüğüyle eşleşmezse derlemeyi başarısız kılar.
  - Alt bilgideki **Sonraki açılışta tekrar göster** kutusu, CAB'deki gibi pencere her açıldığında işaretli değildir. Pencereyi herhangi bir yolla kapatmak bu sürümün notlarının görüldüğünü kaydeder; böylece bir kez görünür. Önce kutuyu işaretlemek sonraki açılışta tekrar gösterir.
  - Geldiği sürümün kaydı olmayan kurulum (0.1.5-win.3 bunu tutmuyordu) 0.1.5-win.3'ten gelmiş sayılır; yeni kurulum hiçbir şey göstermez.

### Değiştirildi
- **Pencerenin konumu daha iyi korunur.** Kayıtlı konum bağlı ekranlarla karşılaştırılır (bağlantısı kesilen ekrandaki pencere ana ekranda açılır, ekrandan büyük boyut küçültülür) ve pencereyi kapattığınızda normal pencere hâlindeki konum hatırlanır; böylece ekran kaplamayı veya tam ekranı bitirince önceki konuma döner.
- **Freehand Kılavuzu** (İngilizce ve İbranice) artık güncelleme ayarlarını, penceresini ve bildirimini, model seçiciyi, Hakkında'yı, başlangıç seçeneklerini ve Yenilikler'i kapsar.
- Testler: `tests/desktop_startup_windows.js` ve `tests/desktop_whatsnew_windows.js` (iki seçenek ve birbirini dışlaması, kayıtlı konum, Yenilikler'in ne zaman belirdiği ve kutunun işlevi, pencere, iki dildeki notlar) ve `scripts/check-whatsnew.test.js`. Yükleyici duman testi iki yeni anahtarı, İbranice ve İngilizce Yenilikler'i görüntüler ve uygulamayı ekranı kaplamış ve tam ekran olarak başlatır (daha önceki kayıtlı sürümle, Yenilikler'in kendi kendine açılması için).

## [0.1.5-win.3] - 2026-12-11

Hâlâ FreeHand v0.1.5 tabanlı.

### Eklendi
- **Masaüstü uygulamaları gibi güncellemeler.** Freehand başladığında ve dört saatte bir sessizce yeni sürüm arar, arka planda indirir ve kenar çubuğunun alt bilgisinin üzerinde küçük bildirim gösterir: **Güncelleme hazır**, yanında **Güncellemek için yeniden başlat**. Tıkladığınızda veya Freehand'den çıktığınızda güncelleme (sessizce) yüklenir. Mesaj kutusu sizi bölmez.
  - **Ayarlar → Genel → Güncellemeler** bölümünde varsayılan olarak açık ve sonraki başlatma için korunan iki anahtar vardır: **Güncellemeleri otomatik denetle** ve **Güncellemeleri arka planda otomatik indir**. İndirmeler kapalıyken bildirim **Güncelleme mevcut** der ve **İndir** sunar.
  - **Güncelleme penceresi.** **Yardım → Güncellemeleri denetle…**, bildirim alanındaki **Güncellemeleri denetle…** ve Ayarlar'daki **Güncellemeleri denetle…**, Hakkında gibi tasarlanmış, temaya uygun, İbranice'de sağdan sola ve parlamasız pencere açar. Denetleniyor, güncel, sürümü ve notlarıyla güncelleme (**İndir**, **Daha sonra**, **Sürüm notları**), indirme ilerlemesi, **Güncellemek için yeniden başlat** veya hata nedenini **Yeniden dene** ve **İndirme sayfasını aç** ile gösterir. Eski akışın sistem mesaj kutularının, "elle yükleyin" seçeneği dahil, yerini alır.
  - Yükleyici yalnızca yerel hizmet boşta olduğunda çalışır: değiştirilmesi gerektiği için önce hizmet durdurulur (taslaklar kaydedilir). Görevler çalışıyorsa **Güncellemek için yeniden başlat** bunu belirtir ve güncelleme korunur; o anda çıkmak onu sonraki sefere bırakır.
  - Sürümler önceki gibi bulunur (bu deponun GitHub sürümleri, `latest.yml`, yükleyicinin SHA-512 özeti); böylece 0.1.5-win.2 ve eski derlemeler kendi eski akışlarıyla bu sürümü alır.
- Testler: `tests/desktop_update_window_windows.js` (anahtarlar ve varsayılanları, zamanlama, her durum, yalnızca hizmet boşta iken yeniden başlatma veya çıkışta kurulum, güncelleme penceresi ve win.2 derlemesinin bu sürümü bulması). İbranice duman testi güncelleme penceresini her durumda İngilizce ve İbranice, sayfa bildirimini ve anahtarları görüntüler; anahtar kapatmanın `state.json` içinde korunduğunu denetler.

### Düzeltildi
- **İbranice: model seçicide model simgesi ile adı arasında boşluk yoktu** (model listesinde ve oluşturucu etiketinde). Simge kod için tasarlanmış soldan sağa kuralına takılıyor, dolayısıyla kenar boşluğu yanlış tarafta kalıyordu. Artık iki yönde de boşluğunu koruyor; İngilizce değişmedi.

### Değiştirildi
- **Hakkında daha geniştir (740 px) ve Kapat düğmesi yoktur.** İngilizce ve İbranice'de her satır bir veya iki sözcük satır kaydırmadan sığar (sorumluluk reddi satır başına bir cümledir); pencere gösterdiği içeriğin yüksekliğini alır. `Esc` ve başlık çubuğundaki kapatma düğmesi kapatır.
- İbranice sorumluluk reddi, iki Latin adının satırda birbirine karışmaması için yeniden yazıldı.

## [0.1.5-win.2] - 2026-12-11

Hâlâ FreeHand v0.1.5 tabanlı. Bu sürüm arayüzle ilgilidir.

### Düzeltildi
- **Freehand Kılavuzu artık koyu modda beyaz parlamaz.** Kılavuz penceresi beyaz açılır ve bir saniye sonra koyulaşırdı. Artık tema arka planıyla gizli açılır; tema, palet, dil ve yönü adresinde alır, böylece ilk çizimden önce `<head>` içinde ayarlanır (`desktop/windows/shared/boot.js`), sonra `ready-to-show` ile gösterilir. Ana pencere ve yeni Hakkında penceresi de aynı şekilde tema arka planıyla açılır.

### Eklendi
- **İbranice sağdan sola düzen.** İbranice seçildiğinde tüm sayfa sağdan sola yerleşir (`<html dir="rtl" lang="he">`) ve dil değiştiğinde yeniden yüklemeden hemen değişir. İngilizce değişmez.
  - Stil sayfaları sol ve sağ yerine mantıksal özellikler kullanır (`margin-inline-start`, `inset-inline-end`, `border-inline-start`, `text-align: start`, …); böylece tek stil sayfası iki yönü de destekler. Küçük `rtl.css` geri kalanını işler: kenar çubuğunu ve yön simgelerini (ok uçları, geri, panel), anahtarları, açılır liste oklarını ve dar ekran kenar çubuğunu yansıtır.
  - Kod, yollar, terminaller, farklar, Mermaid diyagramları, anahtarlar ve model adları soldan sağa kalır. Sohbet mesajları ve girdiler kendi metin yönünü izler (`unicode-bidi: plaintext`); böylece İngilizce yanıt hâlâ soldan sağa yerleşir.
  - `direction.js` ilk çizimden önce dili ve yönü ayarlar; sayfa sıçrama yapmaz.
- **Her yerde İbranice.** Web arayüzü ve masaüstü kabuğundaki görünür her dizenin uzun açıklamalar dahil artık İbranicesi vardır. Bu, 60 yeni sözlük girdisi (8 tane daha gözden geçirildi), parçalardan oluşturulan mesajlar için 102 İbranice kalıp (sayılar, adlar, yollar) ve 32 yeni masaüstü kabuğu dizesidir (Hakkında, güncelleyici hataları, ses adları). Freehand, MCP, GitHub, Git, gh, `SKILL.md` ve model adları gibi adlar İngilizce kalır; İbranice cümle içindeki yollar ve adlar ters çevrilmemesi için yalıtılır. Yeni test: `tests/web_hebrew_complete.js`, arayüz veya kabuktaki herhangi bir dizenin İbranicesi yoksa başarısız olur.
- **İki tema: CAB Parchment ve Omarchy (Tokyo Night)**, ADADP CAB uygulamasının renkleriyle. Ayarlar → **Görünüm** → **Tema** bölümündedir (İbranice: קלף CAB, Omarchy (לילה בטוקיו)); sayfayı, açılır listeleri ve seçeneklerini, Ayarlar'ı, Mermaid diyagramlarıyla Kılavuz'u ve Hakkında'yı renklendirir. Her pencere temanın kendi arka planıyla açılır.
- **Freehand hakkında ayrı bir penceredir**, yerel mesaj kutusu yerine Kılavuz gibi tasarlanmıştır: sürüm, upstream sürümü ve commit'i, gayriresmî derleme notu, telif hakkı (ADADP AI LTD) ve depo, lisans, üçüncü taraf bildirimleri bağlantıları. Temayı izler, parlamasız açılır, dil İbranice olduğunda İbranice ve sağdan soladır; `Esc` veya **Kapat** ile kapanır.

### Değiştirildi
- Ayarlar → **Görünüm** → **Tema** açılır listedir (Sistem, Açık, Koyu, CAB Parchment, Omarchy).
- CI: İbranice duman testi, sayfanın sağdan sola ve kodun soldan sağa olduğunu, Kılavuz'un koyu açıldığını, Hakkında'nın İbranice açılıp Esc ve Kapat ile kapandığını da denetler; Ayarlar'ı, iki yeni temayı ve Hakkında'yı İbranice ve İngilizce görüntüler. `tests/desktop_themes_windows.js` temaları, parlamasız pencere seçeneklerini ve stil sayfalarında fiziksel sol/sağ kalmadığını denetler.

## [0.1.5-win.1] - 2026-12-10

### Değiştirildi
- **FreeHand v0.1.5 tabanlı** (microsoft/FreeHand, ön sürüm): otomatik özetler kapalıyken son çare bağlam sıkıştırması; terminal arayüzünün gösterdiklerinden terminal denetim dizilerinin kaldırılması; terminalde fareyle kopyalamanın metni yazıldığı gibi koruması; `~/.freehand` (`FREEHAND_HOME`) özel tutulur (0700); kalıcı MCP sunucuları çökme sonrasında yeniden başlatılır ve soket hatalarını mesaj olarak bildirir; yalnızca harf büyüklüğü değişen yeniden adlandırmanın geri alınması ve eski anlık görüntü `index.lock` düzeltildi.
- Windows yaması buna taşındı. İki çakışma, ikisi de elle çözüldü:
  - `mcp.py`: TCP loopback aracı adresi (`tcp:127.0.0.1:<port>:<secret>`) upstream'in yeniden yazılmış `_sock_call` işlevinde, upstream zaman aşımı kontrolü ve zaman aşımı ile soket hatalarını `McpError` olarak sarmalamasıyla korunur. Gizli başlatma, `npx.cmd` araması ve `${secret:}`/`${gh:token}` işleme değişmez; yeniden başlatılan kalıcı sunucu aynı gizli başlatmayla açılır. (Kalıcı proxy yalnızca POSIX'te kalır: Unix soketi gerektirir.)
  - `snapshots.py`: kilit uyumluluk katmanı (POSIX'te `fcntl`, Windows'ta `msvcrt`) ve gizli `git` başlatması yeni `_git`/`_locked` içinde korunur; artık kilit tutulduğunda eski `index.lock` da temizlenir.
- `~/.freehand` 0700 (#412): upstream, Windows'ta bulunmayan `os.getuid()` çağırıyordu; dolayısıyla her başlangıç başarısız olurdu. Windows'ta kontrol atlanır (klasör ACL ile özeldir).
- İbranice: yeni sıkıştırma notunun ("Context compacted: … → ~… tokens" ve "Context nearly full, compacted as a fallback: …") İbranice (ve Çince) kalıpları vardır.

## [0.1.4-win.3] - 2026-12-09

### Düzeltildi
- **ACP, kalan kısmı.** Windows'ta upstream'in kendi ACP testlerini çalıştırmak, artık düzeltilen üç gerçek hata ve testlerde dört varsayım ortaya çıkardı:
  - stdout okumayı bırakan istemci ajanı açık tutuyordu: engelleyici yazma zaman aşımına uğrayamıyordu. Artık yardımcı iş parçacığı yazmayı yapar ve POSIX'teki gibi yazıcı `STALL_S` sonrasında vazgeçer; böylece ajan sona erer ve hiçbir şey alan beklemez.
  - Testlerin süreç kontrolleri Windows'ta süreci sona erdiren (veya WinError 87 ile başarısız olan) `os.kill(pid, 0)` kullanıyordu ve Git Bash `$$` değeri Windows pid değildir. Artık `tests/pidutil.py` ve `/proc/$$/winpid` kullanılır.
  - Testler `pwd` (MSYS yolu, `/c/Users/...`) ile Windows yolunu karşılaştırıyordu; artık `pwd -W` kullanılır. "Önce istem alındı" testi doğrudan `fcntl` içe aktarıyordu; ürünle aynı kilit uyumluluk katmanını kullanır. Aracının Windows'ta özel soket klasörü yoktur (gizli anahtarla 127.0.0.1'de dinler) ve işaretleyici yol kontrolü Windows'ta `\` varken `/` kullanıyordu.
- CI, Windows çalıştırıcısında upstream `test_acp.py` ve `test_acp_mcp.py` dosyalarını zorunlu testler olarak çalıştırır.

## [0.1.4-win.2] - 2026-12-09

### Eklendi
- **Windows'ta ACP.** `freehand acp` çalışır: arka plan iş parçacığı stdin okur (Windows kanalları `select()` ile yoklanamaz), yazmalar engelleyicidir ve POSIX yolu değişmez. Oturum MCP aracısı (`acp_mcp.py`), Windows'taki Python'da `AF_UNIX` olmadığı için Unix soketi yerine oturum başına gizli anahtarlı loopback portu kullanır. 0.1.4-win.1'in "kullanılamıyor" mesajı artık yok.
  - Testler: `tests/test_windows_acp.py` `freehand acp` komutunu konsol penceresi olmadan gerçek kanallarla başlatır, ilklendirme, yeni oturum ve tek istem yapar; CI ayrıca yüklü `freehand.exe` karşısında `scripts/smoke-acp.js` ve bilgi amaçlı upstream `test_acp.py` ve `test_acp_mcp.py` çalıştırır.
- **İbranice, daha eksiksiz.**
  - Uygulama menüsü (Dosya, Düzenle, Görünüm, Pencere, Yardım; Freehand Kılavuzu, Güncellemeleri denetle… ve Freehand hakkında ile), bildirim alanı menüsü, güncelleme ve kurtarma iletişim kutuları ve Hakkında penceresi sayfa dilini izler ve değiştiğinde yeniden oluşturulur (`desktop/windows/language.js`; sayfa dili `freehandDesktop.setLanguage` ile bildirir).
  - İbranice girdisi olmayan 138 arayüz dizesi daha (mesajlar, git ve proje iletişim kutuları, ayar ipuçları) ve masaüstü kabuğunun kendi sözcükleri.
  - **İbranice kılavuz:** `docs/FREEHAND-MANUAL.he.md`. Görüntüleyici dil İbranice olduğunda açar (aksi hâlde veya dosya eksikse İngilizce) ve yalnızca kendi penceresinde sağdan sola yerleştirir; kod blokları ve diyagramlar soldan sağadır.
  - Hakkında penceresi çevrilmiştir; yerel iletişim kutusu olduğu için sağdan sola yerleştirilmez.
- Kılavuz (İngilizce ve İbranice) ve bu değişiklik günlüğü ACP ve İbranice eklemelerini kapsar.

## [0.1.4-win.1] - 2026-12-09

### Değiştirildi
- **FreeHand v0.1.4 tabanlı** (microsoft/FreeHand). Upstream değişiklikleri: tarayıcı arayüzü artık belirtecini çerezde tutmaz (#289), ACP oturumları (#228), masaüstü uygulamasının paketlenmiş CLI'sından başlatılan MCP çalışanları (#348), sohbette daha iyi matematik, önizlemedeki görüntüler arasında ilerleme, kendi düzenlemelerinizi koruyan Geri Al ve geri sarma ve model düzeltmeleri.
- Windows yaması v0.1.4'e taşındı: MCP stdio başlatıcı hâlâ `npx` çözümler ve gizli başlar, `${secret:...}` ile `${gh:token}` bağımsız değişkenlerde hâlâ çalışır; oturum MCP çalışanları (`acp_mcp.py`) kendi süreç gruplarında gizli başlatılır ve `taskkill /T` ile durdurulur.
- `freehand acp` bu sürümde Windows'ta çalışmıyordu (`select()` ile stdin kanalında bekler); bunu bildirip çıkıyordu. 0.1.4-win.2'de düzeltildi.
- Yeni Geri Al/geri sarma birleştirmesi ve blob okumaları `git` komutunu konsol penceresi olmadan başlatır; gizli konsol testi ikisini de yakaladı.
- Yeni görüntü önizleme düğmeleri için İbranice dizeler. Kılavuz artık v0.1.4'ü açıklar.

## [0.1.3-win.4] - 2026-12-09

### Eklendi
- **Yardım → Freehand Kılavuzu** (`F1`) ve **Ayarlar → Freehand Kılavuzu** (Hakkında'dan sonra): kılavuz [`docs/FREEHAND-MANUAL.md`](docs/FREEHAND-MANUAL.md) kendi penceresinde.
  - Çevrimdışı çalışır: marked, DOMPurify ve Mermaid paketlenir (`vendor/manual/`, derlemede `SHA256SUMS` ile denetlenir, lisanslar dahil). Ağdan hiçbir şey yüklenmez.
  - HTML'yi temizler, web bağlantılarını varsayılan tarayıcıda açar, `#` bağlantıları ve İçindekiler listesini kaydırır, tabloları, kodu ve Mermaid diyagramlarını çizer; uygulamanın açık veya koyu temasını izler.
  - Markdown işleme hattı `saharben/adadp-kanban-roadmap` görüntüleyicisini izler (Telif hakkı (c) 2026 ADADP AI LTD).
- **İbranice (עברית)**, Ayarlar → Görünüm → Dil bölümünde Çince gibi İngilizce metin anahtarlı tabloyla (`i18n-he.js`). Sağdan sola düzen yoktur ve masaüstü menü çubuğu İngilizce kalır.
- Testler: `tests/desktop_manual_windows.js` (menü öğesi, Ayarlar girdisi, bağlantılar, çevrimdışı görüntüleyici ve Electron'da tüm diyagramlarıyla çizilen kılavuz) ve `tests/web_hebrew.js` (tablo kapsamı, İngilizce korunan adlar, dil değiştirme). CI: yükleyici duman testi kılavuzu Ayarlar üzerinden açar.

## [0.1.3-win.3] - 2026-12-09

### Düzeltildi
- **Ayarlar → Beceriler → İçe aktar… bir .zip dosyasını metin olarak yüklüyordu.**
  - Neden: İçe aktar… seçilen her dosyayı `file.text()` ile okuyup "Beceri yaz" düzenleyicisine koyuyordu. Adı, yalnızca `.md` kaldırılan dosya adından geliyordu; böylece .zip dosyası `android-kotlin-skill.zip` adlı `PK…` anlamsız verisi olarak görünüyordu.
  - Adından veya `PK` başlangıcından algılanan .zip artık beceri yükleyicisine gider, bir şey yüklenmeden önce önizleme gösterilir.
  - UTF-8 metin olmayan diğer tüm dosyalar mesajla reddedilir.
  - Ad SKILL.md ön bilgilerinden gelir; aksi hâlde dosya adının uzantısız kısa adıdır.
  - Seçici yalnızca Markdown dosyaları sunar.
- Boş durum metni artık bir .zip veya GitHub deposu için **Yükle…** seçeneğini belirtir.

### Eklendi
- **CI:** yükleyici duman testi, yüklü uygulamada DevTools protokolüyle Ayarlar → Beceriler'i yönetir. **İçe aktar…** ve **Yükle… → Bir .zip seçin…** öğelerine tıklar, dosya seçiciyi `tests/fixtures/android-kotlin-skill.zip` ile yanıtlar ve becerinin tümüyle yüklendiğini denetler.

## [0.1.3-win.2] - 2026-12-09

### Eklendi
- **Kapatırken bildirim alanına küçült**, varsayılan olarak açık (Ayarlar → Genel):
  - Pencere kapanınca Freehand, "Freehand (Unofficial Windows)" araç ipucuyla bildirim alanı simgesine gizlenir.
  - Pencereyi göstermek için simgeye tıklayın. Menüsünde Freehand'i göster, Güncellemeleri denetle… ve Çık vardır.
  - Pencere ilk gizlendiğinde tek seferlik bildirim Freehand'in bildirim alanında çalıştığını söyler.
  - Bunlar hâlâ çıkış yapar: Çık, Dosya → Çık, Ctrl+Q, Windows kapanışı ve güncellemenin yeniden başlatıp yüklemesi.
  - Freehand'i tekrar başlatmak gizli pencereyi gösterir.
- **Yardım → Freehand hakkında:**
  - derleme sürümü ve upstream sürümü, etiketi ve commit'i
  - gayriresmî derleme bildirimi
  - depo bağlantısı
  - lisans ve üçüncü taraf bildirimleri
- **Ayarlar → GitHub:**
  - gh ve Git for Windows'u sürümleriyle algılar ve onaydan sonra ikisinden birini winget ile yükler
  - `gh auth login --web` ile oturum açar (tek kullanımlık kod gösterilir ve tarayıcı açılır)
  - hesabı gösterir, `gh auth setup-git` ve oturum kapatmayı sunar
  - anahtar, belirteci her çağrıldığında `gh auth token` üzerinden gelen ve Freehand'in asla kaydetmediği GitHub MCP sunucusunu ekler
- **Ayarlar → MCP sunucuları → Kayıt defterinden / depodan ekle:**
  - resmi MCP Kayıt Defteri'nde arar veya GitHub depo URL'si alır (önce kayıt eşleşmesi, yoksa dosyalarından tahmin)
  - npm (`npx`), PyPI (`uvx`), OCI (`docker`) ve uzak (`streamable-http`, `sse`) sunucuları ekler
  - herhangi bir şey çalışmadan önce tam komutu ve her ayarı gösterir
  - gizli bilgileri Windows Kimlik Bilgisi Yöneticisi'ne kaydeder
  - araçlarını listeleyerek sunucu bağlantısını test eder
  - Node.js, uv ve Docker için winget kurulumları sunar
- **Ayarlar → Beceriler → Yükle…:**
  - GitHub deposu, içindeki klasör veya .zip dosyasından becerileri yükler
  - becerileri önizler ve ön bilgilerini denetler
  - her becerinin tüm klasörünü yükler
  - yol geçişi veya bağlantılar içeren arşivleri reddeder
- **MCP yapılandırma başvuruları:**
  - `${secret:NAME}` (Kimlik Bilgisi Yöneticisi) ve `${gh:token}` sunucu başlarken çözümlenir, asla `config.json` dosyasına yazılmaz
  - MCP istemcisi eski HTTP+SSE aktarımını konuşur (`"transport": "sse"`)
- **CI:** yükleyici duman testi iki normal uygulama başlangıcını izler ve konsol penceresi görünürse başarısız olur.

### Düzeltildi
- **Uygulama başladığında cmd penceresi parlayabiliyordu.**
  - Sunucu başlatıcı artık hiç konsol olmadan başlar (`DETACHED_PROCESS`).
  - Arka plan sunucusu kendisine verilen konsolları gizler.
- **Yeni oturum model seçicisi aynı modelleri iki kez listeliyordu** ("ChatGPT" ve "OpenAI").
  - Neden: anahtarsız eski OpenAI bağlantısı ChatGPT oturumuna dönüyordu.
  - Varsayılanın hizmeti, kimlik bilgileri ve modelleriyle eşleşen bağlantı artık grup olarak gösterilmez.
- **Ayarlar'daki açılır listeler koyu temada okunamıyordu** (Windows'un beyaz listesinde açık metin). Seçenekleri artık tema renklerini alır.
- **Bir beceriyi kaldırmak** artık (onaydan sonra) yalnızca `SKILL.md` değil, tüm klasörü siler.

## [0.1.3-win.1] - 2026-12-09

### Eklendi
- FreeHand v0.1.3'ün ilk yerel Windows x64 derlemesi: WSL olmadan CLI, arka plan sunucusu ve masaüstü uygulaması, bu deponun sürümlerinden güncellenir.
