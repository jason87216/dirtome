# windows.photo-viewer-program-files

- 規則 ID：`windows.photo-viewer-program-files`
- 路徑樣式：`{ProgramFiles}/Windows Photo Viewer`、`{ProgramFilesX86}/Windows Photo Viewer`
- 實測日期：2026-12-30
- 作業系統版本：Windows 11 (24H2, Build 26100.6899)
- 軟體版本：不適用（未個別確認建立此資料夾的元件版本）
- 測試環境：單機唯讀觀察（未達正式 E3）；一般使用中的電腦，不是乾淨虛擬機或全新帳號

## 操作步驟

1. 以唯讀方式確認資料夾是否存在，以及能否讀取。
2. 只檢視第一層的子資料夾數、檔案數與通用名稱。
3. 未開啟檔案內容、未穿透符號連結、未做破壞性刪除。

## 觀察結果

- 兩個位置的資料夾都存在，各有 1 個語言子資料夾、5 個檔案。
- 檔案名稱為 `ImagingDevices.exe`、`ImagingEngine.dll`、`PhotoAcq.dll`、`PhotoBase.dll`、`PhotoViewer.dll`。
- 第一層沒有看到相片檔案。

## 判定限制

官方頁面提到 Windows 相片檢視器與 `PhotoViewer.dll`，但未提及此資料夾路徑；三個欄位均維持 `unknown`。

## 官方參考頁

- <https://support.microsoft.com/en-us/servicing/os/windows/2017/01/issues-when-you-try-to-display-a-large-tiff-file-that-contains-multiple-pages-by-using-windows-photo>
