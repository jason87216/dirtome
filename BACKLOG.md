# 待收集資料夾清單（Windows）

建立日期：2026-12-22（最後更新：2026-12-30）。Wave 1–10B 全部可查證快道、瀏覽器補證與實機高頻補漏（含 `Program Files`／`Program Files (x86)`／`C:\`／`AppData` 核心根目錄）項目皆已完成收錄與跨模型獨立審查（目前全庫 **1,145 條**有效 Windows 規則）；下方保留尚待無封鎖網路查證與乾淨虛擬機 E3 實測項目及後續細化追蹤清單。

> 未標記 ✅ 的路徑與來源方向都是**選題假設，尚未查證**。收錄時依 [WORKFLOW.md](WORKFLOW.md) 逐欄查證，查無實證的欄位填 `unknown`。部分項目位於現有總目錄規則底下（如 `{RoamingAppData}/Microsoft`），目的是補上更精確的子資料夾說明。

## 記號

| 記號 | 意思 |
|---|---|
| `{LocalAppData}` 等 | Windows 已知資料夾變數，只能放在路徑開頭 |
| `{SystemDrive}` | 系統碟根目錄（通常是 C 槽） |
| `**/` | 任意深度，只能放開頭；需搭配 `parent_contains` 或 `self_contains` 降低誤判 |
| `*` | 單一層或名稱中的部分字串 |
| P0／P1／P2 | 影響大且常見／常見但影響較小／特定族群或低頻 |

**`{SystemDrive}` 決議**：已完成納入 v1 契約（[CONTRACT.md](CONTRACT.md)）與驗證器支援，並通過測試。

## 1. Windows 系統與系統碟根目錄（12）

| # | P | 路徑樣式 | 項目 | 一手查證方向 |
|---|---|---|---|---|
| 1 | ✅ | `{SystemDrive}/Windows.old` | 升級前的舊系統（`windows.windows-old`） | 已收錄（E1 複核通過） |
| 2 | ✅ | `{Windows}/WinSxS` | 元件存放區（`windows.winsxs`） | 已收錄（E1 複核通過） |
| 3 | ✅ | `{Windows}/SoftwareDistribution` | Windows Update 下載區（`windows.software-distribution`） | 已收錄（E1 複核通過） |
| 4 | ✅ | `{SystemDrive}/$Recycle.Bin` | 資源回收筒（`windows.recycle-bin`） | 已收錄（E1 複核通過） |
| 5 | ✅ | `{SystemDrive}/System Volume Information` | 還原點與磁碟中繼資料（`windows.system-volume-information`） | 已收錄（E1 複核通過） |
| 6 | ✅／P1 | `{SystemDrive}/$WinREAgent`（✅ `windows.winre-agent`，保守 ⚪ 待乾淨 VM 補證）、`$WINDOWS.~BT`（✅）；`{SystemDrive}/$Windows.~WS`（待乾淨 VM） | 升級與修復環境暫存 | `$WinREAgent` 已收錄單機觀察 ⚪；`$Windows.~WS` 續待乾淨 VM E3 實測 |
| 7 | ✅ | `{SystemDrive}/Recovery` | 修復環境自訂資料夾（`windows.recovery`） | 已收錄（E1 複核通過） |
| 8 | ✅ | `{SystemDrive}/PerfLogs` | 效能記錄（`windows.perflogs`） | 已收錄（E1 複核通過） |
| 9 | ✅ | `{Windows}/Temp` | 系統暫存（`windows.temp`） | 已收錄（E1 複核通過） |
| 10 | ✅ | `{Windows}/Prefetch` | 啟動預先讀取資料（`windows.prefetch`，保守為 ⚪） | 已收錄（複核後保守標 ⚪；現代行為待補充） |
| 11 | ✅ | `{Windows}/Logs` | 系統記錄含 CBS（`windows.logs`） | 已收錄（E1 複核通過） |
| 12 | ✅ | `{Windows}/Fonts` | 系統字型（`windows.fonts`） | 已收錄（E1 複核通過） |
| 12a | ✅ | `{ProgramData}/Microsoft/Windows Defender` | Microsoft Defender 防毒資料（`windows.defender-data`） | 已收錄（E1 複核通過） |

## 2. 系統使用者資料與 AppData（8）

| # | P | 路徑樣式 | 項目 | 一手查證方向 |
|---|---|---|---|---|
| 13 | ✅ | `{RoamingAppData}/Microsoft/Windows/Start Menu` | 開始功能表捷徑（`windows.start-menu`） | 已收錄（E1 複核通過） |
| 14 | ✅ | `{RoamingAppData}/Microsoft/Windows/Recent` | 最近使用項目（`windows.recent-items`） | 已收錄（E1 複核通過） |
| 15 | ✅ | `{LocalAppData}/Microsoft/Windows/Explorer` | 縮圖與圖示快取（`windows.explorer-thumbnail-icon-cache`，保守 ⚪） | 已收錄（單機唯讀觀察 ＋ Microsoft 縮圖文件，續待乾淨 VM E3 補證） |
| 16 | ✅ | `{LocalAppData}/Microsoft/Windows/INetCache` | 系統網路快取（`windows.inetcache`） | 已收錄（E1 複核通過） |
| 17 | ✅ | `{RoamingAppData}/Microsoft/Signatures` | Outlook 簽名檔（`microsoft-outlook.signatures`） | 已收錄（E1 複核通過） |
| 18 | ✅ | `{LocalAppData}/Microsoft/Outlook` | Outlook 離線資料檔 OST（`microsoft-outlook.local-data`） | 已收錄（E1 複核通過） |
| 19 | ✅ | `{Documents}/Outlook Files` | Outlook 個人資料檔 PST（`microsoft-outlook.pst-files`） | 已收錄（E1 複核通過） |
| 20 | ✅ | `{RoamingAppData}/Microsoft/Templates` | Office 範本（`microsoft-office.templates`） | 已收錄（E1 複核通過） |

## 3. 瀏覽器與通訊協作（10）

| # | P | 路徑樣式 | 項目 | 一手查證方向 |
|---|---|---|---|---|
| 21 | ✅ | `{LocalAppData}/Google/Chrome/User Data/*/Service Worker` | 網站離線資料（`google-chrome.service-worker`） | 已收錄（E2+E1 複核通過） |
| 22 | ✅ | `{LocalAppData}/Google/Chrome/User Data/*/IndexedDB` | 網站本機資料庫（`google-chrome.indexed-db`） | 已收錄（E2+E1 複核通過） |
| 23 | ✅ | `{LocalAppData}/Google/Chrome/User Data/*/Extensions` | 已安裝擴充功能（`google-chrome.extensions`） | 已收錄（E2 複核通過） |
| 24 | ✅ | `{LocalAppData}/Vivaldi` | Vivaldi 使用者資料（`vivaldi.user-data`） | 已收錄（E1 複核通過） |
| 25 | ✅ | `{RoamingAppData}/Opera Software` | Opera 使用者資料（`opera.user-data`） | 已收錄（E2+E1 複核通過） |
| 26 | ✅ | `{LocalAppData}/Packages/MSTeams_*` | 新版 Microsoft Teams（`microsoft-teams.package-data`） | 已收錄（E1 複核通過） |
| 27 | ✅ | `{RoamingAppData}/Zoom` | Zoom 程式與設定（`zoom.desktop-data`） | 已收錄（E1 複核通過） |
| 28 | ✅ | `{Documents}/Zoom` | Zoom 本機會議錄影（`zoom.local-recordings`） | 已收錄（E1 複核通過） |
| 29 | P1 | `{Documents}/xwechat_files` | 新版微信資料 | 騰訊官方說明或乾淨環境實測（E3） |
| 30 | ✅ | `{RoamingAppData}/Thunderbird` | 郵件設定檔（`mozilla-thunderbird.profiles`） | 已收錄（E1 複核通過） |

## 4. 開發工具與套件管理（12）

| # | P | 路徑樣式 | 項目 | 一手查證方向 |
|---|---|---|---|---|
| 31 | ✅ | `{LocalAppData}/wsl`（`microsoft.wsl-data`；套件版 `*Ubuntu*` 待續補） | WSL 發行版虛擬磁碟 | 已收錄（E1 複核通過） |
| 32 | ✅ | `{LocalAppData}/Android/Sdk` | Android SDK（`android.sdk`） | 已收錄（E1 複核通過） |
| 33 | ✅ | `{UserProfile}/.android` | 模擬器與偵錯金鑰（`android.dot-android`） | 已收錄（E1 複核通過） |
| 34 | ✅ | `{UserProfile}/.m2` | Maven 本機庫與設定（`java.maven-m2`） | 已收錄（E1 複核通過） |
| 35 | ✅ | `{UserProfile}/go` | Go 工作區與模組快取（`go.workspace`） | 已收錄（E1 複核通過） |
| 36 | ✅ | `{LocalAppData}/go-build` | Go 建置快取（`go.build-cache`） | 已收錄（E1+E2 複核通過） |
| 37 | ✅ | `{LocalAppData}/Yarn` | Yarn 快取與全域資料含 Berry（`nodejs.yarn-classic`） | 已收錄（E2+E1 複核通過） |
| 38 | ✅ | `{UserProfile}/miniconda3`、`{UserProfile}/anaconda3` | Conda 安裝與環境（`conda.miniconda3`、`conda.anaconda3`） | 已收錄（E1 複核通過） |
| 39 | ✅ | `**/venv`（需 `pyvenv.cfg`） | 非點開頭的虛擬環境（`python.venv-plain`） | 已收錄（E1 複核通過） |
| 40 | ✅ | `**/target`（父層含 `Cargo.toml`） | Rust 建置輸出（`rust.cargo-target`） | 已收錄（E1 複核通過） |
| 41 | ✅ | `**/.next`（父層含 `package.json`、自身含 `BUILD_ID`） | Next.js 建置輸出（`nextjs.build-output`） | 已收錄（E1 複核通過） |
| 42 | ✅ | `{ProgramData}/chocolatey` | Chocolatey 套件管理器（`chocolatey.installation`） | 已收錄（E1 複核通過） |

## 5. AI 工具與模型（7）

| # | P | 路徑樣式 | 項目 | 一手查證方向 |
|---|---|---|---|---|
| 43 | ✅ | `{UserProfile}/.ollama` | Ollama 模型與金鑰（`ai.ollama-home`） | 已收錄（E1+E2 複核通過） |
| 44 | ✅ | `{UserProfile}/.lmstudio` | LM Studio 模型、對話與設定（`ai.lmstudio-home`） | 已收錄（E1 複核通過） |
| 45 | ✅ | `{UserProfile}/.cache/huggingface` | Hugging Face 快取與權杖（`ai.huggingface-cache`） | 已收錄（E1 複核通過） |
| 46 | ✅ | `{UserProfile}/.cache/torch` | PyTorch 模型與信任清單（`ai.pytorch-cache`） | 已收錄（E1+E2 複核通過） |
| 47 | ✅ | `{RoamingAppData}/Cursor` | Cursor 使用者資料（`cursor.user-data`） | 已收錄（E1 複核通過） |
| 48 | ✅ | `{UserProfile}/.cursor` | Cursor 外掛、技能與設定（`cursor.home`） | 已收錄（E1 複核通過） |
| 49 | ✅ | `{UserProfile}/.gemini` | Gemini CLI／Antigravity 資料（`google.gemini-cli`） | 已收錄（E2+E1 複核通過） |

## 6. 遊戲與繪圖（8）

| # | P | 路徑樣式 | 項目 | 一手查證方向 |
|---|---|---|---|---|
| 50 | ✅ | `**/steamapps/common` | 其他磁碟的 Steam 遊戲庫（`steam.library-common`） | 已收錄（E1 複核通過） |
| 51 | P1 | `**/steamapps/shadercache` | Steam 著色器快取 | **需 E3 Windows 乾淨環境實測**（缺乏 Valve 官方 Windows E1 頁面） |
| 52 | ✅ | `{Documents}/My Games` | 遊戲存檔與設定（`games.my-games`） | 已收錄（E1 複核通過） |
| 53 | ✅ | `{RoamingAppData}/.minecraft` | Minecraft 世界與設定（`minecraft.java-data`） | 已收錄（E1 複核通過） |
| 54 | ✅ | `{ProgramData}/Battle.net` | Battle.net 資料（`blizzard.battlenet-data`） | 已收錄（E1 複核通過） |
| 55 | ✅ | `{ProgramFiles}/EA Games`（`ea.games`；`EA Desktop` 待續補） | EA 遊戲安裝目錄 | 已收錄（E1 複核通過） |
| 56 | ✅ | `{ProgramFilesX86}/Ubisoft/Ubisoft Game Launcher` | Ubisoft Connect（`ubisoft.connect`） | 已收錄（E1 複核通過） |
| 57 | ✅／P1 | `{SystemDrive}/AMD`（✅ `amd.installer-extraction`，保守 ⚪）；`{SystemDrive}/NVIDIA`（待乾淨 VM） | 顯示卡驅動解壓暫存 | `C:\AMD` 已以 AMD HIP SDK E1 收錄；`C:\NVIDIA` 缺一手文件續待 E3 實測 |

## 7. 雲端同步、生產力與創作（7）

| # | P | 路徑樣式 | 項目 | 一手查證方向 |
|---|---|---|---|---|
| 58 | ✅ | `{UserProfile}/Dropbox` | Dropbox 同步資料夾（`dropbox.sync-folder`） | 已收錄（E1 複核通過） |
| 59 | ✅ | `{UserProfile}/iCloud Drive`、`{UserProfile}/Pictures/iCloud Photos` | iCloud 同步資料夾（`apple.icloud-drive`、`apple.icloud-photos`） | 已收錄（E1 複核通過；無空格 `iCloudDrive` 實體路徑待 E3 實測） |
| 60 | ✅ | `{RoamingAppData}/Apple Computer/MobileSync/Backup`、`{UserProfile}/Apple/MobileSync/Backup` | iPhone／iPad 本機備份（`apple.mobile-device-backup`） | 已收錄（E1 複核通過） |
| 61 | ✅ | `{RoamingAppData}/obs-studio` | OBS 場景與設定（`obs.studio-config`） | 已收錄（E1+E2 複核通過） |
| 62 | P1 | `{LocalAppData}/CapCut` | CapCut 草稿與快取 | CapCut 說明或 E3 實測 |
| 63 | ✅ | `{RoamingAppData}/Blender Foundation` | Blender 設定與附加元件（`blender.config`） | 已收錄（E1 複核通過） |
| 64 | ✅ | `{Documents}/Adobe` | Adobe 專案與預設集（`adobe.documents`） | 已收錄（E1 複核通過） |

## 批次執行紀錄

- **Batch 1（2026-12-22，已完成 ✅）**：原計畫試跑 10 條，實際擴大完成 **28 條**（全數通過 E1/E2 查證、Claude ↔ Codex 獨立複核、契約測試案例補齊與 `revision 2` 打包；`steam.shadercache` 因缺 Valve 官方 Windows E1 頁面退回待 E3 實測）。
- **Batch 2（2026-12-22，已完成 ✅）**：完成 **34 條**（含最終 3 條 E1/E2 尾項 `windows.recent-items`、`windows.inetcache`、`google.gemini-cli`；跳過缺乏一手依據的 `Windows\Explorer` 縮圖快取改列 E3 實測），補齊 71 條新契約正反例、建立 GitHub Actions CI 並完成 `revision 3` 打包，全庫達 **147 條**。
- **早期規則品質翻修與 CI 整併（2026-12-23，已完成 ✅）**：翻修全 5 份 YAML 共 **68 條**早期規則（收緊 8 條過度寬鬆綠燈、升級 9 條含個人設定／憑證／主程式規則為 🔴、修正 OneDrive 路徑、替換數十個首頁／轉址／不對題來源），整併重複 CI 工作流並鎖定 `uv.lock`，完成 `revision 4` 打包（連同新增的 3 條 `windows.users-*` 規則，全庫 **150 條**）。
- **Wave 2 擴充（2026-12-23，已完成 ✅）**：以 4 組 Claude Opus 5.6 分區平行查證撰寫並由 2 組獨立複核代理交叉複核全部 113 個來源網址與三欄事實，共新增 **44 條**有效規則（覆蓋 40 項候選中之 36 項，含多路徑拆分；另修訂 11 條複核建議，零未實證綠燈），補齊 **95 條**契約測試正反例與 `subtree` 繼承案例（累計 **257 條** `match_cases`），完成 `revision 5` 打包，全庫達 **194 條**。剩餘缺官方明文路徑之項目（`#79` WhatsApp、`#95` `{RoamingAppData}/VMware`、`#99` Riot Games、`#102` `{ProgramData}/Razer`、`#104` MSI Afterburner）轉列待 E3／人工核對；`#98`（`.npm`/`.yarn`）經一手來源確認非 Windows 預設且已有既有規則涵蓋，不收錄。
- **Wave 3 擴大搜索與 Wave 3A 提速版擴充（2026-12-23，已完成 ✅）**：以雙組研究員合法盤點並排重 **214 項**全新候選（`fast` 快道 185 項預配官方 Repo／文件起點、`slow` 慢道 29 項）；建立 [scripts/check_sources.py](scripts/check_sources.py) 自動化來源速檢並拆分為多檔結構（新增 `utilities.yaml`、`office_notes.yaml`、`security_net.yaml`、`creative.yaml`、`dev_infra.yaml`）。以 6 組 Claude Opus 5.6 平行撰寫 Wave 3A（90 項快道，命中 89 項，僅 `Azure Storage Explorer` 轉待 E3），經腳本即時網址速檢與 2 組風險分級獨立複核並套用 17 項修訂（含 `docker.desktop-program-data` 補 Hyper-V 虛擬硬碟 `subtree`、`sandboxie` 拆為 `sandbox-root` ＋ `RegHive` 錨點 `subtree`、`drawio`/`zerotier`/`bitwarden`/`IDM` 收緊 🔴，唯一新增 🟢 `mpv.cache` 與 🟡 `rufus.downloaded-files` 均經原始碼核實通過），共新增 **110 條**有效規則、補齊 **247 條**契約測試（累計 **504 條** `match_cases`），完成 `revision 6` 打包，全庫達 **304 條**。
- **Wave 3B 提速版擴充（2026-12-23，已完成 ✅）**：以 6 組 Claude Opus 5.6 平行撰寫剩餘 95 項快道候選（`browsers_mail` 9、`editors_terminals` 20、`languages_pkg` 24、`databases` 12、`git_api` 11、`ai_ml` 19），**95/95 項全數命中**並拆出 **123 條**新規則（新增 `dev_editors.yaml`、`dev_languages.yaml`、`dev_databases.yaml`、`dev_git_api.yaml`、`dev_ai.yaml` 並擴充 `browsers.yaml`）。經 [scripts/check_sources.py](scripts/check_sources.py) 速檢與 2 組風險分級獨立複核套用 19 項修訂（`paddlex.cache` 因 `predict_input/` 收緊為 ⚪、`android-studio.system` 因 `LocalHistory` 升 🔴、`msys2.installation` 升 `subtree`、`sublime-text.data` 替換社群來源、`python.pipx` 補 `pipx/pipx` 雙層路徑、其餘 8 條新增 🟢 與 1 條 🟡 經原始碼核實成立，並移除 `browsers.yaml` 2 個舊 404 連結），補齊契約測試並完成 `revision 7` 打包，全庫達 **427 條**。
- **Wave 4A 提速版擴充（2026-12-24，已完成 ✅）**：提前以雙組 Gemini 擴大盤點並排重 **166 項**全新 Wave 4 候選（164 項快道實測 HTTP 200）；以 4 組 Claude Opus 5.6 平行撰寫 Wave 4A（84 項：`utilities_hw` 25、`office_notes_read` 20、`creative_audio` 21、`comms_browsers` 18），共新增 **103 條**有效規則（新建 `comms_browsers.yaml` 並擴充 `utilities.yaml`、`office_notes.yaml`、`creative.yaml`；僅 Filen 主目錄、Duplicacy 使用者路徑等局部項目轉待 E3）。473 個不重複來源網址 100% 即時存活，經 2 組風險分級獨立複核套用 5 項修訂（`delta-chat.desktop-state` 因 `persist:webxdc` 收緊為 🔴、`kopia.local-cache` 收緊 `user_data: unknown`、`glazewm.user-data` 移除共用 `.glzr` 上層、`thorium-reader.library` 與 `jabref.app-data` 補齊關鍵資料說明；全部 8 條新增 🟢 與 11 條 `subtree` 均經原始碼核實通過），補齊契約測試並完成 `revision 8` 打包，全庫達 **530 條**。
- **Wave 4B 提速版擴充（2026-12-24，已完成 ✅）**：以 4 組 Claude Opus 5.6 平行撰寫剩餘 80 項快道候選（`dev_tools_term` 20、`dev_lang_build` 22、`dev_cloud_sec` 20、`gamedev_emu` 18），命中 78 項（RPCS3、Flycast 經原始碼確認 Windows 預設放程式旁而剔除），共新增 **95 條**有效規則（擴充 `dev_editors.yaml`、`dev_languages.yaml`、`dev_infra.yaml`、`gaming_media.yaml`）。經 [scripts/check_sources.py](scripts/check_sources.py) 速檢與 2 組風險分級獨立複核套用 9 項修訂（`pixi.rattler-cache` 因 `detached-environments` 收緊為 ⚪、`pre-commit.store` 因未提交修改 patch 備份收緊為 🔴、`julia.depot` 補 Juliaup 主程式風險、`dosbox-staging.config` 補音色檔／ROM 與安裝矛盾、`nmap.zenmap-config` 補 `zenmap.db`、`zaproxy.home` 補 `sessions`、`firebase.cli-cache` 補獨立版 `tools`、`godot.editor-cache` 消歧義、`bazel.output-user-root` 補白話術語；其餘 3 條新增 🟢 與 3 條 `subtree` 全數核實通過），補齊契約測試並完成 `revision 9` 打包，全庫達 **625 條**。
- **Wave 5 AI／開發／文書／安全工具擴充（2026-12-24，已完成 ✅）**：依既有分類搜尋候選，新增 **94 條**有效規則（`dev_ai.yaml` 24、新檔 `dev_ai_apps.yaml` 23、新檔 `dev_web_dotnet.yaml` 25、`office_notes.yaml` 11、`security_net.yaml` 11；🔴 67｜🟡 3｜🟢 12｜⚪ 12）。2 組獨立複核結果為 69 PASS、25 FIX，全部處理完畢（`lyx.user-data` 改為收窄至 `lyx2.*`），其中 5 條因混放使用者資料升級為 🔴（`insightface.home`、`llama-index.cache`、`selenium.manager-cache`、`powershell.core-local-data`、`nx.user-data`）。Codex 最終審查後再收斂 4 條：`angular.build-cache` 因來源只涵蓋 `.angular/cache` 由 🟢 改 ⚪、`nx.task-cache` 移除無法辨識的 `**/.nx/cache`、`nx.workspace-folder` 補 `nx.json` 條件、`lyx.user-data` 收窄。新增 210 條契約案例並完成 `revision 11` 本機打包，全庫達 **719 條**。
- **Wave 6 系統深層／硬體周邊／DAW 與 3D／嵌入式與遊戲生態擴充（2026-12-28，已完成 ✅）**：以雙組研究員盤點排重 **125 項**全新候選（`fast` 113、`slow` 12），分 6A（4 檔 52 項）與 6B（5 檔 61 項）平行撰寫，共新增 **127 條**有效規則（新檔 `hardware_sys.yaml` 16、`creative_audio.yaml` 16、`dev_embedded_sci.yaml` 16，並擴充 `system.yaml` 15、`security_net.yaml` 14、`gaming_media.yaml` 14、`apps.yaml` 13、`creative.yaml` 13、`dev_editors.yaml` 10；🔴 101｜🟡 3｜🟢 3｜⚪ 20）。經 4 組獨立複核與 1 組 **Codex 跨模型終審**處理全部發現：`windows.cryptnet-url-cache` 由 🟢 收緊為 ⚪、`0ad.cache` 與 `0ad.local-data` 因暫存存檔與舊版重播升為 🔴、`microsoft-power-bi.desktop-data` 與 `komorebi.local-data` 由 ⚪ 升級為 🔴、`windows.disc-burning-staging` 收窄為內層 `Burn/Burn` `subtree`、`eartrumpet.package-data` 改精確套件家族名、`houdini.user-preferences` 與 `zbrush.public-data` 收窄萬用字元、`steelseries.program-data` 移除易混淆子路徑，並補齊 `ida.user-directory`、`moonrepo.proto-home`、`wabbajack.local-data`、`digikam.local-data` 等關鍵細節。已補齊 **309 條**契約測試案例（累計 **1,737 條** `match_cases`）並完成 `revision 12` 本機打包，全庫達 **846 條**；另將 12 項 `slow`（Logitech Options+、Citrix Workspace、AnyDesk、Cisco Secure Client、KeePass 2.x、Unreal Engine DDC、Unity、Autodesk Fusion、EA App、Rockstar Games、Riot Games、MATLAB）與查證無一手依據之路徑（RetroArch、`{LocalAppData}/DisplayCAL`、`{LocalAppData}/GnuCash`、`{RoamingAppData}/waveterm`）轉列待 E3。
- **Wave 7 跨模型（Claude 撰寫 → Codex 獨立審查）全面擴充（2026-12-28–29，已完成 ✅）**：以雙組研究員盤點排重 **146 項**全新候選（整合後 `fast` 134、`slow` 10），並追加 Wave 7C（跨工具 `.agents` 與主流 AI／IDE 專案隱藏設定夾 10 條），分 7A（4 檔 69 項：`system.yaml` 18、新檔 `media_players.yaml` 20、`utilities.yaml` 21、`security_net.yaml` 18）、7B（4 檔 65 項：`dev_infra.yaml` 16、`dev_languages.yaml` 22、`creative_audio.yaml` 16、`gaming_media.yaml` 18）與 7C（`dev_ai_apps.yaml` 6、`dev_editors.yaml` 4）平行撰寫，共新增 **159 條**有效規則，**正式突破千條門檻達 `1,005` 條**（🔴 810｜🟡 27｜🟢 52｜⚪ 116）。全面導入 **Codex (`gpt-6.3-astra`) 跨模型獨立審查**（5 組分區深審全數 159 條），套用 49 項發現修正：包含 `czkawka.local-cache`、`pytest.project-cache` 由 🟢 收緊為 ⚪、`vlang.build-cache` 因 `vpm.log` 由 🟢 收緊為 🟡、`nodejs.yarn-berry-global` 因 PnP 執行依賴由 🟡 升為 🔴、`windows.account-pictures` 與 `musicbrainz-picard.plugins` 由 ⚪ 升為 🔴、`surge-xt.factory-library` 與 `erlang.rebar3-cache` 依原始碼證據調整為 ⚪、`moonlight.cache`／`nuitka.cache`／`ente-auth.user-data`／`vfox.user-home`／`tmodloader.user-data` 收窄過寬或未實作路徑、`actual-budget.local-budgets`／`wesnoth.user-data`／`agent-skills.project` 補 `self_contains` 結構標記、`clementine.local-data` 補中層路徑、`tuxguitar.user-config` 對齊 `{UserProfile}/AppData/Roaming/tuxguitar`、`cursor.project-config` 移除 E4 論壇來源改採官方 `cursor.com/changelog` 與 `docs.grok.com`；其餘新增 🟢（`mpc-hc.shader-cache`、`moonlight.cache`、`ruff.project-cache`、`trivy.cache`、`dlang.dub-build-cache`、`pyinstaller.cache`、`mypy.project-cache`）與 4 條新 `subtree`（`windows.offline-files-cache`、`windows.windowsapps`、`windows.pictures-special-folders`、`86box.virtual-machines`）全數經原始碼或官方文件核實通過。已補齊 Wave 7 契約測試案例（新增 383 條、累計 **2,120 條** `match_cases`，並依使用者確認更新 2 條早期 `.cursor`/`.gemini` 專案層舊反例預期）並完成 `revision 13` 本機打包；另將 10 項 `slow`（AnyDesk、FileZilla Server、KeePass 2.x、foobar2000、TeamSpeak 3、REAPER、Burp Suite、Factorio、RimWorld、Stardew Valley）與查無實作依據之路徑（`{RoamingAppData}/Luanti`、`tModLoader-1.4.4`、WaveLab 403 說明頁）轉列待 E3／後續追蹤。
- **Wave 8 真機高頻補漏 ＋ BACKLOG 閉源硬骨頭全面收網（2026-12-29，已完成 ✅）**：先以唯讀 `validator scan` 體檢 1,005 條規則在真機上的未命中熱區（抓出 12 組高頻系統／AI／工具通用缺口），再連同本清單積累之 33 項閉源／`slow` 項目（合計 45 項）進行雙組分流、瀏覽器實讀補證與跨模型撰寫／審查（Claude Opus 5.6 撰寫 → 3 組 Codex `gpt-6.3-astra` 獨立深審），共新增 **45 條**有效規則（`system.yaml` 10、`security_net.yaml` 9、`gaming_media.yaml` 7、`dev_ai_apps.yaml` 6、`hardware_sys.yaml` 4、`dev.yaml` 2、`comms_browsers.yaml` 2、`apps.yaml` 1、`media_players.yaml` 1、`dev_embedded_sci.yaml` 1、`creative.yaml` 1、`creative_audio.yaml` 1），全庫達 **`1,050` 條**（🔴 831｜🟡 27｜🟢 53｜⚪ 139）並建立首批 15 份零個資觀察紀錄（`evidence/<rule-id>.md`）。重點成果：(1) **補齊 33 條具一手官方來源（E1/E2）規則**（涵蓋 WhatsApp MSIX 精確 PFN、Unity ×4 含經核實成立之 🟢 `unity.upm-cache`、Factorio、Stardew Valley、foobar2000 v2、KeePass 2.x、FileZilla Server、Citrix Workspace ×2、VMware Tools、Azure Storage Explorer、WinSCP 舊版個人安裝、F-Secure/WithSecure ×2、Logitech Options+ 與 Logi 外掛服務、AMD `C:\AMD`、TeamSpeak 3 快取、`USOShared`、`claude-cli-nodejs`、`github-copilot.cli-local-app` 經 VS Code 原始碼升級為 🔴、`t3-code.startup-task` 與 `tightvnc.program-data` 均補齊官方原始碼，以及透過瀏覽器補證收錄之 **MATLAB**、**Cisco Secure Client**、**Cisco AnyConnect**、**Autodesk Roaming**、**REAPER**、**Razer ProgramData**）；(2) **補齊 12 條系統／AI 單機唯讀觀察 ⚪ 識別規則**（`USOPrivate`、`ProgramData/Packages`、`OneDrive` ×2、`Microsoft Help`、`regid.1991-06.com.microsoft`、`ProgramData/SoftwareDistribution`、`$WinREAgent`、`Windows/Explorer` 縮圖快取、`ProgramData/Claude`、`Antigravity` ×2，均附無個資 `evidence/*.md` 並誠實標記非乾淨 VM、未達正式 E3）；(3) **結案不收錄（1 項）**：RetroArch（官方原始碼 `1ac64460` 證實 Windows 預設讀寫程式目錄，不建立 `{RoamingAppData}/RetroArch`）；(4) **剩餘 14 項確切阻礙（含 Autodesk Local，保留待乾淨 VM E3）**：WeChat 4.x（`xwechat_files`）、CapCut（缺官方路徑頁）、`{SystemDrive}/NVIDIA`、`{SystemDrive}/$Windows.~WS`、Burp Suite（缺 Windows 路徑頁）、MSI Afterburner（官方無明文路徑頁）、RimWorld（僅論壇頁設 Cloudflare 驗證頁）、AnyDesk／`{LocalAppData}/Autodesk`／Unreal Engine DDC／Steam `shadercache`／Riot Games／EA App／Rockstar Games（本機網路層遭 `ERR_CONNECTION_RESET` 或 `ERR_SSL_PROTOCOL_ERROR` 阻斷）。已補齊 **96 條**契約測試案例（累計 **2,216 條** `match_cases`）並完成 `revision 14` 本機打包。

