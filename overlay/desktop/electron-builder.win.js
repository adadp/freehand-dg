// UNOFFICIAL Windows x64 build of the desktop app: `npx electron-builder --config electron-builder.win.js --win`.
// Not a Microsoft build. A different appId and product name keep it apart from any future official Windows build.
// It updates from its own GitHub releases (adadp/freehand-dg), never from Microsoft's: updates.js reads
// freehandUpdateRepo below, and on Windows electron-updater only ever reads latest.yml from that repository.
// FREEHAND_WIN_VERSION sets the version (<upstream>-win.<n>, see the repository's README); builds never publish
// (`--publish never`): a separate release job uploads the installer, its .blockmap and latest.yml.
const base = require("./package.json").build;
const NAME = "Freehand (Unofficial Windows)"; // stable installer and Electron userData identity
const DISPLAY_NAME = "Freehand DG";
// Managed link names can change without changing product or installation identity.
const SHORTCUT_NAME = DISPLAY_NAME;
const OWNER = process.env.FREEHAND_WIN_OWNER || "adadp";
const REPO = process.env.FREEHAND_WIN_REPO || "freehand-dg";
const VERSION = process.env.FREEHAND_WIN_VERSION;
// what Help -> About Freehand names as the upstream build (Build-FreehandWindows.ps1 sets both)
const UPSTREAM = { tag: process.env.FREEHAND_UPSTREAM_TAG || "", commit: process.env.FREEHAND_UPSTREAM_COMMIT || "" };
if (VERSION !== undefined && !/^\d+\.\d+\.\d+-(?:[0-9A-Za-z.-]+\.)?win\.\d+$/.test(VERSION)) {
  throw new Error(`FREEHAND_WIN_VERSION must look like 0.1.3-win.1, not ${VERSION}`);
}

module.exports = {
  ...base,
  // The id stays as it was when the repository lived under saharben: installed copies are recognised by it (the update
  // keeps their data, shortcuts and uninstall entry). It is an identifier, not an address; do not change it with the owner.
  appId: "io.github.saharben.freehand-windows",
  productName: DISPLAY_NAME,
  mac: undefined,
  linux: undefined,
  // electron-builder writes app-update.yml (resources) and latest.yml (next to the installer) from this
  publish: [{ provider: "github", owner: OWNER, repo: REPO, releaseType: "release" }],
  extraMetadata: { name: "freehand-dg", productName: NAME, freehandDisplayName: DISPLAY_NAME, freehandUnofficialWindows: true, freehandUpdateRepo: `${OWNER}/${REPO}`, freehandUpdateChannel: "stable",
                   freehandUpstream: UPSTREAM,
                   // Installed apps "Publisher" (uninstall registry) and the CompanyName of the Setup, uninstaller and app
                   // executables. Upstream's package.json says Microsoft Corporation; this community build is maintained by ADADP.
                   author: { name: "ADADP AI LTD" }, ...(VERSION ? { version: VERSION } : {}) },
  // Keep the executable copyright text as it was (it followed upstream's author) instead of deriving it from author above.
  copyright: "Copyright © 2026 Microsoft Corporation",
  files: [...base.files.filter((name) => name !== "build/icon-mac.png"), "build/freehand-dg.png",
    "build/freehand-dg-tray.png", "windows/about.js", "windows/tray.js", "windows/language.js", "windows/locales.js", "windows/locale-pilot.js", "windows/locale-v022.js", "windows/manual.js",
    "windows/manual/**/*", "windows/themes.js", "windows/about/**/*", "windows/shared/**/*",
    "windows/updater.js", "windows/updatewindow.js", "windows/update/**/*",
    "windows/startup.js", "windows/profile.js", "windows/contextmenu.js", "windows/whatsnew.js", "windows/whatsnew/**/*"],
  extraResources: [{ from: "runtime/freehand", to: "freehand", filter: ["**/*"] }],
  extraFiles: [
    { from: "build/git-setup.cmd", to: "resources/git-setup.cmd" },
    { from: "../LICENSE", to: "LICENSE.txt" },
    { from: "windows/NOTICE-UNOFFICIAL.txt", to: "NOTICE-UNOFFICIAL.txt" },
    { from: "../THIRD_PARTY_NOTICES.md", to: "THIRD_PARTY_NOTICES.txt" },
    { from: "windows/manual/vendor/LICENSES.txt", to: "THIRD_PARTY_MANUAL_VIEWER.txt" },    // marked, DOMPurify, Mermaid
  ],
  directories: { output: "release-win" },
  win: {
    executableName: NAME, // stable executable, upgrade and shortcut target
    target: [{ target: "nsis", arch: ["x64"] }],
    icon: "build/freehand-dg.ico",
    artifactName: "Freehand-DG-Windows-${version}-x64-Setup.${ext}",
    // a -win.<n> version must still get latest.yml, the file the app asks for, not win.yml
    detectUpdateChannel: false,
    // no publisherName: the build is unsigned, so electron-updater skips its Authenticode check and relies on the
    // SHA-512 in latest.yml
  },
  beforePack: require("./build/shortcut-template.js").prepare,
  nsis: {
    include: "build/installer-dg.nsh",
    createDesktopShortcut: false,
    createStartMenuShortcut: false,
    oneClick: false,
    perMachine: false,
    allowToChangeInstallationDirectory: true,
    license: "windows/NOTICE-UNOFFICIAL.txt",
    shortcutName: SHORTCUT_NAME,
    uninstallDisplayName: DISPLAY_NAME,
    // Freehand DG Ribbon artwork on the Setup and uninstall wizard pages (assisted installer):
    // sidebar 164x314 and header 150x57, 24-bit uncompressed BMPs. The wizard icons already come from win.icon
    // (build/freehand-dg.ico); nsis.uninstallerIcon is deliberately not set, because it would also move the
    // Installed apps DisplayIcon from the app executable to a separate uninstallerIcon.ico.
    installerSidebar: "build/installerSidebar.bmp",
    uninstallerSidebar: "build/installerSidebar.bmp",
    installerHeader: "build/installerHeader.bmp",
    deleteAppDataOnUninstall: false,
  },
};
