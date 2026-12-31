// SPDX-FileCopyrightText: 2026 ADADP AI LTD (ADADP original localization contributions; upstream and third-party rights retained)
// SPDX-License-Identifier: MIT
"use strict";
// Offline manual viewer copy by locale. The document language is independent of the requested language.
module.exports = {
  en: {"contents": "Contents", "loading": "Loading the manual.", "diagram": "This diagram could not be drawn.", "missing": "The manual file is missing from this installation. Reinstall Freehand DG, or read docs/FREEHAND-MANUAL.md in the repository.", "failed": "The manual could not be opened: ", "title": "Freehand DG Manual", "fallback": "The requested manual is unavailable. Showing the English version."},
  he: { contents: "תוכן העניינים", loading: "טוען את המדריך…", diagram: "לא ניתן היה לצייר את התרשים הזה.",
    missing: "קובץ המדריך חסר בהתקנה הזאת. התקינו מחדש את Freehand DG, או קראו את docs/FREEHAND-MANUAL.he.md במאגר.",
    failed: "לא ניתן היה לפתוח את המדריך: ", title: "המדריך של Freehand DG" , fallback: "המדריך בעברית אינו זמין. מוצגת הגרסה באנגלית." },
  fr: {"contents": "Sommaire", "loading": "Chargement du manuel.", "diagram": "Ce diagramme n’a pas pu être affiché.", "missing": "Le manuel est absent de cette installation. Réinstallez Freehand DG ou consultez le manuel dans le dépôt.", "failed": "Impossible d’ouvrir le manuel : ", "title": "Manuel de Freehand DG", "fallback": "Le manuel en français n’est pas disponible. La version anglaise est affichée."},
  de: {"contents": "Inhalt", "loading": "Handbuch wird geladen.", "diagram": "Dieses Diagramm konnte nicht dargestellt werden.", "missing": "Das Handbuch fehlt in dieser Installation. Installieren Sie Freehand DG erneut oder lesen Sie das Handbuch im Repository.", "failed": "Das Handbuch konnte nicht geöffnet werden: ", "title": "Freehand DG-Handbuch", "fallback": "Das deutsche Handbuch ist nicht verfügbar. Die englische Fassung wird angezeigt."},
  it: {"contents": "Indice", "loading": "Caricamento del manuale.", "diagram": "Non è stato possibile visualizzare il diagramma.", "missing": "Il manuale manca in questa installazione. Reinstalla Freehand DG o consulta il manuale nel repository.", "failed": "Impossibile aprire il manuale: ", "title": "Manuale di Freehand DG", "fallback": "Il manuale in italiano non è disponibile. Viene mostrata la versione inglese."},
  ja: {"contents": "目次", "loading": "マニュアルを読み込んでいます。", "diagram": "この図を表示できませんでした。", "missing": "このインストールにはマニュアルがありません。Freehand DG を再インストールするか、リポジトリのマニュアルをご覧ください。", "failed": "マニュアルを開けませんでした: ", "title": "Freehand DG マニュアル", "fallback": "日本語版のマニュアルがないため、英語版を表示しています。"},
  ru: {"contents": "Содержание", "loading": "Загрузка руководства.", "diagram": "Не удалось отобразить эту диаграмму.", "missing": "В этой установке нет руководства. Переустановите Freehand DG или прочитайте руководство в репозитории.", "failed": "Не удалось открыть руководство: ", "title": "Руководство Freehand DG", "fallback": "Руководство на русском языке недоступно. Показана английская версия."},
  es: {"contents": "Contenido", "loading": "Cargando el manual.", "diagram": "No se pudo mostrar este diagrama.", "missing": "El manual no está incluido en esta instalación. Reinstala Freehand DG o consulta el manual en el repositorio.", "failed": "No se pudo abrir el manual: ", "title": "Manual de Freehand DG", "fallback": "El manual en español no está disponible. Se muestra la versión en inglés."},
  zh: {"contents": "目录", "loading": "正在加载手册。", "diagram": "无法绘制此图表。", "missing": "此安装缺少手册。请重新安装 Freehand DG，或在代码仓库中阅读手册。", "failed": "无法打开手册：", "title": "Freehand DG 手册", "fallback": "简体中文手册不可用，正在显示英文版。"},
};