- **Wave 8B 穩定名稱 AI 輔助與系統夾補齊（2026-12-29，已完成 ✅）**：從真機未命中清單挑出 6 個名稱固定、具跨機器識別價值的資料夾，經 Claude Opus 5.6 查證撰寫與 Codex `gpt-6.3-astra` 跨模型獨立審查，新增 **6 條**有效規則（`dev_ai_apps.yaml` 5 條：`google-antigravity.cli-program` 🔴、`google-antigravity.install-staging` ⚪、`claude.desktop-local-data` 🔴、`google.gemini-local-data` ⚪、`google.gemini-roaming-data` ⚪；`system.yaml` 1 條：`windows.application-history` ⚪），另增 4 份無個資 `evidence/*.md` 與 12 條契約測試案例（累計 **2,228 條** `match_cases`），全庫達 **`1,056` 條**（🔴 833｜🟡 27｜🟢 53｜⚪ 143）。
- **Wave 9 Steam 熱門遊戲首批補齊（2026-12-30，已完成 ✅）**：針對米哈遊與 Steam 熱門遊戲執行雙組官方來源偵察，確認本機公司網路防火牆於 TLS SNI 層封鎖多數遊戲商支援站（詳見下方「待無封鎖網路補證之熱門遊戲清單」），先將 9 款官方一手頁實測 HTTP 200 的 Steam 熱門遊戲由 Claude Opus 5.6 撰寫並經 Codex `gpt-6.3-astra` 跨模型獨立審查，新增 **11 條**有效規則於 `gaming_media.yaml`（`hollow-knight.user-data` 🔴、`hollow-knight-silksong.user-data` 🔴、`valheim.user-data` 🔴、`project-zomboid.user-data` 🔴、`helldivers-2.user-data` 🔴、`baldurs-gate-3.user-data` 🔴、`beamng-drive.user-data` 🔴、`beamng-drive.legacy-user-data` 🔴、`farming-simulator.user-data` ⚪、`assetto-corsa-evo.user-data` 🔴、`assetto-corsa-evo.legacy-user-data` 🔴）；同步補齊 **26 條**契約測試案例（累計 **2,254 條** `match_cases`），全庫達 **`1,067` 條**（🔴 843｜🟡 27｜🟢 53｜⚪ 144）。
- **Wave 10 Program Files／系統碟根目錄／LocalAppDataLow 覆蓋補齊（2026-12-30，已完成 ✅）**：針對全機十區覆蓋率掃描發現的 `Program Files`（原 8.7%）、`Program Files (x86)`（原 4.2%）、`LocalAppDataLow`（原 0%）與 `C:\` 根目錄盲區，以 3 組 Claude Opus 5.6 平行查證撰寫並由 2 組 **Codex (`gpt-6.3-astra`) 跨模型獨立審查**全數 69 條規則與 6 份零個資觀察紀錄，套用全部 33 項複核修訂，共新增 **69 條**有效規則（覆蓋 **99** 條具體路徑；🔴 61｜⚪ 8：`system.yaml` 20 條、新檔 `program_files_dev_sys.yaml` 27 條、新檔 `program_files_apps_media.yaml` 22 條）與 **6 份**零個資 `evidence/*.md`（累計 **25 份**）；僅 WinRAR 安裝夾因官方無明文預設安裝路徑而略過。已補齊 **170 條**契約測試案例（含全數 99 路徑正例、69 反例與 2 組父子共存驗證，累計 **2,424 條** `match_cases`）並完成 `revision 10`（含雙語中文別名包）本機打包，全庫達 **`1,136` 條**（🔴 904｜🟡 27｜🟢 53｜⚪ 152）。
- **Wave 10B `AppData` 三子目錄與 Windows 核心根目錄規則補齊（2026-12-30，已完成 ✅）**：補齊 `AppData` 下 `Local`、`LocalLow`、`Roaming` 三個核心資料夾（原無規則說明）及 5 個明列硬保護系統根目錄（`Windows`、`Program Files`、`Program Files (x86)`、`ProgramData`、`UserProfile`）與預設設定檔上層 `Users` 共 **9 條** E1 規則於 `system.yaml`（經 Codex `gpt-6.3-astra` 跨模型獨立審查並完成事實收斂、Unity `persistentDataPath` 補證與雙語修訂），同步將 [CONTRACT.md](CONTRACT.md) 硬保護根清單對齊 Python／C# 雙端實作，並預期細化子目錄未命中時的最近父層提示（`parent_hint`）。新增 18 條契約測試案例（累計 **2,442 條** `match_cases`），全庫達 **`1,145` 條**（🔴 913｜🟡 27｜🟢 53｜⚪ 152）。
- **Android Phase 0 ＋ Wave A1 AOSP 標準儲存空間規則啟動（2026-12-30，已完成 ✅）**：完成 Android v1 契約（`{InternalStorage}` 變數與 Android 硬保護根）、驗證器分平台變數與路徑隔離、多平台打包（`rules.android.{zh-TW,en}.v1.json.gz` 與 Windows 規則包及中文別名包併入統一 `manifest.json`、CI 同步驗證發布）與 12 筆 Android 常見目錄中文別名（別名總數達 **678 筆**）。由 Claude Opus 5.6 撰寫首批 `rules/android/system.yaml` **24 條** AOSP 標準目錄規則並經 Codex `gpt-6.3-astra` 跨模型獨立審查（確認 `android.media-thumbnails` 維持 🟢、將涵蓋 `.transforms/synthetic` 的 `android.media-transforms` 收緊為 ⚪、補齊 CI 錯誤碼保護與 `CONDITION_UNREADABLE` fail-closed 案例，並驗證與現有 `dirtome-desktop` 完全相容）；建立跨語言測試集 `tests/fixtures/android-v1-cases.json`（57 條 `match_cases`＋48 條真值表＋2 條 `fail_closed_cases`），Android 庫計 **24 條**（🔴 20｜🟡 0｜🟢 1｜⚪ 3）。
- **Android Wave A2 主流 App、工具、閱讀與模擬器大擴充（2026-12-30，已完成 ✅）**：以 4 組 Claude Opus 5.6 平行查證 92 項候選，新建 `comms_social.yaml`（22 條）、`media_reading.yaml`（38 條）、`tools_sync_security.yaml`（25 條）、`games_emulators.yaml`（37 條），合計新增 **122 條**有效 Android 規則，全數通過 **2 組 Codex (`gpt-6.3-astra`) 跨模型獨立審查**並套用全部 14 項修訂（確認 `owncloud-android.thumbnail-cache`、`melonds-android.cache` 維持 🟢 與 `seedvault.backup-repository` 維持 🔴 `subtree`；將 `android.duckduckgo-data` 升為 🔴；將 `supertuxkart-android.assets`、`winlator-android.exported-logs`、`minecraft-bedrock-android.shared-data` 收斂為 ⚪；將 `openrct2-android` 拆出選用 `rct1` ⚪；移除過寬的 `Music/Recordings`；將 `system.yaml` 的 `android.app-external-cache` 改為 `stop_descend: false` 以便遞迴掃描到達具體子快取）。同步補齊 **361 條**契約測試（含 `seedvault` `subtree` 繼承測試，累計 **418 條** Android `match_cases`，146／146 條 100% 覆蓋），**Android 規則總數達 `146` 條**（🔴 120｜🟡 0｜🟢 3｜⚪ 23；328 個不重複來源網址）。尚未收錄之高頻 Android 項目（WhatsApp、WhatsApp Business、WeChat、Discord、Instagram、Snapseed、Spotify、YouTube、Minecraft `Android/data`、Terraria、Open Camera 等因官方頁封鎖或無公開路徑明文者）留待乾淨 Android 實測（E3）或無封鎖網路補證。
- **Android Wave A3 筆記閱讀、影音創作、系統網路與進階模擬器大擴充（2026-12-30，已完成 ✅）**：以 4 組 Claude Opus 5.6 平行查證 96 項開源與官方文件候選，新建 `productivity_notes.yaml`（78 條）、`media_creation.yaml`（37 條）、`dev_sys_net.yaml`（32 條）、`games_emu_extra.yaml`（47 條），合計新增 **194 條**有效 Android 規則（統一採 `android.<app>.<purpose>` 命名，0 重複、0 遮蔽），全數通過 **2 組 Codex (`gpt-6.3-astra`) 跨模型獨立審查**並套用全部 11 項修訂（確認 `android.libretorrent.temp`、`android.neo-store.download-cache`、`android.neo-store.repository-index` 3 條 🟢 與 `android.aurora-store.legacy-downloads`、`android.rethink-dns.blocklist-downloads`、`android.mgit.shared-diffs` 3 條 🟡 及 `android.acode.editor-cache` 🔴 全數成立；將 `android.libretube.{downloads,app-data}` 統一對齊離線下載 ⚪ 標準；將 `android.vanilla-music.playlists` 顯示名稱改為通用「播放清單資料夾」；將 `rustdesk.recordings`／`pcapdroid.captures`／`rethink-dns.captures` 之 `recovery: impossible` 收斂為 `unknown`；明確標註 SSimco Cemu 實驗版與封存 SRB2-Mobile 移植範圍並補齊 2 條原始碼引用）。同步補齊 **506 條** Android 契約測試（累計 **924 條** `match_cases`，340／340 條 100% 覆蓋），**Android 規則總數達 `340` 條**（🔴 266｜🟡 3｜🟢 6｜⚪ 65；雙平台合計 **1,485 條**有效規則）。
- **Android ID 統一與 Wave A4 原廠大廠、GIS 地圖、華語閱讀與工具引擎大擴充（2026-12-30，已完成 ✅）**：將先前 Wave A2 的 84 條 Android 規則（`comms_social` 22、`tools_sync_security` 25、`games_emulators` 37）全數統一為 `android.<app>.<purpose>` 並於 `tests/test_android.py` 鎖定回歸護欄；同時以 4 組 Claude Opus 5.6 平行查證 94 項全新候選，新建 `oem_vendors.yaml`（34 條：Samsung、Xiaomi MIUI ×12、DJI ×11、Insta360、Nikon、Fujifilm、MEGA ×4、LineageOS Dialer）、`health_maps_lifestyle.yaml`（55 條：CoMaps、BRouter、c:geo、AAT、Gadgetbridge、My Expenses、GnuCash、ATAK、QField、ODK Collect、Vespucci、XCSoar 等）、`audio_manga_social_extra.yaml`（64 條：Legado 閱讀 3.0、EhViewer ×11、PixEz、Venera、LNReader、Shosetsu、TachiyomiJ2K、Yokai、Bilimiao、PiliPlus、SimpMusic、Metrolist、Kreate、Fedilab、Pachli 等）、`dev_proxy_games_extra.yaml`（42 條：OpenKeychain、UserLAnd、NekoBox、Hiddify、TorrServe、LÖVE、ClassiCube、GemRB、DroidFish、osu!droid 等），合計新增 **195 條**有效 Android 規則，全數通過 **2 組 Codex (`gpt-6.3-astra`) 跨模型獨立審查**並套用全部 12 項修訂（確認 `ehviewer.temp`、`gemrb.engine-files`、`gemrb.game-cache` 3 條 🟢 與 `cgeo.routing-tiles`、`aat.elevation-data`、`my-expenses.ocr-language-data`、`droidfish.tablebases` 4 條 🟡 全數成立；收窄 `insta360.gallery-originals` 為 `files/Insta360*/galleryOriginal`；通用化 `Voice Recorder`/`Screen recordings`/`Bluetooth`/`Call recordings`/`Restored` 顯示名稱並移除無來源敘述）。同步補齊 **487 條**契約測試（含 `Insta360Cache` 反例，累計 **1,411 條** Android `match_cases`，535／535 條 100% 覆蓋），**Android 規則突破五百大關達 `535` 條**（🔴 400｜🟡 7｜🟢 9｜⚪ 119；1,197 個不重複來源網址；**雙平台合計 `1,680` 條**有效規則）。

### 待無封鎖網路或乾淨 VM 補證之熱門遊戲（Wave 9 偵察留檔）

> 以下項目的精準官方支援頁已透過偵察定位，惟目前工作機網路防火牆於 TLS SNI 階段回傳 `TLSV1_ALERT_ACCESS_DENIED`（或站方 Cloudflare 驗證／無公開客戶端路徑），改待非受限網路開啟核閱原文或乾淨 VM E3 實測後補錄：
> - **米哈遊（HoYoverse／miHoYo）**：HoYoPlay（`{RoamingAppData}/Cognosphere/HYP`）、原神（`{LocalAppDataLow}/miHoYo/Genshin Impact`）、崩壞：星穹鐵道（`{LocalAppDataLow}/Cognosphere/Star Rail`、`{Temp}/Cognosphere/Star Rail`）、絕區零（`{LocalAppDataLow}/miHoYo/ZenlessZoneZero`）、崩壞3rd（`{LocalAppDataLow}/miHoYo/Honkai Impact 3`）— `support.hoyoverse.com`、`hoyolab.com`、`*.mihoyo.com` 全遭 TLS 封鎖。
> - **Steam 熱門 3A／獨立（TLS 封鎖）**：Cyberpunk 2077（`{SavedGames}/CD Projekt Red/Cyberpunk 2077`、`{LocalAppData}/CD Projekt Red/Cyberpunk 2077`）、The Witcher 3（`{Documents}/The Witcher 3`）、Elden Ring（`{RoamingAppData}/EldenRing`）、Black Myth: Wukong（`{LocalAppData}/b1`）、Hades／Hades II（`{Documents}/Saved Games/Hades`、`{SavedGames}/Hades II`）、Satisfactory（`{LocalAppData}/FactoryGame`）、Klei 遊戲 DST／ONI（`{Documents}/Klei`）、VRChat（`{LocalAppDataLow}/VRChat/VRChat`）、Cities: Skylines 1/2（`{LocalAppData}/Colossal Order/Cities_Skylines`、`{LocalAppDataLow}/Colossal Order/Cities Skylines II`）、Paradox 大戰略（`{Documents}/Paradox Interactive`）、Bethesda 遊戲 Skyrim SE／Fallout 4／Starfield（`{Documents}/My Games/...`、`{LocalAppData}/...`）、Civilization VI／VII（`{Documents}/My Games/Sid Meier's Civilization VI` 等）、ETS2／ATS（`{Documents}/Euro Truck Simulator 2`、`{Documents}/American Truck Simulator`）、Path of Exile（`{Documents}/My Games/Path of Exile`）、Warframe（`{LocalAppData}/Warframe`）、Apex Legends（`{SavedGames}/Respawn/Apex`）、Destiny 2（`{RoamingAppData}/Bungie/DestinyPC`）、Subnautica（`{LocalAppDataLow}/Unknown Worlds/Subnautica`）。
> - **需乾淨 VM E3 或站方恢復**：Palworld（`{LocalAppData}/Pal`，官方文件僅記載專用伺服器）、Balatro（`{RoamingAppData}/Balatro`，官方無 Windows 路徑文）、Lethal Company（無官方支援站）、No Man's Sky（`{RoamingAppData}/HelloGames/NMS`，報錯表單遇 Cloudflare 驗證頁）、Assetto Corsa／ACC（論壇 500 錯）。
> - **確認已由既有 Steam 規則涵蓋（免另建規則）**：Monster Hunter: World／Rise（Steam 內與雲端）、CS2／Dota 2／TF2（`steam.userdata` 與 `steam.library-common`）、Deep Rock Galactic（`steam.library-common`）。

