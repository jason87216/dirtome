# windows.uninstall-information

- 規則 ID：`windows.uninstall-information`
- 路徑樣式：`{ProgramFiles}/Uninstall Information`
- 實測日期：2026-12-30
- 作業系統版本：Windows 11 (24H2, Build 26100.6899)
- 軟體版本：不適用（未個別確認建立此資料夾的元件版本）
- 測試環境：單機唯讀觀察（未達正式 E3）；一般使用中的電腦，不是乾淨虛擬機或全新帳號

## 操作步驟

1. 以唯讀方式確認資料夾是否存在，以及能否讀取。
2. 只檢視第一層的子資料夾數、檔案數與通用名稱。
3. 未開啟檔案內容、未穿透符號連結、未做破壞性刪除。

## 觀察結果

- 資料夾存在且可讀取，沒有子資料夾或檔案。
- `{ProgramFilesX86}` 底下沒有同名資料夾。

## 判定限制

未找到說明此資料夾用途或建立元件的官方頁面；與解除安裝的關聯是依名稱推定。官方參考頁說明的是登錄檔中的解除安裝資訊，未提及此路徑。

## 官方參考頁

- <https://learn.microsoft.com/en-us/windows/win32/msi/uninstall-registry-key>
