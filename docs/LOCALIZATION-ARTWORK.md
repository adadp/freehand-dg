# Localized welcome lettering

Freehand DG uses SVG outlines for all nine languages. Existing English and approved Gveret Levin Hebrew artwork remain byte-for-byte unchanged. The seven additional assets use the same gradient and existing welcome animation, no remote fonts or font installation. The exact localized two-line phrases match the public Freehand DG website as read on 2026-12-28.

## Pinned font inputs (used to create artwork only)

| Family | File | Git blob | SHA-256 | Pinned source |
|---|---|---|---|---|
| Caveat | `Caveat-Regular.ttf` | `6a6526a4e48032ca881e945b8859c1d11b3376cb` | `7af58d70e539c9195cc328617a68c9961ed804a4404b0b818989ba7c013e8776` | [file](https://raw.githubusercontent.com/googlefonts/caveat/59745e818ef7973e11e70cb1358d0e902b56c5fc/fonts/ttf/Caveat-Regular.ttf) |
| Caveat | `OFL.txt` | `6e5220c9576d98dfc684e550ddf0d87f68b3edc5` | `1f9d81d094273d82f3898a1ee8b598a717d050ecbf5ff7bede105b704880157b` | [file](https://raw.githubusercontent.com/googlefonts/caveat/59745e818ef7973e11e70cb1358d0e902b56c5fc/OFL.txt) |
| KleeOne | `KleeOne-Regular.ttf` | `a8d1fb83ab703597032b50ace882488916150692` | `74cb0a6523cc22b221ceaa7b78b56cea66512ec14b4145fd0102ffe27c30d084` | [file](https://raw.githubusercontent.com/googlefonts/Klee/8b0532731b63ad8a445ca341d8d7d941079b83ab/fonts/ttf/KleeOne-Regular.ttf) |
| KleeOne | `OFL.txt` | `cb9ced3f0aad10958824080d84c391100bc53986` | `e376b0df8e8a2345a9533db6f0a5333a1107975569ad9d1973a7ee557161ca38` | [file](https://raw.githubusercontent.com/googlefonts/Klee/8b0532731b63ad8a445ca341d8d7d941079b83ab/OFL.txt) |
| MaShanZheng | `MaShanZheng-Regular.ttf` | `a6ab20d1bd5f27fcfc4ed52515627d1bffb3b6d0` | `b844c59bf20bf530e41c20d6ff12b383b23a2e553b9b68cc89f070869213155d` | [file](https://raw.githubusercontent.com/googlefonts/mashanzheng/6bfdbe288f5935c6e9072cdd6ab1aa102a006aab/fonts/ttf/MaShanZheng-Regular.ttf) |
| MaShanZheng | `OFL.txt` | `9e252e1997092670936a7f1d38560973d919f6b0` | `d7bdb1cee215b689e23c2f95672a6084c790542170648267a55114103d756a08` | [file](https://raw.githubusercontent.com/googlefonts/mashanzheng/6bfdbe288f5935c6e9072cdd6ab1aa102a006aab/OFL.txt) |

All three fonts use the SIL Open Font License 1.1. Exact license texts are in `vendor/lettering/`. The repository and runtime ship only static SVG artwork and notices, not the TTF files. Font inputs were owner-approved and downloaded once from the pinned upstream commits; lengths and Git blob hashes matched the repository trees, and every tagline code point was checked against the Unicode cmap.

## Artwork assets

| Locale | Family | Two lines | SHA-256 |
|---|---|---|---|
| fr | Caveat | Donnez carte blanche à vos agents IA.<br>Gardez le dernier mot. | `535a2112ba078d4a3559d99d566c975d7a887c00e63744c36677d4284fa11eb2` |
| de | Caveat | Geben Sie Ihren KI-Agenten freie Hand.<br>Sie haben das letzte Wort. | `4b2ea73c3b64234f68864bf88c19c55de10883b578435a46a815adf77f722890` |
| it | Caveat | Dai carta bianca ai tuoi agenti IA.<br>A te l’ultima parola. | `c62ff88732bbe4bbdbe48f6cd3cb2366f26d672881c8aadade884d7d21aab1f0` |
| ja | Klee One | AIエージェントに自由を。<br>最終判断はあなたの手に。 | `b8dabb211208685f408d6cfe8e89467ee7ff5dc2173a78c710223b1b0964881c` |
| ru | Caveat | Дайте ИИ-агентам свободу действий.<br>Последнее слово за вами. | `04bb509c67a9425d310752149927a2f1085b49e8e99b2054f56099fc8ace5e5f` |
| es | Caveat | Da rienda suelta a tus agentes de IA.<br>Tú tienes la última palabra. | `98901dc68865e2ccc1a401f4db43dcb38e9993bf0d4cfcc0ce9cf561e73c5612` |
| zh | Ma Shan Zheng | 让 AI 智能体放手去做。<br>最终由你拍板。 | `e60cd8962723e25baef5f2dae9e6c0d2f7b4ceed1d44d9df0854a958c6c9d2b7` |

## Reproducing an SVG

Use the included one-font-at-a-time `scripts/Generate-WelcomeTagline.ps1` with the exact font hash and the two phrases above. It loads the TTF privately using Windows System.Drawing.Common, creates two vector outlines with the original gradient, and writes UTF-8 SVG. It does not install fonts or use external services. The surrounding group is the existing animation target; the rendered image itself depends on no fonts. Generation and visual acceptance must be performed on a disposable source checkout. The asset is generated with a 780 x 160 viewBox, each line centered, shared font scale to fit within 740 x 54 maximum bounds.

Example (local approved font path, two exact phrases):

```powershell
.\scripts\Generate-WelcomeTagline.ps1 -FontFile <local-ttf> -FontSha256 <hash> `
  -Line1 <first-line> -Line2 <second-line> -Lang fr -Output <svg-output>
```

The unchanged generic server static-file map accepts SVG and the existing PyInstaller `--collect-all freehand` packages web resources. Packaging itself is a later approval gate.

## Approved Hebrew refinement (win.2)

Gveret Levin outlines and AI order unchanged. ViewBox expanded proportionally around center to -20 -4.79 399 95.58, approximately 10% smaller visible lettering. SHA-256 `0b023073d4c4e9f7f0cc00df8d3045b8a3b47cc7fa67fcce4709977dec790e7c`. Approved by the owner after four theme screenshots, actual RTL and explicit motion verification. The other eight assets remain byte-identical.

## Additional candidate artwork (ko, pt, pl, nl)

Wording verified against the live Freehand DG website. Korean uses Nanum Pen Script Regular (OFL 1.1); Portuguese, Polish and Dutch use pinned Caveat Regular. No font binaries are distributed. The Korean font is supplied by google/fonts at d50d12f162efc7bde4ce60f64b03949c56c9f317, git blob 565747d0573126bb057d0675151c894bf019d7a5, SHA-256 6f0d1ab29c7894010dc88831fb7a0a51edb79136e450344183de5b1a8b52bd43. Each glyph was verified against the font cmap.

- ko: AI 에이전트에게 자율성을 주세요. 최종 결정은 여러분의 몫입니다. | SVG SHA-256 e822992eb9048e81a53962df90be5b004e504fc330e1a2732bfe535aa298251f
- pt: Dê liberdade aos seus agentes de IA. A palavra final é sua. | SVG SHA-256 ba2a0504ac520fea43d48a96a53adb61c7820ef1a57718ecfa0e75295daedffc
- pl: Daj agentom AI wolną rękę. Ostatnie słowo należy do Ciebie. | SVG SHA-256 854845bba938181201974c11f9c406ee168a55be80c8380712f93f96faf1dba1
- nl: Geef je AI-agenten de vrije hand. Jij hebt het laatste woord. | SVG SHA-256 586b1b92ebf8797824ebbb649e3bd7d09640c43d2c8b4ac61792b2f267ee4969

## 0.2.2-win.1 additional artwork

New locale wording was translated from the established DG welcome tagline. Indonesian, Turkish and Ukrainian use the previously pinned Caveat Regular; Vietnamese uses Pacifico Regular, and Traditional Chinese uses LXGW WenKai TC Regular. All required glyphs were verified against the pinned font cmap before outline generation. No font binaries are distributed.

| Locale | Font | Wording (two lines) | SHA-256 of SVG |
|---|---|---|---|
| tr | Caveat | Yapay zekâ ajanlarınıza özgürlük tanıyın.<br>Son söz sizin olsun. | `2270bafa7407dcfe5feaed7eaeb81e88e0c67ded423ccc12144af6b96911d419` |
| zh-TW | LXGW WenKai TC | 讓你的 AI 代理程式放手發揮。<br>最終決定權由你掌握。 | `c4dc8a69bc875de34426c62cba3136dc31ef20f10cd8a9c819adf6dd9c48f012` |
| uk | Caveat | Дайте своїм ШІ-агентам волю.<br>Залиште останнє слово за собою. | `5c9d00599b531c502ff71183ba86f3170d5a5f6352927ddf5852ae8eb800cd2c` |
| vi | Pacifico | Trao quyền tự do cho các tác nhân AI.<br>Giữ quyền quyết định cuối cùng. | `1bd852adc4aab967d5b73598a2a97457b78ea3ce27a18420c9c45b11824a5aad` |
| id | Caveat | Beri agen AI Anda kebebasan.<br>Tetap pegang keputusan akhir. | `ca912f9683c13a531f9278e92b1aad9208931d3a97c2b427890ce3bda6550cb4` |

Pinned new font and license inputs:

- [pacifico/Pacifico-Regular.ttf](https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/pacifico/Pacifico-Regular.ttf) · Git blob `27765d02ac13f241b1e207dbda7b2dd1b68280da` · SHA-256 `5b6c0d5334a7bf77dea52b975c5a0c408878c0f7115ed5b6fb151f634b7bf701`.
- [pacifico/OFL.txt](https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/pacifico/OFL.txt) · Git blob `33864cc8de4dd3ea8f3daab1154be28577918bae` · SHA-256 `a47e5daeda73568969395c656823102678f2eefb0d7d7ecb47aac4cc17e42204`.
- [lxgwwenkaitc/LXGWWenKaiTC-Regular.ttf](https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/lxgwwenkaitc/LXGWWenKaiTC-Regular.ttf) · Git blob `58d7e60237900ffed823f929e13d2b2686483aba` · SHA-256 `4fcc5aec11cbbf737b0cfab7b63796f7f280087a7a656b2f13342cd5e5318d95`.
- [lxgwwenkaitc/OFL.txt](https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/lxgwwenkaitc/OFL.txt) · Git blob `4b0cd68dc387a714b67e4d652bb000c8e65ff0f9` · SHA-256 `4fff27d35db0e22cd81d58da6f20e09f415cf354a3338e3cf1fc0eb9222c7174`.

## Arabic and Hindi artwork (0.2.2-win.4)

Arabic uses Aref Ruqaa Regular; Hindi uses Kalam Regular. Both fonts are SIL OFL 1.1.
The Windows WPF private-font outline generator (scripts/Generate-WelcomeTagline-Shaped.ps1)
uses the pinned file directly, verifies its SHA-256 and glyph coverage, and shapes
each two-line script before producing self-contained SVG paths. No font files are shipped.

| Locale | Pinned font | Git blob | SHA-256 |
|---|---|---|---|
| ar | [Aref Ruqaa Regular](https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/arefruqaa/ArefRuqaa-Regular.ttf) | 49e2c4e29ee2e24c4e36a8857f45a24d13d103f3 | ceb786d83ba92f35e96efcd8623c2858d288e0c543c8761ba35b1020989464f9 |
| hi | [Kalam Regular](https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/kalam/Kalam-Regular.ttf) | 0c956a29348e69bff24a1ae8952fd0b42569311c | 57cecb63d4608019371954274ae1d8c397764debd5b19d4a33c1efa4dc923c0b |

License files: [Aref Ruqaa](../vendor/fonts/arefruqaa/OFL.txt) and [Kalam](../vendor/fonts/kalam/OFL.txt).
The font license bytes at that commit have Git blobs f89db8233df5ee80af5f86b74ade558305ee13aa and 6dd809659a8ccace7ccee108d024d33cd4f936da respectively.

| Locale | Tagline | SVG SHA-256 |
|---|---|---|
| ar | امنح وكلاء الذكاء الاصطناعي حرية التصرف.<br>احتفظ بالكلمة الأخيرة. | c73f1b58df3845e94d8322a1c50e4d37b5bc50e3f47f26517ef6d8add98235bf |
| hi | अपने AI एजेंटों को खुली छूट दें।<br>अंतिम निर्णय आपके हाथ में रहे। | 06797f97ab31380db324c23f5544381f310f31e1d4e1fda536d3cb43df136086 |