---

## Wave 2：第二輪高頻 Windows 清單（40 項，E1/E2 可查證項已收錄）

> 以下為第二輪 40 項查證與收錄狀態（共新增 **44 條**規則）；未標記 ✅ 之剩餘項目轉列 E3 乾淨環境實測或結案不收錄。

### W2-1. 常用工具與系統輔助（7）

| # | P | 路徑樣式 | 項目 | 一手查證結果 |
|---|---|---|---|---|
| 65 | ✅ | `{LocalAppData}/Microsoft/PowerToys` | Microsoft PowerToys 設定與自訂內容（`microsoft-powertoys.user-data`） | 已收錄（E1+E2 複核通過） |
| 66 | ✅ | `{RoamingAppData}/Everything`、`{LocalAppData}/Everything` | voidtools Everything 設定紀錄與索引（`voidtools-everything.user-settings`、`voidtools-everything.index`） | 已收錄（E1 複核通過，拆為兩條） |
| 67 | ✅ | `{Documents}/ShareX` | ShareX 截圖與設定（`sharex.personal-folder`） | 已收錄（E2 複核通過） |
| 68 | ✅ | `{RoamingAppData}/WinRAR` | WinRAR 個人設定資料夾（`rarlab-winrar.user-config`，保守 ⚪） | 已收錄（E1 複核通過；主題路徑待 E3） |
| 69 | ✅ | `{RoamingAppData}/FileZilla` | FileZilla 站台與設定（`filezilla-client.settings`） | 已收錄（E1 複核通過） |
| 70 | ✅ | `{RoamingAppData}/WinSCP`、`…/WinSCP/Extensions`、`{LocalAppData}/WinSCP` | WinSCP 擴充功能與舊版個人安裝（`winscp.user-extensions`、`winscp.per-user-install`） | 已全數收錄（E1+E2 複核通過；舊版個人安裝目錄於 Wave 8 補齊） |
| 71 | ✅ | `{RoamingAppData}/Microsoft/Windows/SendTo` | 右鍵「傳送到」選單項目（`windows.send-to`，保守 ⚪） | 已收錄（E1 複核通過） |

