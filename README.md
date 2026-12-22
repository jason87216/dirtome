# FolderAtlas Rules（獨立開放資料夾知識資料庫）

[![Validate and Release Rules](https://github.com/jason87216/folderatlas-rules/actions/workflows/ci-and-release.yml/badge.svg)](https://github.com/jason87216/folderatlas-rules/actions/workflows/ci-and-release.yml)

> 獨立公開的常見資料夾知識庫（不綁定特定軟體），以白話說明與客觀事實記錄各作業系統與常見軟體資料夾的用途與影響，並內建唯讀資料驗證與 `.json.gz` 編譯工具。

## 授權條款

- **原創規則資料（`rules/`）**：**[CC BY 4.0](LICENSE-DATA)**（每條規則皆附官方文件或實測來源網址，嚴禁匯入具授權爭議之外部規則庫）
- **驗證與編譯工具（`validator/`、`tests/`）**：**[MIT](LICENSE-CODE)**

## 搭配專案

- 本專案為**獨立開放的資料夾知識庫**（不綁定單一軟體，任何相容工具皆可直接讀取編譯後的 `.json.gz`）。
- 首個搭配應用的檔案與資料夾備註軟體：[folderatlas](https://github.com/jason87216/folderatlas)（C# / .NET 8 + WPF，MIT）。
- 每次推送 `v1-rev*` 標籤時，GitHub Actions 會自動驗證並發佈編譯後的 `manifest.json` 與 `.json.gz` 至 [Releases](https://github.com/jason87216/folderatlas-rules/releases)。

## 已驗證的安裝、執行與測試指令

```powershell
# 1. 建立專案虛擬環境並安裝依賴（PyYAML、pytest）
uv sync

# 2. 執行自動化單元測試（含 48 組真值表窮舉、Fail-Closed 與合成正反例測試）
.\.venv\Scripts\pytest.exe -v

# 3. 嚴格檢查全部規則 YAML Schema 與安全不變量
.\.venv\Scripts\python.exe -m validator validate-rules

# 4. 編譯跨平台規則包（.json.gz ＋ manifest.json）至 dist/
.\.venv\Scripts\python.exe -m validator build --revision 1

# 5. （選配）執行本機 6 大熱區唯讀抽樣掃描（自動去識別化輸出至 reports/）
.\.venv\Scripts\python.exe -m validator scan
```

## 工作流程與跨語言資料輸出契約

- **資料收集、一手查證與入庫流程**：詳見 [WORKFLOW.md](WORKFLOW.md)；待收集候選清單見 [BACKLOG.md](BACKLOG.md)。
- **跨語言輸出契約**：所有相容軟體（含檔案與資料夾備註軟體 `folderatlas` 及未來 Android／第三方工具）的唯一資料對接格式詳見 [CONTRACT.md](CONTRACT.md)，跨語言共用測試案例集位於 [windows-v1-cases.json](tests/fixtures/windows-v1-cases.json)。

## 目錄結構

```text
folderatlas-rules/
├── CONTRACT.md              # 規則包 .json.gz 與 manifest.json 介面契約（v1）
├── WORKFLOW.md              # 資料收集、淨室一手查證、驗證與發布標準流程
├── BACKLOG.md               # Windows 高頻資料夾待收集候選清單（依分類與優先級）
├── rules/windows/           # 原創 Windows 高頻資料夾規則（按類別分檔 YAML）
├── validator/               # 唯讀驗證引擎、48 組真值表推導、Known Folders、編譯與選配掃描器
├── tests/
│   └── fixtures/
│       └── windows-v1-cases.json  # 跨語言共用測試案例集（48 組真值表＋正反例＋Fail-Closed）
├── dist/                    # 編譯輸出（.json.gz 與 manifest.json，.gitignore 排除）
├── pyproject.toml           # Python 依賴設定（由 uv 管理 .venv/）
└── reports/                 # 本機真機掃描報表（.gitignore 排除，不進版控）
```
