# DirTome 知識庫輸出介面契約（v1）

本文件定義獨立資料夾知識庫 `dirtome` 的唯一資料輸出格式，供所有相容客戶端（首個應用為檔案與資料夾備註軟體 `dirtome-desktop` Windows 版，以及 Android 端或第三方工具）讀取。任何客戶端只要遵守本契約並通過對應平台的跨語言案例集（`tests/fixtures/<platform>-v1-cases.json`），即可與本資料庫完全解耦。

---

## 1. 編譯產物位置與檔名

由 `python -m validator build --revision <N>` 產出至 `dist/`：

- `dist/manifest.json`
- `dist/rules.windows.zh-TW.v1.json.gz`
- `dist/rules.windows.en.v1.json.gz`
- `dist/rules.android.zh-TW.v1.json.gz`（當 `rules/android/` 存在時自動產出，可用 `--no-android` 略過）
- `dist/rules.android.en.v1.json.gz`
- `dist/aliases.zh-TW.v1.json.gz`（純中文顯示別名對照包，繁體中文；`aliases/` 存在且安裝 OpenCC 時自動產出，可用 `--aliases-dir aliases` 強制產出或 `--no-aliases` 略過；僅安裝 `PyYAML` 的降級環境未指定 `--aliases-dir` 時僅產出規則包）
- `dist/aliases.zh-CN.v1.json.gz`（純中文顯示別名對照包，由 `zh-TW` 經 OpenCC `tw2sp`＋術語表自動編譯）

---

## 2. `manifest.json` 格式（單軌道 v1）

```json
{
  "manifest_schema": 1,
  "schema": 1,
  "revision": 1,
  "min_app_version": "0.1.0",
  "published_at": "2026-12-22T03:20:00Z",
  "artifacts": [
    {
      "platform": "windows",
      "locale": "zh-TW",
      "file": "rules.windows.zh-TW.v1.json.gz",
      "gzip_bytes": 12345,
      "raw_bytes": 67890,
      "sha256": "<64-char lowercase hex of .json.gz>"
    }
  ]
}
```

- 線上更新（公開版啟用）另附 `manifest.json.sig`，對 `manifest.json` 原始位元組驗 Ed25519 簽章後再驗證 `revision`、`gzip_bytes`、`sha256` 與限量解壓（`raw_bytes`，硬上限壓縮 8 MiB／解壓 64 MiB）。

---

## 3. 規則包 JSON 格式（`.json.gz` 解壓後 UTF-8 JSON）

```json
{
  "schema": 1,
  "revision": 1,
  "platform": "windows",
  "locale": "zh-TW",
  "rules": [
    {
      "id": "google-chrome.http-cache",
      "applies_to": "self",
      "match": {
        "paths": ["{LocalAppData}/Google/Chrome/User Data/*/Cache"],
        "exclude_paths": [],
        "parent_contains": ["Preferences"],
        "self_contains": []
      },
      "stop_descend": true,
      "facts": {
        "required_by": "none",
        "user_data": "false",
        "recovery": "automatic"
      },
      "text": {
        "name": "Chrome 網頁快取",
        "purpose": "...",
        "if_deleted": "...",
        "advice": "...",
        "locale": "zh-TW"
      },
      "sources": ["https://..."],
      "content_hash": "<64-char sha256>"
    }
  ]
}
```

### 強型別客戶端（C# / Kotlin）必守規格
1. **刻意不含 `light` 欄位**：燈號由客戶端 `DeriveLight(Facts)` 依 48 組真值表即時推導。
2. **`facts` 三欄皆為字串枚舉**（避免 JSON 混用布林與字串）：
   - `required_by`: `"system" | "program" | "none" | "unknown"`
   - `user_data`: `"true" | "false" | "unknown"`
   - `recovery`: `"automatic" | "manual" | "impossible" | "unknown"`
3. **逐條 Fail-Closed 反序列化**：
   - `rules` 陣列須先以 `JsonElement` 逐條解析，不可因單條壞規則讓整庫載入失敗。
   - `match`、`facts` 或規則頂層出現未知鍵或未知枚舉值時，只要 `match.paths` 仍可解析，該條轉為「停用規則」，以 **⚪ (`FAIL_CLOSED_RULE`)** 參與同層裁決；若連 `paths` 都無法解析，整包更新拒收。
   - `text` 物件出現未知鍵可忽略。