### W2-2. 辦公、筆記與閱讀（6）

| # | P | 路徑樣式 | 項目 | 一手查證結果 |
|---|---|---|---|---|
| 72 | ✅ | `{RoamingAppData}/LibreOffice`、`…/LibreOffice/*/user` | LibreOffice 使用者設定檔（`libreoffice.user-profile`） | 已收錄（E1 複核通過） |
| 73 | ✅ | `{RoamingAppData}/Anki2` | Anki 記憶卡與學習資料（`anki.user-data`，`subtree`） | 已收錄（E1+E2 複核通過） |
| 74 | ✅ | `{UserProfile}/Calibre Library`、`{RoamingAppData}/calibre`、`{LocalAppData}/calibre-cache` | Calibre 書庫、設定與快取（`calibre.library`、`calibre.config`、`calibre.cache`） | 已收錄（E1+E2 複核通過，拆為三條） |
| 75 | ✅ | `{UserProfile}/.logseq` | Logseq 全域設定與外掛（`logseq.app-config`） | 已收錄（E2 複核通過） |
| 76 | ✅ | `{LocalAppData}/SumatraPDF` | SumatraPDF 程式與閱讀紀錄（`sumatrapdf.program-and-settings`） | 已收錄（E1 複核通過） |
| 77 | ✅ | `{RoamingAppData}/Foxit Software` | Foxit PDF 軟體個人資料（`foxit.pdf-user-data`） | 已收錄（E1 複核通過；Editor 進階路徑待 E3） |

