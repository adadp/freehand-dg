// SPDX-FileCopyrightText: 2026 ADADP AI LTD (ADADP original localization contributions; upstream and third-party rights retained)
// SPDX-License-Identifier: MIT
// The desktop shell's words (application menu, tray menu, update and About dialogs) in the page's language, for the
// unofficial Windows build. The page reports its language (Settings -> Appearance -> Language) through
// freehandDesktop.setLanguage; unavailable native catalogs fall back to English without losing the selected locale.
// Product and technical names (Freehand DG, FreeHand, GitHub, MCP, Electron ...) stay in English.
"use strict";
const locales = require("./locales");

const HE = {
  "No matching Windows installer is available. Update local builds from source.": "לא נמצאה תוכנית התקנה מתאימה ל-Windows. יש לעדכן גרסאות מקומיות מקוד המקור.",
  "Windows updates require manual installation.": "עדכוני Windows דורשים התקנה ידנית.",
  "The desktop smoke check could not capture a rendered page.": "בדיקת הפתיחה של יישום שולחן העבודה לא הצליחה ללכוד את הדף לאחר הצגתו.",
  "Service icons still show initials.": "סמלי השירותים עדיין מציגים את האותיות הראשונות.",

  // application menu
  "File": "קובץ", "New Session": "שיחה חדשה", "Open Folder…": "פתיחת תיקייה…", "Go Anywhere…": "מעבר מהיר…",
  "Settings…": "הגדרות…", "Quit": "יציאה",
  "Edit": "עריכה", "Undo": "ביטול", "Redo": "ביצוע חוזר", "Cut": "גזירה", "Copy": "העתקה", "Paste": "הדבקה",
  "Select All": "בחירת הכול", "Find…": "חיפוש…", "Find Next": "חיפוש הבא", "Find Previous": "חיפוש קודם",
  "View": "תצוגה", "Files": "קבצים", "Git": "Git", "Terminal": "טרמינל", "Inbox": "תיבת משימות",
  "Service Health": "תקינות השירות", "Toggle Sidebar": "הצגה/הסתרה של הסרגל הצדי", "Reload": "טעינה מחדש",
  "Toggle Developer Tools": "כלי פיתוח", "Actual Size": "גודל רגיל", "Zoom In": "הגדלה", "Zoom Out": "הקטנה",
  "Enter Full Screen": "כניסה למסך מלא", "Exit Full Screen": "יציאה ממסך מלא",
  "Toggle Full Screen": "מסך מלא",
  "Window": "חלון", "Minimize": "מזעור", "Close": "סגירה",
  "Help": "עזרה", "Freehand DG Manual": "המדריך של Freehand DG", "Service Health & Recovery": "תקינות השירות ושחזור",
  "Check for Updates…": "בדיקת עדכונים…", "About Freehand DG": "אודות Freehand DG",
  // tray menu and notice
  "Show Freehand DG": "הצגת Freehand DG", "Freehand DG is still running": "Freehand DG עדיין פועל",
  "Freehand DG is still running in the tray. Click its icon to open it, or choose Quit from its menu to exit.":
    "Freehand DG עדיין פועל במגש המערכת. לחצו על הסמל שלו כדי לפתוח אותו, או בחרו ביציאה מהתפריט שלו כדי לצאת.",
  // update dialogs and results (desktop/updates.js)
  "Download the installer for this computer, then install it manually.": "הורידו את המתקין למחשב הזה והתקינו אותו ידנית.",
  "No matching installer was found. Open the release page to review supported platforms.":
    "לא נמצא מתקין מתאים. פתחו את דף הגרסה כדי לראות אילו פלטפורמות נתמכות.",
  "Open installer download": "פתיחת הורדת המתקין", "Open release page": "פתיחת דף הגרסה", "Later": "מאוחר יותר",
  "Update postponed.": "העדכון נדחה.",
  "Opened the official download. Finish tasks and close Freehand DG before replacing the app.":
    "ההורדה הרשמית נפתחה. סיימו את המשימות וסגרו את Freehand DG לפני החלפת היישום.",
  "Installation waits until tasks and integrated terminals are finished.":
    "ההתקנה ממתינה לסיום המשימות והמסופים המשולבים.",
  "Restart and install": "הפעלה מחדש והתקנה",
  "Update downloaded. Check for updates again when ready to install.":
    "העדכון הורד. בדקו שוב אם יש עדכונים כשתהיו מוכנים להתקין.",
  "Finish running tasks and close integrated terminals before installing.":
    "סיימו את המשימות הרצות וסגרו את המסופים המשולבים לפני ההתקנה.",
  "Restarting to install the update.": "מפעיל מחדש כדי להתקין את העדכון.",
  "Update verification or installation failed. No automatic update was installed.":
    "אימות העדכון או ההתקנה נכשלו. לא הותקן עדכון אוטומטי.",
  "Installation could not start. Your update is kept; check Service Health and try again.":
    "לא ניתן היה להתחיל את ההתקנה. העדכון נשמר; בדקו את תקינות השירות ונסו שוב.",
  "This package cannot install updates in place.": "החבילה הזאת אינה יכולה להתקין עדכונים במקום.",
  "This update cannot be installed automatically on this system.": "לא ניתן להתקין את העדכון הזה אוטומטית במערכת הזאת.",
  "Download the update? You will be asked again before restarting to install.":
    "להוריד את העדכון? תישאלו שוב לפני ההפעלה מחדש להתקנה.",
  "Download": "הורדה",
  "Automatic update failed. Check your connection or use the official installer.":
    "העדכון האוטומטי נכשל. בדקו את החיבור או השתמשו במתקין הרשמי.",
  "Update check failed. Check your connection and try again; no update was installed.":
    "בדיקת העדכונים נכשלה. בדקו את החיבור ונסו שוב; לא הותקן עדכון.",
  "Updates are available in installed releases, not development builds.":
    "עדכונים זמינים בגרסאות מותקנות, לא בגרסאות פיתוח.",
  // recovery dialogs (main.js)
  "Freehand DG recovery": "שחזור Freehand DG", "The local service could not start": "השירות המקומי לא הצליח לעלות",
  "Conversations and credentials were not removed.": "השיחות ופרטי ההתחברות לא נמחקו.",
  "Retry": "ניסיון חוזר", "Choose CLI…": "בחירת CLI…", "Open data folder": "פתיחת תיקיית הנתונים",
  "Installation help": "עזרה בהתקנה", "Choose the freehand executable": "בחירת קובץ ההפעלה של freehand",
  "Development installation": "התקנת פיתוח",
  "Released builds include the CLI. For a source checkout, install it with:": "גרסאות מוכנות כוללות את ה-CLI. עבור עותק מקור, התקינו אותו עם:",
  "Local service startup timed out (45 seconds).": "העלאת השירות המקומי חרגה מהזמן (45 שניות).",
  "The CLI returned an invalid local service address.": "ה-CLI החזיר כתובת שירות מקומי לא תקינה.",
  "The local service refused this operation.": "השירות המקומי סירב לפעולה הזאת.",
  "The bundled CLI is missing. Reinstall Freehand DG, or choose an existing CLI for development.":
    "ה-CLI המצורף חסר. התקינו מחדש את Freehand DG, או בחרו CLI קיים לפיתוח.",
  // About dialog
  "OK": "אישור", "Open repository": "פתיחת המאגר", "License and notices": "רישיון והודעות",
  "Third-party notices": "הודעות צד שלישי",
  // updater errors and the notice window (0.1.5-win.2 sweep)
  "Release discovery failed": "איתור הגרסאות נכשל", "Invalid release response": "תשובה לא תקינה על הגרסאות",
  "Invalid update settings": "הגדרות עדכון לא תקינות", "Invalid startup settings": "הגדרות הפעלה לא תקינות", "Invalid update repository": "מאגר עדכונים לא תקין",
  "Invalid update channel": "ערוץ עדכונים לא תקין", "Native update validation timed out": "בדיקת העדכון חרגה מהזמן",
  "Update is no longer ready": "העדכון כבר לא מוכן", "Installer refused the update": "תוכנית ההתקנה סירבה לעדכון",
  "Missing update metadata": "נתוני העדכון חסרים", "Missing update for this architecture and package": "אין עדכון לארכיטקטורה ולחבילה האלה",
  "Update download failed": "הורדת העדכון נכשלה", "Freehand DG notice": "הודעה מ-Freehand DG",
  "Draft recovery storage exceeds 96 MB": "אחסון שחזור הטיוטות חורג מ-96MB", "No window to save": "אין חלון לשמירה",
  "Not available": "לא זמין", "Invalid or conflicting shortcut": "קיצור מקשים לא תקין או מתנגש",
  "Ding-dong": "דינג-דונג", "Rise": "עלייה", "Marimba": "מרימבה", "Glass": "זכוכית", "Kalimba": "קלימבה",
  "Soft chord": "אקורד רך", "Sparkle": "נצנוץ", "Tick-tock": "טיק-טק", "Bubble": "בועה", "Harp": "נבל",
  // About window (0.1.5-win.2)
  "Version": "גרסה", "Upstream version": "גרסת המקור", "Runtime": "סביבת ריצה", "commit": "קומיט",
  "Repository and updates": "המאגר והעדכונים", "Links": "קישורים",
  "Freehand DG is an independent Windows edition based on Microsoft FreeHand, maintained by ADADP AI LTD. It is not affiliated with, sponsored by, or endorsed by Microsoft.":
    "Freehand DG היא מהדורת Windows עצמאית המבוססת על Microsoft FreeHand, ומתוחזקת על ידי ADADP AI LTD. אין לה זיקה ל-Microsoft, והיא אינה זוכה לחסות או לאישור מטעמה.",
  "Bundled components (Electron, Chromium, Python and its packages) keep their own licenses.":
    "הרכיבים המצורפים (Electron, Chromium, Python והחבילות שלו) נשארים תחת הרישיונות שלהם.",
  "FreeHand: Copyright (c) Microsoft Corporation, MIT License.": "FreeHand: זכויות יוצרים © Microsoft Corporation, רישיון MIT.",
  "Windows port: Copyright (c) 2026 ADADP AI LTD, MIT License.": "הפורט ל-Windows: זכויות יוצרים © 2026 ADADP AI LTD, רישיון MIT.",
  // manual window
  "Contents": "תוכן העניינים", "Loading the manual…": "טוען את המדריך…",
  "This diagram could not be drawn.": "לא ניתן היה לצייר את התרשים הזה.",
  // the update window (windows/updatewindow.js, 0.1.5-win.3)
  "Software update": "עדכון תוכנה", "Checking for updates…": "מחפש עדכונים…",
  "Looking for a newer Freehand DG on GitHub.": "מחפש גרסה חדשה יותר של Freehand DG ב-GitHub.",
  "Freehand DG is up to date": "Freehand DG מעודכן", "You have version {v}, the newest available.": "מותקנת אצלכם הגרסה {v}, החדשה ביותר.",
  "Freehand DG {v} is available": "גרסה {v} של Freehand DG זמינה", "You have version {v}.": "הגרסה שלכם: {v}.",
  "What's new": "מה חדש", "Release notes": "הערות גרסה",
  "Downloading Freehand DG {v}…": "מוריד את Freehand DG {v}…", "{a} of {b}": "{a} מתוך {b}",
  "Ready to install": "מוכן להתקנה",
  "Freehand DG {v} has been downloaded. Restart Freehand DG to finish updating; it is also installed when you quit.":
    "גרסה {v} של Freehand DG הורדה. הפעילו את Freehand DG מחדש כדי לסיים את העדכון; היא תותקן גם כשתצאו מהאפליקציה.",
  "Restart to update": "הפעלה מחדש לעדכון",
  "Finish running tasks and close terminals first; the update is kept.": "סיימו קודם משימות פעילות וסגרו מסופים; העדכון נשמר.",
  "The installer could not start. Your update is kept; try again.": "לא ניתן היה להפעיל את ההתקנה. העדכון נשמר; נסו שוב.",
  "Installing…": "מתקין…", "Freehand DG will open again in a moment.": "Freehand DG ייפתח שוב בעוד רגע.",
  "Couldn't update": "העדכון נכשל",
  "Check your connection and try again, or download the installer yourself.": "בדקו את החיבור ונסו שוב, או הורידו את קובץ ההתקנה בעצמכם.",
  "The download did not finish. Try again, or download the installer yourself.": "ההורדה לא הסתיימה. נסו שוב, או הורידו את קובץ ההתקנה בעצמכם.",
  "Try again": "ניסיון חוזר", "Open download page": "פתיחת דף ההורדה",
  "Update failed": "העדכון נכשל", "Missing update for this computer": "חסר עדכון למחשב הזה",
  "This update cannot be installed automatically": "לא ניתן להתקין את העדכון הזה אוטומטית",
  "The service check timed out": "בדיקת השירות לא הגיבה בזמן", "Saving drafts timed out": "שמירת הטיוטות לא הסתיימה בזמן",
  "Stopping the service timed out": "עצירת השירות לא הסתיימה בזמן",
  // the What's new window (windows/whatsnew.js, 0.1.5-win.4)
  "What's new in Freehand DG": "מה חדש ב-Freehand DG",
  "Changes in every release of this Windows build.": "שינויים בכל הגרסאות של גרסת Windows הזו.",
  "Release versions": "גרסאות", "Loading changes…": "טוען שינויים…",
  "Delivery Guard": "Delivery Guard", "Installed product": "המוצר המותקן",
  "The original FreeHand (Microsoft)": "FreeHand המקורי (Microsoft)", "This Windows build": "גרסת Windows הזו",
  "FreeHand {v}, released {d}": "FreeHand {v}, פורסמה ב-{d}",
  "No changes in the original FreeHand: this release is still based on FreeHand {v}.":
    "אין שינויים ב-FreeHand המקורי: גרסה זו עדיין מבוססת על FreeHand {v}.",
  "Nothing was recorded for this release.": "לא נרשמו שינויים לגרסה זו.",
  "The release notes are not available in this build.": "הערות הגרסה אינן זמינות בבנייה הזו.",
  "Show again on next launch": "להציג שוב בהפעלה הבאה", "Available anytime from Help → What's new.": "זמין בכל עת מעזרה ← מה חדש.",
  "Security": "אבטחה", "Added": "נוסף", "Changed": "שונה", "Fixed": "תוקן",
};

