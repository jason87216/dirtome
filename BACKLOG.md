# 待收集資料夾清單（Windows）

建立日期：2026-12-22（最後更新：2026-12-22）。首批 **28 條**高價值規則已完成一手查證、跨模型獨立複核與契約測試入庫（目前全庫 **113 條**）；下列清單已以 ✅ 標記已收錄項目，其餘仍待查證。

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
| 6 | P1 | `{SystemDrive}/$WinREAgent`、`{SystemDrive}/$Windows.~WS`（✅ `$WINDOWS.~BT` 已收錄為 `windows.upgrade-working-folder`） | 升級與修復環境暫存 | Microsoft Learn（Windows 安裝、WinRE）或 E3 實測 |
| 7 | P1 | `{SystemDrive}/Recovery` | 修復環境 | Microsoft Learn（WinRE） |
| 8 | P1 | `{SystemDrive}/PerfLogs` | 效能記錄 | Microsoft Learn（效能監視器） |
| 9 | P1 | `{Windows}/Temp` | 系統暫存 | Microsoft Learn（暫存路徑） |
| 10 | ✅ | `{Windows}/Prefetch` | 啟動預先讀取資料（`windows.prefetch`，保守為 ⚪） | 已收錄（複核後保守標 ⚪；現代行為待補充） |
| 11 | P1 | `{Windows}/Logs` | 系統記錄（含 CBS） | Microsoft Learn（服務記錄檔） |
| 12 | P1 | `{Windows}/Fonts` | 系統字型 | Microsoft Learn（字型安裝） |
| 12a | ✅ | `{ProgramData}/Microsoft/Windows Defender` | Microsoft Defender 防毒資料（`windows.defender-data`） | 已收錄（E1 複核通過） |

## 2. 系統使用者資料與 AppData（8）

| # | P | 路徑樣式 | 項目 | 一手查證方向 |
|---|---|---|---|---|
| 13 | P0 | `{RoamingAppData}/Microsoft/Windows/Start Menu` | 開始功能表捷徑 | Microsoft Learn（已知資料夾） |
| 14 | P1 | `{RoamingAppData}/Microsoft/Windows/Recent` | 最近使用項目 | Microsoft Learn（已知資料夾） |
| 15 | P1 | `{LocalAppData}/Microsoft/Windows/Explorer` | 縮圖與圖示快取 | Microsoft Learn（縮圖快取） |
| 16 | P1 | `{LocalAppData}/Microsoft/Windows/INetCache` | 系統網路快取 | Microsoft Learn（WinINet） |
| 17 | P0 | `{RoamingAppData}/Microsoft/Signatures` | Outlook 簽名檔 | Microsoft 支援頁（Outlook） |
| 18 | ✅ | `{LocalAppData}/Microsoft/Outlook` | Outlook 離線資料檔 OST（`microsoft-outlook.local-data`） | 已收錄（E1 複核通過） |
| 19 | ✅ | `{Documents}/Outlook Files` | Outlook 個人資料檔 PST（`microsoft-outlook.pst-files`） | 已收錄（E1 複核通過） |
| 20 | P1 | `{RoamingAppData}/Microsoft/Templates` | Office 範本 | Microsoft 支援頁（Office 範本） |

## 3. 瀏覽器與通訊協作（10）

| # | P | 路徑樣式 | 項目 | 一手查證方向 |
|---|---|---|---|---|
| 21 | P0 | `{LocalAppData}/Google/Chrome/User Data/*/Service Worker` | 網站離線資料 | Chromium 原始碼（commit permalink） |
| 22 | P0 | `{LocalAppData}/Google/Chrome/User Data/*/IndexedDB` | 網站本機資料庫 | Chromium 原始碼 |
| 23 | P1 | `{LocalAppData}/Google/Chrome/User Data/*/Extensions` | 已安裝擴充功能 | Chromium 原始碼與文件 |
| 24 | P1 | `{LocalAppData}/Vivaldi` | Vivaldi 使用者資料 | Vivaldi 官方說明 |
| 25 | P1 | `{RoamingAppData}/Opera Software` | Opera 使用者資料 | Opera 官方說明 |
| 26 | P0 | `{LocalAppData}/Packages/MSTeams_*` | 新版 Microsoft Teams | Microsoft Learn（Teams） |
| 27 | P0 | `{RoamingAppData}/Zoom` | Zoom 程式與設定 | Zoom 支援中心 |
| 28 | P0 | `{Documents}/Zoom` | Zoom 本機會議錄影 | Zoom 支援中心（本機錄影） |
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
| 36 | P1 | `{LocalAppData}/go-build` | Go 建置快取（已確認 Go 官方原始碼路徑） | Go 官方文件與原始碼（`src/cmd/go/internal/cache/default.go`） |
| 37 | P1 | `{LocalAppData}/Yarn` | Yarn 快取與全域資料 | Yarn 官方文件與原始碼 |
| 38 | P0 | `{UserProfile}/miniconda3`、`{UserProfile}/anaconda3` | Conda 安裝與環境 | Conda 官方文件 |
| 39 | ✅ | `**/venv`（需 `pyvenv.cfg`） | 非點開頭的虛擬環境（`python.venv-plain`） | 已收錄（E1 複核通過） |
| 40 | ✅ | `**/target`（父層含 `Cargo.toml`） | Rust 建置輸出（`rust.cargo-target`） | 已收錄（E1 複核通過） |
| 41 | P2 | `**/.next`（父層含 `package.json`） | Next.js 建置輸出 | Next.js 文件 |
| 42 | P1 | `{ProgramData}/chocolatey` | Chocolatey 套件管理器 | Chocolatey 文件 |

## 5. AI 工具與模型（7）