### W2-3. 通訊、遠端與雲端同步（6）

| # | P | 路徑樣式 | 項目 | 一手查證結果 |
|---|---|---|---|---|
| 78 | ✅ | `{RoamingAppData}/Signal` | Signal 電腦版訊息與設定（`signal.desktop-data`） | 已收錄（E2 複核通過） |
| 79 | ✅ | `{LocalAppData}/Packages/5319275A.WhatsAppDesktop_cv1g1gvanyjgm` | WhatsApp Windows 套件資料（`whatsapp.package-data`，保守 ⚪） | 已收錄（Microsoft Store 官方商品頁精確 PFN ＋ MSIX 文件，Wave 8 複核通過） |
| 80 | ✅ | `{LocalAppData}/SynologyDrive` | Synology Drive 用戶端本機資料（`synology-drive.client-data`，保守 ⚪） | 已收錄（E1 複核通過；`log` 以外行為待 E3） |
| 81 | ✅ | `{LocalAppData}/MEGAsync`、`{LocalAppData}/Mega Limited/MEGAsync` | MEGA 程式本體與帳號同步設定（`mega.desktop-program`、`mega.desktop-data`） | 已收錄（E2 複核通過，拆為兩條） |
| 82 | ✅ | `{RoamingAppData}/Nextcloud` | Nextcloud 電腦版設定（`nextcloud.desktop-config`） | 已收錄（E1+E2 複核通過，複核收緊為 🔴） |
| 83 | ✅ | `{ProgramData}/Tailscale`、`{LocalAppData}/Tailscale` | Tailscale 裝置狀態與使用者本機資料（`tailscale.node-state`、`tailscale.user-local-data`，保守 ⚪） | 已收錄（E1+E2 複核通過） |