// Additional locale catalogs; production registry controls admission.
Object.assign(module.exports, {
  "ko": {
    "contents": "목차",
    "loading": "매뉴얼을 불러오는 중입니다.",
    "diagram": "이 다이어그램을 그릴 수 없습니다.",
    "missing": "이 설치에 매뉴얼 파일이 없습니다. Freehand DG를 다시 설치하거나 저장소의 docs/FREEHAND-MANUAL.ko.md를 읽으세요.",
    "failed": "매뉴얼을 열 수 없습니다: ",
    "title": "Freehand DG 매뉴얼",
    "fallback": "요청한 매뉴얼을 사용할 수 없습니다. 영어 버전을 표시합니다."
  },
  "pt": {
    "contents": "Conteúdo",
    "loading": "Carregando o manual.",
    "diagram": "Não foi possível desenhar este diagrama.",
    "missing": "O arquivo do manual está ausente nesta instalação. Reinstale o Freehand DG ou consulte docs/FREEHAND-MANUAL.pt.md no repositório.",
    "failed": "Não foi possível abrir o manual: ",
    "title": "Manual do Freehand DG",
    "fallback": "O manual solicitado não está disponível. Exibindo a versão em inglês."
  },
  "pl": {
    "contents": "Spis treści",
    "loading": "Wczytywanie podręcznika.",
    "diagram": "Nie udało się narysować tego diagramu.",
    "missing": "W tej instalacji brakuje pliku podręcznika. Zainstaluj ponownie Freehand DG lub przeczytaj docs/FREEHAND-MANUAL.pl.md w repozytorium.",
    "failed": "Nie udało się otworzyć podręcznika: ",
    "title": "Podręcznik Freehand DG",
    "fallback": "Żądany podręcznik jest niedostępny. Wyświetlam wersję angielską."
  },
  "nl": {
    "contents": "Inhoud",
    "loading": "Handleiding laden.",
    "diagram": "Dit diagram kon niet worden weergegeven.",
    "missing": "Het handleidingbestand ontbreekt in deze installatie. Installeer Freehand DG opnieuw of lees docs/FREEHAND-MANUAL.nl.md in de repository.",
    "failed": "De handleiding kon niet worden geopend: ",
    "title": "Freehand DG-handleiding",
    "fallback": "De gevraagde handleiding is niet beschikbaar. De Engelse versie wordt weergegeven."
  }
});

// Additional v0.2.2 locale viewer words
Object.assign(module.exports, {
  "zh-TW": {
    "contents": "目錄",
    "loading": "正在載入手冊。",
    "diagram": "無法繪制此圖表。",
    "missing": "此安裝缺少手冊。請重新安裝 Freehand DG，或閱讀儲存庫中的 docs/FREEHAND-MANUAL.zh-TW.md。",
    "failed": "無法開啟手冊： ",
    "title": "Freehand DG 手冊",
    "fallback": "無法提供所選的使用手冊。將顯示英文版本。"
  },
  "id": {
    "contents": "Daftar Isi",
    "loading": "Memuat panduan.",
    "diagram": "Diagram ini tidak dapat digambar.",
    "missing": "Berkas panduan tidak ada dalam instalasi ini. Instal ulang Freehand DG atau baca docs/FREEHAND-MANUAL.id.md di repositori.",
    "failed": "Panduan tidak dapat dibuka: ",
    "title": "Panduan Freehand DG",
    "fallback": "Panduan yang diminta tidak tersedia. Menampilkan versi bahasa Inggris."
  },
  "tr": {
    "contents": "İçindekiler",
    "loading": "Kılavuz yükleniyor.",
    "diagram": "Bu diyagram çizilemedi.",
    "missing": "Bu kurulumda kılavuz dosyası yok. Freehand DG’yi yeniden kurun veya depodaki docs/FREEHAND-MANUAL.tr.md dosyasını okuyun.",
    "failed": "Kılavuz açılamadı: ",
    "title": "Freehand DG Kılavuzu",
    "fallback": "İstenen kılavuz kullanılamıyor. İngilizce sürümü gösteriliyor."
  },
  "uk": {
    "contents": "Зміст",
    "loading": "Завантаження посібника.",
    "diagram": "Не вдалося побудувати цю діаграму.",
    "missing": "У цій інсталяції бракує файлу посібника. Повторно встановіть Freehand DG або прочитайте docs/FREEHAND-MANUAL.uk.md у репозиторії.",
    "failed": "Не вдалося відкрити посібник: ",
    "title": "Посібник Freehand DG",
    "fallback": "Запитаний посібник недоступний. Показано англійську версію."
  },
  "vi": {
    "contents": "Mục lục",
    "loading": "Đang tải hướng dẫn.",
    "diagram": "Không thể vẽ sơ đồ này.",
    "missing": "Bản cài đặt này thiếu tệp hướng dẫn. Hãy cài đặt lại Freehand DG hoặc đọc docs/FREEHAND-MANUAL.vi.md trong kho mã.",
    "failed": "Không thể mở hướng dẫn: ",
    "title": "Hướng dẫn Freehand DG",
    "fallback": "Hướng dẫn được yêu cầu không khả dụng. Đang hiển thị phiên bản tiếng Anh."
  }
});

Object.assign(module.exports, {
  "ar": {
    "contents": "المحتويات",
    "loading": "جارٍ تحميل الدليل…",
    "diagram": "تعذر رسم هذا المخطط.",
    "missing": "ملف الدليل غير موجود في هذا التثبيت. أعد تثبيت Freehand DG أو اقرأ docs/FREEHAND-MANUAL.ar.md في المستودع.",
    "failed": "تعذر فتح الدليل: ",
    "title": "دليل Freehand DG",
    "fallback": "الدليل المطلوب غير متاح. تُعرض النسخة الإنجليزية."
  },
  "hi": {
    "contents": "विषय-सूची",
    "loading": "मैनुअल लोड हो रहा है…",
    "diagram": "यह आरेख नहीं बनाया जा सका।",
    "missing": "इस इंस्टॉलेशन में मैनुअल फ़ाइल गायब है। Freehand DG को फिर से इंस्टॉल करें, या रिपॉज़िटरी में docs/FREEHAND-MANUAL.hi.md पढ़ें।",
    "failed": "मैनुअल नहीं खोला जा सका: ",
    "title": "Freehand DG मैनुअल",
    "fallback": "अनुरोधित मैनुअल उपलब्ध नहीं है। अंग्रेज़ी संस्करण दिखाया जा रहा है।"
  }
});
