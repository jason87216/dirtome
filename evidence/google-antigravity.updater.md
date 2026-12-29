# Google Antigravity 更新程式資料夾實測紀錄

- 規則 ID：`google-antigravity.updater`
- 路徑樣式：`{LocalAppData}/antigravity-updater`
- 證據等級：單機唯讀觀察（未達 E3，非乾淨環境）
- 實測日期：2026-12-29
- 作業系統：Windows 11 (24H2, Build 26100.6899)
- 軟體版本：Antigravity 2.35.1

## 觀察方式

只列出資料夾是否存在、第一層項目數量與通用項目名稱；執行檔另讀取檔案屬性中的產品名稱與版本。未開啟資料檔或紀錄檔內容，未修改、搬移或刪除任何項目。

## 觀察結果

- 資料夾存在且可讀取，第一層有 1 個子資料夾、1 個檔案。
- 檔案 `installer.exe` 的檔案屬性：產品名稱 Antigravity，版本 2.35.1。
- 子資料夾 `pending` 內有 `Antigravity-x64.exe` 與 `update-info.json`。

## 未驗證事項與判定

- 未測試刪除後的行為，也未測試是否自動重建。
- 「更新時使用」是依資料夾與檔案名稱判斷，未實際觀察更新過程。
- 官方文件未提及此資料夾。
- 三欄皆維持 `unknown`：`required_by: unknown`、`user_data: unknown`、`recovery: unknown`。

## 官方參考連結

- https://antigravity.google/docs/overview/
