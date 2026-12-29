# GitHub Copilot CLI 本機程式資料夾實測紀錄

- 規則 ID：`github-copilot.cli-local-app`
- 路徑樣式：`{LocalAppData}/GitHubCopilotCLI`
- 證據等級：E2（官方原始碼）＋單機唯讀觀察（未達正式 E3，非乾淨環境）
- 實測日期：2026-12-29
- 作業系統：Windows 11 (24H2, Build 26100.6899)
- 軟體版本：GitHub Copilot CLI 1.0.112

## 觀察方式

只列出資料夾是否存在、第一層項目數量與通用項目名稱；執行檔另讀取檔案屬性中的產品名稱與版本。未開啟資料檔或紀錄檔內容，未修改、搬移或刪除任何項目。

## 觀察結果

- 資料夾存在且可讀取，第一層有 0 個子資料夾、3 個檔案。
- 檔案名稱：`copilot.exe`、`copilot-taskbar-activator.exe`、`GitHubCopilotCLI.sparse.msix`。
- `copilot.exe` 的檔案屬性：產品名稱 GitHub Copilot CLI，版本 1.0.112。
- 此電腦的命令搜尋路徑中，`copilot` 第一個對應到的就是此資料夾的 `copilot.exe`。

## 未驗證事項與判定

- 未測試刪除後的行為，也未測試是否自動重建。
- 複核後已查得 Microsoft VS Code 固定版本原始碼（`copilot_shim/src/setup/mod.rs`、`windows.rs`、`REQUIREMENTS.md`）明確定義 `{LocalAppData}/GitHubCopilotCLI` 為個人版 MSI 安裝 `copilot.exe` 並加入使用者 PATH 的安裝目錄，與本機觀察結果吻合。
- 與 `{UserProfile}/.copilot`（設定與對話）及 `{LocalAppData}/copilot`（快取）是不同資料夾。
- 判定為：`required_by: program`、`user_data: unknown`、`recovery: unknown`（推導 🔴）。

## 官方參考連結

- https://github.com/microsoft/vscode/blob/5a56265bc564145b0f4ca5a774abff090fe89144/copilot_shim/src/setup/mod.rs#L29
- https://github.com/microsoft/vscode/blob/5a56265bc564145b0f4ca5a774abff090fe89144/copilot_shim/src/setup/windows.rs#L172-L177
- https://github.com/microsoft/vscode/blob/5a56265bc564145b0f4ca5a774abff090fe89144/copilot_shim/REQUIREMENTS.md#L729-L732
- https://docs.github.com/en/copilot/concepts/copilot-surfaces/copilot-cli
- https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference
