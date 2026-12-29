# T3 Code 背景服務排程資料夾實測紀錄

- 規則 ID：`t3-code.startup-task`
- 路徑樣式：`{LocalAppData}/t3code`
- 證據等級：E2（官方原始碼）＋單機唯讀觀察（未達正式 E3，非乾淨環境）
- 實測日期：2026-12-29
- 作業系統：Windows 11 (24H2, Build 26100.6899)
- 軟體版本：未取得（T3 Code 未出現在已安裝程式的版本資訊中）

## 觀察方式

只列出資料夾是否存在、第一層項目數量與通用項目名稱；執行檔另讀取檔案屬性中的產品名稱與版本。未開啟資料檔或紀錄檔內容，未修改、搬移或刪除任何項目。

## 觀察結果

- 資料夾存在且可讀取，第一層有 0 個子資料夾、0 個檔案（空資料夾）。

## 未驗證事項與判定

- 未測試刪除後的行為，也未測試是否自動重建。
- 本機沒有看到 `t3code-task.xml`；該檔案的用途來自官方原始碼（E2），不是實測結果。
- 原始碼註解說明 Windows 工作排程器另有自己的一份設定，此檔供查看狀態與修復時讀回。
- 與 `{UserProfile}/.t3`（對話與設定）及 `{RoamingAppData}/t3code-v2`（桌面版介面資料）是不同資料夾。
- 三欄皆維持 `unknown`：`required_by: unknown`、`user_data: unknown`、`recovery: unknown`。

## 官方參考連結

- https://github.com/pingdotgg/t3code/blob/416f703e8b4e54bf97ba7e1d5430cf94991e8a07/apps/server/src/cloud/bootService.ts#L118-L119
- https://github.com/pingdotgg/t3code/blob/416f703e8b4e54bf97ba7e1d5430cf94991e8a07/apps/server/src/cloud/bootService.ts#L390-L391
- https://github.com/pingdotgg/t3code/blob/416f703e8b4e54bf97ba7e1d5430cf94991e8a07/apps/server/src/serviceLauncher.ts#L210-L216
