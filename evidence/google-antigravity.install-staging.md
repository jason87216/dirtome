# google-antigravity.install-staging

- 規則 ID：`google-antigravity.install-staging`
- 路徑樣式：`{LocalAppData}/antigravity`
- 實測日期：2026-12-29
- 作業系統版本：Windows 11 (24H2, Build 26100.6899)
- 軟體版本：電腦上裝有 Antigravity 2.35.1；命令列工具版本未確認
- 測試環境：單機唯讀觀察（未達正式 E3）；一般使用中的電腦，不是乾淨虛擬機或全新帳號

## 操作步驟

1. 以唯讀方式確認資料夾是否存在，以及是否為符號連結或目錄連接點。
2. 只檢視第一層的子資料夾數、檔案數與通用名稱。
3. 未開啟檔案內容、未穿透符號連結、未做破壞性刪除。

## 觀察結果

- 資料夾存在且可讀取，不是符號連結或目錄連接點。
- 第一層有 1 個子資料夾、0 個檔案。
- 通用標記：`staging`。

## 判定限制

- 官方安裝指令碼（PowerShell 與 CMD 兩版）明確使用此資料夾下的 `staging`：不存在時建立、暫放下載的命令列工具主程式，複製到正式位置後移除暫存檔。
- 上述依據只涵蓋 `staging` 子資料夾；其他 Antigravity 元件是否使用上層資料夾，官方文件未提及，因此不把安裝程式的行為推定為整個資料夾的事實。
- 未測試刪除後的行為，也未測試是否自動重建。
- 三欄皆維持 `unknown`：`required_by: unknown`、`user_data: unknown`、`recovery: unknown`。

## 官方參考頁

- <https://antigravity.google/cli/install.ps1>
- <https://antigravity.google/cli/install.cmd>