4. **同層裁決優先序**：`🔴 (4) > ⚪ (3) > 🟡 (2) > 🟢 (1)`。
   - 權限不足無法讀取 `parent_contains` / `self_contains` 時，該條以 **⚪ (`CONDITION_UNREADABLE`)** 參與裁決。
   - 同燈號時主說明取「有錨點優於 `**/` → 固定段數多 → 萬用字元少 → `id` 序數（Ordinal／UTF-8 code point，如 C# `StringComparer.Ordinal`）字典序」。
5. **完整評估順序與父子關係**：
   - 單一路徑的評估順序固定為：**路徑正規化 → 本層為 ReparsePoint（⚪ `REPARSE_SKIPPED`）→ 硬保護根（🔴 `HARD_PROTECTED`，含磁碟根、`{Windows}`、`{UserProfile}`、`{ProgramFiles}`、`{ProgramFilesX86}`、`{ProgramData}` 及其祖先目錄；`{LocalAppData}`、`{LocalAppDataLow}`、`{RoamingAppData}` 則透過規則層標為 🔴 並建議客戶端於刪除防護層另行阻擋）→ 本層直接 🔴 → 最近紅燈 `subtree` 祖先（🔴 `INHERITED_RED_SUBTREE`）→ 本層直接 ⚪／🟡／🟢 → ⚪ `NO_RULE`（可附父層提示）**。
   - 預設不繼承父層燈號；只有正常啟用且推導為 🔴 的 `applies_to == "subtree"` 規則能讓子孫路徑繼承 🔴。
   - 本層依第 4 點裁決後若直接命中 🔴，保留本層的主規則與原因碼（`inherited_from` 為 `null`）。
   - 本層無直接匹配，或直接匹配結果為 🟢、🟡、⚪ 時，從父層向上尋找**最近一層**命中 🔴 `subtree` 規則的祖先。同層有多條符合的規則時，僅在這些 🔴 `subtree` 規則間依第 4 點的特異度排序。
   - 找到時，該祖先規則優先於本層所有非 🔴 直接匹配，作為主規則回傳 🔴（`INHERITED_RED_SUBTREE`），`inherited_from` 為該規則的 `id`。找不到時保留本層裁決結果，無直接匹配則回傳 ⚪（`NO_RULE`），可附父層提示。
   - 邊界語義：停用規則（`FAIL_CLOSED_RULE`）與條件不可讀（`CONDITION_UNREADABLE`）的祖先**不向下繼承**；祖先評估只對祖先路徑本身執行規則與 `exclude_paths` 比對（不對子孫重複檢查祖先的 `exclude_paths`），無條件的紅燈 `subtree` 祖先即使本身為 ReparsePoint 或雲端佔位，子孫仍繼承 🔴。
   - 診斷欄位如 `all_matched_rule_ids`、`conflicts` 屬實作端選配欄位，非跨語言契約強制要求。
6. **Known Folders 變數**：
   - **Windows（`platform: windows`）**：`{LocalAppData}`、`{LocalAppDataLow}`、`{RoamingAppData}`、`{UserProfile}`、`{Documents}`、`{Downloads}`、`{Desktop}`、`{SavedGames}`、`{ProgramFiles}`、`{ProgramFilesX86}`、`{ProgramData}`、`{Windows}`（皆透過 Win32 `SHGetKnownFolderPath` 解析）、`{Temp}`（目前使用者的暫存目錄），以及 `{SystemDrive}`（系統碟根目錄，不含尾端斜線，如 `C:`；優先取 `{Windows}` 路徑的磁碟根，無法取得時使用 `Environment.GetEnvironmentVariable("SystemDrive")`）。
   - **Android（`platform: android`）**：`{InternalStorage}` 代表主內部共享儲存空間根目錄（通常為 `/storage/emulated/0`，可由 `Environment.getExternalStorageDirectory()` 取得）。契約路徑比對於 Android 共享儲存空間（FUSE／sdcardfs）採不分大小寫比對（各語言實作以標準大小寫正規化為準，例如 Python `casefold()`、Kotlin `lowercase(Locale.ROOT)`；實際底層檔案系統大小寫行為仍以裝置為準）；硬保護根為 `/`、`/system`、`/data`、`{InternalStorage}` 及其祖先目錄（如 `/storage`、`/storage/emulated`）。
   - 規則只能使用其所宣告 `platform` 共同支援的已知資料夾變數（跨平台規則如 `**/` 不可混用單一作業系統專屬變數）。

