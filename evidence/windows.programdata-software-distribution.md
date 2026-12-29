# windows.programdata-software-distribution

- 規則 ID：`windows.programdata-software-distribution`
- 路徑樣式：`{ProgramData}/SoftwareDistribution`
- 實測日期：2026-12-29
- 作業系統版本：Windows 11 (24H2, Build 26100.6899)
- 軟體版本：不適用（未個別確認建立此資料夾的元件版本）
- 測試環境：單機唯讀觀察（未達正式 E3）；一般使用中的電腦，不是乾淨虛擬機或全新帳號

## 操作步驟

1. 以唯讀方式確認資料夾是否存在，以及能否讀取。
2. 可讀取時，只檢視第一層的子資料夾數、檔案數與通用名稱。
3. 未開啟檔案內容、未穿透符號連結、未做破壞性刪除。

## 觀察結果

- 資料夾存在，可讀取。
- 第一層有 0 個子資料夾、0 個檔案（空資料夾）。

## 判定限制

只能確認資料夾存在且為空；未確認由哪個元件建立。官方頁面只說明 `{Windows}/SoftwareDistribution`，與此路徑不同。

## 官方參考頁

- <https://learn.microsoft.com/en-us/troubleshoot/windows-client/installing-updates-features-roles/additional-resources-for-windows-update>
