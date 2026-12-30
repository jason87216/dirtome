# dotnet.program-files-x86-microsoft-net

- 規則 ID：`dotnet.program-files-x86-microsoft-net`
- 路徑樣式：`{ProgramFilesX86}/Microsoft.NET`
- 實測日期：2026-12-30
- 作業系統版本：Windows 11 (24H2, Build 26100.6899)
- 軟體版本：不適用（未個別確認建立此資料夾的元件版本）
- 測試環境：單機唯讀觀察（未達正式 E3）；一般使用中的電腦，不是乾淨虛擬機或全新帳號

## 操作步驟

1. 以唯讀方式確認資料夾是否存在，以及能否讀取。
2. 只檢視第一層的子資料夾數、檔案數與通用名稱。
3. 未開啟檔案內容、未穿透符號連結、未做破壞性刪除。

## 觀察結果

- 資料夾存在且可讀取，有 2 個子資料夾、0 個檔案。
- 子資料夾名稱為 `Primary Interop Assemblies` 與 `RedistList`。
- `{ProgramFiles}` 底下沒有同名資料夾。

## 判定限制

官方頁面只說明主要 Interop 組件的用途與註冊方式，未提及此資料夾路徑；未確認由哪個軟體建立，三個欄位均維持 `unknown`。

## 官方參考頁

- <https://learn.microsoft.com/en-us/dotnet/framework/interop/how-to-register-primary-interop-assemblies>
- <https://learn.microsoft.com/en-us/dotnet/core/install/windows>
