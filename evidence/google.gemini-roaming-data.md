# google.gemini-roaming-data

- 規則 ID：`google.gemini-roaming-data`
- 路徑樣式：`{RoamingAppData}/gemini`
- 實測日期：2026-12-29
- 作業系統版本：Windows 11 (24H2, Build 26100.6899)
- 軟體版本：電腦上裝有 Gemini 桌面版 1.29.3（取自 Windows 已安裝程式資訊）
- 測試環境：單機唯讀觀察（未達正式 E3）；一般使用中的電腦，不是乾淨虛擬機或全新帳號

## 操作步驟

1. 以唯讀方式確認資料夾是否存在，以及是否為符號連結或目錄連接點。
2. 只檢視第一層的子資料夾數、檔案數與通用名稱。
3. 未開啟檔案內容、未穿透符號連結、未做破壞性刪除。

## 觀察結果

- 資料夾存在且可讀取，不是符號連結或目錄連接點。
- 第一層有 17 個子資料夾、7 個檔案。
- 通用標記：`Cache`、`Local Storage`、`Network`、`Local State`、`Preferences`、`settings.json`。

## 判定限制

- 官方說明頁未提及此路徑；與 Gemini 桌面版的關聯是依名稱推定。
- 項目排列符合 Electron 程式的使用者資料夾慣例，但未從官方資料確認該軟體採用 Electron。
- 未開啟設定或儲存檔，因此不確定是否含有只存在這裡的個人資料；「可能需要重新登入」是推測。
- 與 Gemini CLI 的 `{UserProfile}/.gemini` 是不同路徑，未發現兩者相關的依據。
- 未測試刪除後的行為，也未測試是否自動重建。
- 三欄皆維持 `unknown`：`required_by: unknown`、`user_data: unknown`、`recovery: unknown`。

## 官方參考頁

- <https://gemini.google/desktop/?hl=en>
- <https://support.google.com/gemini/answer/18263854?hl=en>
- <https://www.electronjs.org/docs/latest/api/app>
