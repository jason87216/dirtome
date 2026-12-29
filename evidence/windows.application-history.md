# windows.application-history

- 規則 ID：`windows.application-history`
- 路徑樣式：`{LocalAppData}/ApplicationHistory`
- 實測日期：2026-12-29
- 作業系統版本：Windows 11 (24H2, Build 26100.6899)
- 軟體版本：不適用（未確認建立此資料夾的元件版本）
- 測試環境：單機唯讀觀察（未達正式 E3）；一般使用中的電腦，不是乾淨虛擬機或全新帳號

## 操作步驟

1. 以唯讀方式確認資料夾是否存在，以及是否為符號連結或目錄連接點。
2. 只檢視第一層的子資料夾數、檔案數與通用名稱。
3. 未開啟檔案內容、未穿透符號連結、未做破壞性刪除。

## 觀察結果

- 資料夾存在且可讀取，不是符號連結或目錄連接點。
- 第一層有 0 個子資料夾、1 個檔案。
- 第一層僅有 1 個 `.ini` 檔，檔名形態為 `<應用程式>.exe.<識別字串>.ini`。未記錄實際檔名，也未確認檔案用途。

## 判定限制

- Microsoft Learn 記載 .NET Framework 有「應用程式歷程目錄」與執行階段歷程檔，但未寫出目錄名稱、完整路徑或 `.ini` 格式；兩者的關聯是依名稱與檔案形態推定。
- 歷程檔用於應用程式還原工具的說明只適用 .NET Framework 1.1 及更早版本，不足以推定目前的用途或重建行為。
- 未測試刪除後的行為，也未測試是否自動重建。
- 三欄皆維持 `unknown`：`required_by: unknown`、`user_data: unknown`、`recovery: unknown`。

## 官方參考頁

- <https://learn.microsoft.com/en-us/dotnet/framework/unmanaged-api/fusion/gethistoryfiledirectory-function>
- <https://learn.microsoft.com/en-us/previous-versions/dotnet/netframework-4.0/0dc3609b(v=vs.100)>
