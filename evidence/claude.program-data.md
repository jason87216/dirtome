# Claude 桌面版全機共用資料夾實測紀錄

- 規則 ID：`claude.program-data`
- 路徑樣式：`{ProgramData}/Claude`
- 證據等級：單機唯讀觀察（未達 E3，非乾淨環境）
- 實測日期：2026-12-29
- 作業系統：Windows 11 (24H2, Build 26100.6899)
- 軟體版本：Claude 桌面版 20.3155.2.0（取自 Windows 已安裝套件資訊）

## 觀察方式

只列出資料夾是否存在、第一層項目數量與通用項目名稱；執行檔另讀取檔案屬性中的產品名稱與版本。未開啟資料檔或紀錄檔內容，未修改、搬移或刪除任何項目。

## 觀察結果

- 資料夾存在且可讀取，第一層有 1 個子資料夾、0 個檔案。
- 通用標記：`Logs`。
- `Logs` 內有 1 個檔案：`cowork-service.log`。

## 未驗證事項與判定

- 未測試刪除後的行為，也未測試是否自動重建。
- 官方文件記載 Cowork 背景服務的存在，但未提及此資料夾；「紀錄檔屬於該服務」是依檔名判斷。
- 官方文件指明組織外掛目錄位於 Program Files 而非 ProgramData。
- 三欄皆維持 `unknown`：`required_by: unknown`、`user_data: unknown`、`recovery: unknown`。

## 官方參考連結

- https://claude.com/docs/desktop/deploy-windows
- https://claude.com/docs/third-party/claude-desktop/organization-plugins
