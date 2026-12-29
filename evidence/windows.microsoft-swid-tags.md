# windows.microsoft-swid-tags

- 規則 ID：`windows.microsoft-swid-tags`
- 路徑樣式：`{ProgramData}/regid.1991-06.com.microsoft`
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
- 第一層有 0 個子資料夾、1 個檔案。
- 通用名稱標記：`swidtag`。

## 判定限制

可確認資料夾存放 `.swidtag` 檔；標籤用途由 NIST 頁面說明，regid 的意義見 NISTIR 8060 報告全文（可由參考頁下載），兩者都未提及此路徑。未確認刪除後是否重建。

## 官方參考頁

- <https://csrc.nist.gov/projects/software-identification-swid>
- <https://csrc.nist.gov/pubs/ir/8060/final>