---

## 4. 跨語言共用測試案例集

位置：
- Windows：`tests/fixtures/windows-v1-cases.json`
- Android：`tests/fixtures/android-v1-cases.json`

任何語言實作的相容讀取端（如 Python 驗證器、C#/.NET 8 備註軟體、Android Kotlin 端）都必須直接讀取對應平台的案例集 JSON 與編譯出的 `rules.<platform>.zh-TW.v1.json.gz`，並通過全部 3 大類斷言：
1. `truth_table_cases`：全部 48 組 `(required_by, user_data, recovery)` 推導結果（含 `light` 與 `reason_code`）。
2. `match_cases`：真實規則包的正例、反例、排除、繼承、父層提示、硬保護根與 ReparsePoint 略過測試。
3. `fail_closed_cases`：未知鍵停用與權限拒絕阻擋較寬鬆綠燈規則之安全測試。

---

## 5. 純中文顯示別名對照包契約（`aliases.<locale>.v1.json.gz`）

供支援「純中文資料夾／常見檔案顯示（趣味模式）」的相容客戶端（如 `dirtome-desktop`）載入，**僅作介面顯示別名，絕不修改磁碟上的真實檔名與路徑**。

### `manifest.json` 對應項目

別名包與規則包共用同一份 `manifest.json` 與 `manifest.json.sig`（Ed25519 簽章）。每筆別名包項目保留既有 `platform`、`locale`、`file`、`gzip_bytes`、`raw_bytes`、`sha256` 鍵（其中 `platform` 固定為 `"common"`、`kind` 固定為 `"aliases"`），確保舊版只篩選 `platform == "windows"` 的規則更新器可安全忽略、不中斷相容性：

```json
{
  "kind": "aliases",
  "platform": "common",
  "locale": "zh-TW",
  "file": "aliases.zh-TW.v1.json.gz",
  "gzip_bytes": 4567,
  "raw_bytes": 12345,
  "sha256": "<64-char lowercase hex of .json.gz>"
}
```

### 解壓後 UTF-8 JSON 格式

```json
{
  "schema": 1,
  "kind": "aliases",
  "revision": 1,
  "locale": "zh-TW",
  "folders": {
    "Downloads": "下載",
    "node_modules": "Node 套件庫"
  },
  "files": {
    "README.md": "讀我說明.md",
    ".gitignore": "Git 忽略清單"
  }
}
```

### 強型別客戶端（C# / Kotlin）必守規格
1. **唯讀顯示、不觸碰磁碟**：別名僅用於清單名稱、麵包屑、搜尋篩選等介面呈現；開啟、複製路徑、備註鍵值與刪除等一切操作必須一律使用磁碟上的真實名稱與路徑。
2. **優先序與繼承邊界**：
   - 資料夾直接命中本層規則且規則 `text.name` 含中文字元時，優先顯示規則名稱（繼承自父層 `subtree` 的規則名稱不覆蓋子資料夾名稱）。
   - 其餘資料夾與檔案以不分大小寫（`OrdinalIgnoreCase`）查表 `folders`／`files`；查無時保留原名。
3. **副檔名大小寫保留**：`files` 中非點開頭（不以 `.` 開頭）且具副檔名的項目，別名皆保留原副檔名（例如 `README.md` → `讀我說明.md`）；客戶端顯示時應套用磁碟原檔名的副檔名大小寫（例如 `readme.MD` → `讀我說明.MD`）。
4. **繁簡同源編譯**：原始資料以 `aliases/*.yaml` 的 `zh-TW` 為主來源，編譯時透過 OpenCC `tw2sp` 搭配 `aliases/glossary_zh_cn.yaml` 與逐條選配 `zh-CN` 覆寫自動產出 `aliases.zh-CN.v1.json.gz`。