### W2-4. 影音、圖像與創作（7）

| # | P | 路徑樣式 | 項目 | 一手查證結果 |
|---|---|---|---|---|
| 84 | ✅ | `{RoamingAppData}/Blackmagic Design` | DaVinci Resolve 與 Fusion 使用者資料（`davinci.resolve-user-data`） | 已收錄（E1 複核通過） |
| 85 | ✅ | `{RoamingAppData}/GIMP` | GIMP 個人設定、筆刷與外掛（`gimp.config`） | 已收錄（E1+E2 複核通過） |
| 86 | ✅ | `{RoamingAppData}/audacity` | Audacity 設定、巨集與外掛（`audacity.app-data`） | 已收錄（E1 複核通過） |
| 87 | ✅ | `{RoamingAppData}/krita` | Krita 筆刷與繪圖資源（`krita.resources`） | 已收錄（E1 複核通過） |
| 88 | ✅ | `{RoamingAppData}/inkscape` | Inkscape 設定、範本與擴充功能（`inkscape.user-config`） | 已收錄（E1 複核通過） |
| 89 | ✅ | `{RoamingAppData}/HandBrake` | HandBrake 轉檔預設集、設定與紀錄（`handbrake.app-data`） | 已收錄（E1+E2 複核通過） |
| 90 | ✅ | `{RoamingAppData}/vlc` | VLC 播放器設定、媒體庫與封面圖（`vlc.app-data`） | 已收錄（E1+E2 複核通過） |

