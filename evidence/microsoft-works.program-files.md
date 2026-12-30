# microsoft-works.program-files

- 規則 ID：`microsoft-works.program-files`
- 路徑樣式：`{ProgramFilesX86}/Microsoft Works`
- 實測日期：2026-12-30
- 作業系統版本：Windows 11 (24H2, Build 26100.6899)
- 軟體版本：不適用（未個別確認建立此資料夾的元件版本）
- 測試環境：單機唯讀觀察（未達正式 E3）；一般使用中的電腦，不是乾淨虛擬機或全新帳號

## 操作步驟

1. 以唯讀方式確認資料夾是否存在，以及能否讀取。
2. 只檢視第一層的子資料夾數、檔案數與通用名稱。
3. 未開啟檔案內容、未穿透符號連結、未做破壞性刪除。

## 觀察結果

- 資料夾存在且可讀取，有 1 個以語言代碼命名的子資料夾、13 個檔案。
- 看到的檔名包含 `WkImgSrv.dll`、`ltimg13n.dll`、`Lfpng13n.dll` 等，名稱看似與圖片處理有關。
- 沒有看到 Works 主程式。

## 判定限制

官方頁面只列出 Microsoft Works 的支援期限，未提及此資料夾路徑或內容；檔案用途是依名稱推定，也未確認由哪個軟體安裝。

## 官方參考頁

- <https://learn.microsoft.com/en-us/lifecycle/products/microsoft-works>