| # | P | 路徑樣式 | 項目 | 一手查證方向 |
|---|---|---|---|---|
| 43 | ✅ | `{UserProfile}/.ollama` | Ollama 模型與金鑰（`ai.ollama-home`） | 已收錄（E1+E2 複核通過） |
| 44 | P0 | `{UserProfile}/.lmstudio` | LM Studio 模型與設定 | LM Studio 官方文件 |
| 45 | ✅ | `{UserProfile}/.cache/huggingface` | Hugging Face 快取與權杖（`ai.huggingface-cache`） | 已收錄（E1 複核通過） |
| 46 | P1 | `{UserProfile}/.cache/torch` | PyTorch 下載模型 | PyTorch 文件 |
| 47 | P1 | `{RoamingAppData}/Cursor` | Cursor 使用者資料 | Cursor 官方文件 |
| 48 | P1 | `{UserProfile}/.cursor` | Cursor 擴充與設定 | Cursor 官方文件 |
| 49 | P2 | `{UserProfile}/.gemini` | Gemini CLI／Antigravity 資料 | 官方文件與開源原始碼 |

## 6. 遊戲與繪圖（8）

| # | P | 路徑樣式 | 項目 | 一手查證方向 |
|---|---|---|---|---|
| 50 | ✅ | `**/steamapps/common` | 其他磁碟的 Steam 遊戲庫（`steam.library-common`） | 已收錄（E1 複核通過） |
| 51 | P1 | `**/steamapps/shadercache` | Steam 著色器快取 | **需 E3 Windows 乾淨環境實測**（缺乏 Valve 官方 Windows E1 頁面） |
| 52 | P0 | `{Documents}/My Games` | 遊戲存檔與設定 | 各遊戲官方支援頁或實測 |
| 53 | ✅ | `{RoamingAppData}/.minecraft` | Minecraft 世界與設定（`minecraft.java-data`） | 已收錄（E1 複核通過） |
| 54 | P1 | `{ProgramData}/Battle.net` | Battle.net 資料 | Blizzard 支援頁 |
| 55 | P2 | `{ProgramFiles}/EA Games`、`{ProgramData}/EA Desktop` | EA 遊戲與啟動器 | EA Help |
| 56 | P2 | `{ProgramFilesX86}/Ubisoft/Ubisoft Game Launcher` | Ubisoft Connect | Ubisoft 支援頁 |
| 57 | P1 | `{SystemDrive}/NVIDIA`、`{SystemDrive}/AMD` | 顯示卡驅動解壓暫存 | NVIDIA／AMD 支援頁或實測 |

## 7. 雲端同步、生產力與創作（7）

| # | P | 路徑樣式 | 項目 | 一手查證方向 |
|---|---|---|---|---|
| 58 | ✅ | `{UserProfile}/Dropbox` | Dropbox 同步資料夾（`dropbox.sync-folder`） | 已收錄（E1 複核通過） |
| 59 | ✅ | `{UserProfile}/iCloud Drive`、`{UserProfile}/Pictures/iCloud Photos` | iCloud 同步資料夾（`apple.icloud-drive`、`apple.icloud-photos`） | 已收錄（E1 複核通過；無空格 `iCloudDrive` 實體路徑待 E3 實測） |
| 60 | ✅ | `{RoamingAppData}/Apple Computer/MobileSync/Backup`、`{UserProfile}/Apple/MobileSync/Backup` | iPhone／iPad 本機備份（`apple.mobile-device-backup`） | 已收錄（E1 複核通過） |
| 61 | ✅ | `{RoamingAppData}/obs-studio` | OBS 場景與設定（`obs.studio-config`） | 已收錄（E1+E2 複核通過） |
| 62 | P1 | `{LocalAppData}/CapCut` | CapCut 草稿與快取 | CapCut 說明或 E3 實測 |
| 63 | ✅ | `{RoamingAppData}/Blender Foundation` | Blender 設定與附加元件（`blender.config`） | 已收錄（E1 複核通過） |
| 64 | P2 | `{Documents}/Adobe` | Adobe 專案與預設集 | Adobe Help Center |

## 批次執行紀錄

- **Batch 1（2026-12-22，已完成 ✅）**：原計畫試跑 10 條，實際擴大完成 **28 條**（全數通過 E1/E2 查證、Claude ↔ Codex 獨立複核、契約測試案例補齊與 `revision 2` 打包；`steam.shadercache` 因缺 Valve 官方 Windows E1 頁面退回待 E3 實測）。

## 架構與既有規則待複核

- ✅ **紅燈 `subtree` 祖先與萬用規則優先序已解決**。依[契約第 3 節第 5 點](CONTRACT.md)，最近的紅燈 `subtree` 祖先優先於子層非紅燈直接匹配，子層直接紅燈仍保留。（未來考量：目前 11 條 `subtree` 規則皆無條件，停用或條件不可讀祖先依契約不繼承；若日後新增帶條件 `subtree` 規則或需讓未知鍵停用 `subtree` 向下傳遞 ⚪，再另行評估。）
- `generic.user-dot-cache`：子目錄 `huggingface` 已被證實含登入權杖（`user_data: true`），父層 `user_data: false` 需複核。
- `nodejs.pnpm-store`：`{LocalAppData}/pnpm` 可能也是 pnpm 全域工具的位置，`recovery` 與名稱需查證。
- `jetbrains.cache`：系統目錄已確認含 Local History，`user_data: false` 需複核。
- `python.uv-root`：`{RoamingAppData}/uv` 與 `{LocalAppData}/uv` 的實際內容需分開查證。
- 多條既有規則 `sources` 只指到首頁、支援中心入口或不相干頁面（如 `wechat.files`、`nvidia.*`、`amd.*`、`microsoft-edge.user-data`、`generic.user-dot-*`），需換成能支持事實的頁面。
