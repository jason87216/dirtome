# windows.update-orchestrator-private

- 規則 ID：`windows.update-orchestrator-private`
- 路徑樣式：`{ProgramData}/USOPrivate`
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
- 第一層有 3 個子資料夾、0 個檔案。
- 通用名稱標記：`Store`、`updates`。

## 判定限制

只能確認資料夾存在與上述子資料夾名稱；用途是依名稱推定，官方頁面只說明更新協調服務的工作，未提及此路徑。

## 官方參考頁

- <https://learn.microsoft.com/en-us/windows/deployment/update/how-windows-update-works>
