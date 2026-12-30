# amd.local-low-data

- 規則 ID：`amd.local-low-data`
- 路徑樣式：`{LocalAppDataLow}/AMD`
- 實測日期：2026-12-30
- 作業系統版本：Windows 11 (24H2, Build 26100.6899)
- 軟體版本：AMD 顯示驅動程式 31.0.12027.9001
- 測試環境：單機唯讀觀察（未達正式 E3）；一般使用中的電腦，不是乾淨虛擬機或全新帳號

## 操作步驟

1. 以唯讀方式確認資料夾是否存在。
2. 只檢視第一層與其子資料夾的名稱、項目數與屬性。
3. 未開啟檔案內容、未穿透符號連結、未做破壞性刪除。

## 觀察結果

- 第一層：1 個子資料夾、0 個檔案；子資料夾名稱為 `DxCache`。
- `DxCache` 內：0 個子資料夾、0 個檔案；是一般目錄，不是符號連結或 Junction。

## 判定限制

- 查閱 AMD 官方頁面，未找到提及 `LocalLow` 這個位置的說明；官方頁面記載的是 `{LocalAppData}/AMD` 之下的著色器快取。
- `DxCache` 與著色器快取的關聯只依名稱推定，觀察當下該資料夾是空的，無法由內容佐證。
- 未測試刪除後的影響，也未確認是否會自動重建。

因此 `required_by`、`user_data`、`recovery` 三欄都填 `unknown`。

## 官方參考頁

- <https://www.amd.com/en/resources/support-articles/faqs/DH3-012.html>
- <https://gpuopen.com/learn/ryzen-performance/>
