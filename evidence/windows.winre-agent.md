# windows.winre-agent

- 規則 ID：`windows.winre-agent`
- 路徑樣式：`{SystemDrive}/$WinREAgent`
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
- 第一層有 3 個子資料夾、2 個檔案。
- 通用名稱標記：`Backup`、`Rollback`、`Scratch`。

## 判定限制

只能確認資料夾與上述子資料夾存在；用途是依名稱推定。官方頁面說明修復環境及其更新，並提到名為 WinREAgent 的事件來源，但未提及此資料夾。

## 官方參考頁

- <https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/windows-recovery-environment--windows-re--technical-reference>
- <https://support.microsoft.com/en-us/topic/kb5075039-windows-recovery-environment-update-for-windows-10-version-21h2-and-22h2-march-3-2026-aac888cb-fd3e-4bc0-9ef6-eabd32d4039e>