### W2-5. 開發、雲端憑證與虛擬化（8）

| # | P | 路徑樣式 | 項目 | 一手查證結果 |
|---|---|---|---|---|
| 91 | ✅ | `{UserProfile}/.aws` | AWS CLI 設定與登入憑證（`aws.cli-home`） | 已收錄（E1 複核通過） |
| 92 | ✅ | `{UserProfile}/.kube` | Kubernetes 叢集連線設定（`kubernetes.kube-home`） | 已收錄（E1+E2 複核通過） |
| 93 | ✅ | `{UserProfile}/.azure` | Azure CLI 設定與登入資料（`azure.cli-home`） | 已收錄（E1+E2 複核通過） |
| 94 | ✅ | `{UserProfile}/.VirtualBox`、`{UserProfile}/VirtualBox VMs` | VirtualBox 全域設定與虛擬機磁碟（`virtualbox.global-config`、`virtualbox.machines`） | 已收錄（E1 複核通過，拆為兩條） |
| 95 | ✅ | `{Documents}/Virtual Machines`、`{RoamingAppData}/VMware` | VMware Workstation 虛擬機與工具設定（`vmware.workstation-machines`、`vmware.user-tools-config`） | 已全數收錄（Broadcom TechDocs E1 複核通過；`RoamingAppData/VMware` 於 Wave 8 補齊） |
| 96 | ✅ | `{RoamingAppData}/DBeaverData` | DBeaver 資料庫連線與工作區（`dbeaver.data`） | 已收錄（E1+E2 複核通過） |
| 97 | ✅ | `{RoamingAppData}/Postman`、`{LocalAppData}/Postman` | Postman 本機資料（`postman.data`） | 已收錄（E1 複核通過） |
| 98 | ⏹️ | `{UserProfile}/.npm`、`{UserProfile}/.yarn` | 非 Windows 預設套件快取路徑 | **結案不收錄**（一手來源確認 Windows 預設為 `{LocalAppData}/npm-cache` 與 `{LocalAppData}/Yarn`，既有規則已涵蓋） |

