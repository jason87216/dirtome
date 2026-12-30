# windows.mail-program-files

- 規則 ID：`windows.mail-program-files`
- 路徑樣式：`{ProgramFiles}/Windows Mail`、`{ProgramFilesX86}/Windows Mail`
- 實測日期：2026-12-30
- 作業系統版本：Windows 11 (24H2, Build 26100.6899)
- 軟體版本：不適用（未個別確認建立此資料夾的元件版本）
- 測試環境：單機唯讀觀察（未達正式 E3）；一般使用中的電腦，不是乾淨虛擬機或全新帳號

## 操作步驟

1. 以唯讀方式確認資料夾是否存在，以及能否讀取。
2. 只檢視第一層的子資料夾數、檔案數與通用名稱。
3. 未開啟檔案內容、未穿透符號連結、未做破壞性刪除。

## 觀察結果

- 兩個位置的資料夾都存在，各有 0 個子資料夾、3 個檔案。
- 檔案名稱為 `wab.exe`、`wabmig.exe`、`wabimp.dll`。
- 沒有看到郵件程式主檔或郵件資料。

## 判定限制

官方頁面只說明 Windows 通訊錄與 `wabmig.exe` 這個匯入工具，未提及此資料夾路徑；用途是依檔名推定，三個欄位均維持 `unknown`。

## 官方參考頁

- <https://learn.microsoft.com/en-us/security-updates/securitybulletins/2010/ms10-096>
- <https://www.microsoft.com/en-us/security/blog/2021/09/15/analyzing-attacks-that-exploit-the-mshtml-cve-2021-40444-vulnerability/>