// messages that carry a version or a name: [pattern, Hebrew with $1, $2]
const PATTERNS = [
  [/^Freehand DG (\S+) is available$/, "Freehand DG $1 זמין"],
  [/^Freehand DG (\S+) is ready$/, "Freehand DG $1 מוכן"],
  [/^You're up to date on the (\S+) channel\.$/, "אתם מעודכנים בערוץ $1."],
  [/^Built from microsoft\/FreeHand (\S+) \(commit (\w+)\) with the Windows port patch\.$/,
    "נבנה מ-microsoft/FreeHand $1 (קומיט $2) עם תיקון הפורט ל-Windows."],
  [/^Built from microsoft\/FreeHand (\S+) with the Windows port patch\.$/, "נבנה מ-microsoft/FreeHand $1 עם תיקון הפורט ל-Windows."],
  [/^Repository and updates: (.+)$/, "המאגר והעדכונים: $1"],
];

// Additional native catalogs will use the same source-keyed table and ordered pattern pairs.
const migration = require("./locale-v022");
const previous = { he: { table: HE, patterns: PATTERNS }, ...require("./locale-pilot") };
const catalogs = Object.freeze({ ...Object.fromEntries(Object.entries(previous).map(([id, data]) => [id, { ...data, table: Object.assign(data.table, migration.extra[id]) }])), ...migration.new });
const catalog = (language) => {
  const id = locales.resolve(language).id;
  return Object.hasOwn(catalogs, id) ? catalogs[id] : null;
};
let current = "en";
const set = (language) => { current = locales.resolve(language).id; return current; };
const get = () => current;

function t(text, language = current) {
  const data = catalog(language);
  if (!data || typeof text !== "string") return text;
  if (Object.hasOwn(data.table, text)) return data.table[text];
  for (const [pattern, to] of data.patterns || []) {
    if (!to) continue;
    const m = text.match(pattern);
    if (m) return to.replace(/\$(\d)/g, (_, n) => locales.resolve(language).id === "ar" ? "\u2068" + m[Number(n)] + "\u2069" : m[Number(n)]);
  }
  // text with several lines or sentences: each known piece alone ("reason\nadvice", "error\n\nnote")
  if (text.includes("\n")) return text.split("\n").map((line) => (line ? t(line, language) : line)).join("\n");
  return text;
}

// The options of a dialog, in the current language: its title, message, detail and button labels.
function dialogOptions(options, language = current) {
  if (!catalog(language) || !options) return options;
  const out = { ...options };
  for (const key of ["title", "message", "detail"]) if (out[key]) out[key] = t(out[key], language);
  if (Array.isArray(out.buttons)) out.buttons = out.buttons.map((label) => t(label, language));
  return out;
}

// A menu item for an Electron role: Electron's own label if the locale has no native catalog.
const role = (name, english, language = current) => (catalog(language) ? { role: name, label: t(english, language) }
  : { role: name });

const hasCatalog = (language = current) => Boolean(catalog(language));
const nativeLocale = (language = current) => locales.resolve(hasCatalog(language) ? language : "en");
module.exports = { t, set, get, dialogOptions, role, hasCatalog, nativeLocale, HE };
// Microsoft FreeHand v0.2.1 migration: additional existing-locale strings.
Object.assign(HE, {
  "Quit Freehand, then open the disk image and drag Freehand to Applications to finish installing.": "יש לצאת מ-Freehand, לפתוח את תמונת הדיסק ולגרור את Freehand לתיקיית היישומים כדי להשלים את ההתקנה.",
  "Show in Finder": "הצגה ב-Finder",
  "Open the downloaded disk image to install.": "יש לפתוח את תמונת הדיסק שהורדה כדי להתקין.",
  "Update downloaded. Quit Freehand when idle to install it.": "העדכון הורד. יש לצאת מ-Freehand כשאין פעילות כדי להתקינו.",
  "Drafts were not saved": "הטיוטות לא נשמרו",
  "Invalid update preference": "העדפת עדכון לא תקינה",
  "Could not save update preference": "לא ניתן לשמור את העדפת העדכון"
});