### W2-6. 遊戲平台與硬體周邊（6）

| # | P | 路徑樣式 | 項目 | 一手查證結果 |
|---|---|---|---|---|
| 99 | P1 | `{SystemDrive}/Riot Games`、`{LocalAppData}/Riot Games` | Riot Client 與遊戲檔案／設定 | **需 E3 實測或人工核對**（Riot 支援站連線受限無法讀取原文） |
| 100 | ✅ | `{LocalAppData}/GOG.com`、`{ProgramData}/GOG.com` | GOG Galaxy 使用者與共用資料（`gog.galaxy-local-data`、`gog.galaxy-program-data`，保守 ⚪） | 已收錄（E2 複核通過） |
| 101 | ✅ | `{LocalAppData}/LGHUB`、`{ProgramData}/LGHUB` | Logitech G HUB 個人設定與共用資料（`logitech.ghub-settings`、`logitech.ghub-program-data`；`{RoamingAppData}/LGHUB` 可列後續候選） | 已收錄（E1 複核通過） |
| 102 | ✅ | `{LocalAppData}/Razer`、`{ProgramData}/Razer` | Razer 軟體個人與共用資料（`razer.local-data`、`razer.program-data`，保守 ⚪） | 已全數收錄（E2 跨模型複核通過；`ProgramData/Razer` 於 Wave 8 補齊） |
| 103 | ✅ | `{ProgramData}/ASUS` | ASUS 軟體共用資料（`asus.program-data`，保守 ⚪） | 已收錄（E1 複核通過；目前僅證實 GPU Tweak II） |
| 104 | P2 | `{ProgramFilesX86}/MSI Afterburner` | MSI Afterburner 超頻設定檔（Profiles） | **需 E3 乾淨環境實測**（官方頁 403 且無官方明文路徑） |

## 架構與既有規則待複核

- ✅ **紅燈 `subtree` 祖先與萬用規則優先序已解決**。依[契約第 3 節第 5 點](CONTRACT.md)，最近的紅燈 `subtree` 祖先優先於子層非紅燈直接匹配，子層直接紅燈仍保留。（未來考量：目前 `subtree` 規則皆無條件，停用或條件不可讀祖先依契約不繼承；若日後新增帶條件 `subtree` 規則或需讓未知鍵停用 `subtree` 向下傳遞 ⚪，再另行評估。）
- ✅ **`generic.user-dot-cache`、`nodejs.pnpm-store`、`jetbrains.cache`、`python.uv-root` 與多數弱來源已於 2026-12-23 翻修完成**。
- **後續細化項目**：
  - `nodejs.pnpm-store`：目前涵蓋 `PNPM_HOME` 與純 `pnpm-store` 兩路徑（保守標 🔴），後續可拆出純 `pnpm-store` 規則（🟡）。
  - `windows.local-system-misc`：六個系統子路徑缺乏逐一完整一手依據，建議後續拆分逐條查證。
  - `windows.users-defaultuser0`：現行來源為通用 OOBE 文件，尚未找到直接提及 `defaultuser0` 之微軟一手文件，需決定補 E3 實測或改保守為 ⚪。
  - `line.desktop-data`、`wechat.files`、`spotify.data`、`steam.htmlcache`：尚缺官方明文路徑頁，可於 E3 實測批次補證。
  - `nx.task-cache`：專案內的 `.nx/cache`（舊版 Nx 或自訂位置）因契約只能檢查直接父層、無法確認上上層的 `nx.json`，暫不收錄。
