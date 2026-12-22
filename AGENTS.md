# FolderAtlas Rules 專案開發規則

本專案為**獨立開放的資料夾知識資料庫專案**（獨立 Git 版本庫，不屬公司內部專案，也不綁定單一軟體）。

## 產品定位紅線
- **本專案是純資料夾知識資料庫（Open Dataset）＋ 資料驗證與編譯打包工具**，只負責收集、校驗、翻譯並輸出常見軟體／系統資料夾的客觀用途資料，不實作任何檔案備註、AI 對話、桌面介面或刪除功能。
- 規則文案（`text.zh-TW`）以**「幫助一般使用者看懂這個資料夾是什麼、刪了會怎樣」**的客觀百科語氣為主，避免未解釋的工程術語，也不寫成激進的硬碟清理建議。
- 任何相容軟體（包含相鄰的檔案與資料夾備註軟體 [folderatlas](../folderatlas/)）皆透過 [CONTRACT.md](CONTRACT.md) 定義的 `.json.gz` 規則包與本資料庫對接。

## 基本原則
- 使用繁體中文回報，維持規則結構簡潔、可驗證、零過度設計。
- 修改前先確認本目錄 `git status`（不誤動相鄰 `folderatlas` 或上層工作區版本庫）；僅在使用者要求時提交或推送。
- 每次修改規則或驗證器後，必須執行 `pytest` 與 `validate-rules`，並附上實際執行指令與輸出。

## 安全與授權底線
- **規則只寫客觀事實，不填燈號**：嚴格維持 `required_by`、`user_data`、`recovery` 三欄模型，禁止 `user_data=true + recovery=automatic`，禁止非 🔴 規則使用 `applies_to: subtree`；禁止在規則中放任何清理指令或刪除萬用字元。
- **乾淨授權**：所有規則採 **CC BY 4.0** 原創撰寫並附官方或實測 HTTPS 來源網址；嚴禁直接複製、翻譯或改寫 `Winapp2.ini`（CC-BY-SA-4.0）、`ludusavi-manifest`（上游含 NC）、`SD Maid SE`（GPL-3.0）。
- **零個資入庫**：`reports/` 內的真機掃描報表絕不納入版本控制。
- **唯讀驗證底線**：本專案內建的 `validator/` 僅供驗證規則準確率與打包 JSON，嚴格唯讀，不開啟檔案內容、不穿透 Symlink／Junction、不喚醒 OneDrive 僅限線上屬性（`FILE_ATTRIBUTE_RECALL_ON_DATA_ACCESS`）。
