# Google Antigravity 桌面版資料夾實測紀錄

- 規則 ID：`google-antigravity.desktop-data`
- 路徑樣式：`{RoamingAppData}/Antigravity`
- 證據等級：單機唯讀觀察（未達 E3，非乾淨環境）
- 實測日期：2026-12-29
- 作業系統：Windows 11 (24H2, Build 26100.6899)
- 軟體版本：Antigravity 2.35.1

## 觀察方式

只列出資料夾是否存在、第一層項目數量與通用項目名稱；執行檔另讀取檔案屬性中的產品名稱與版本。未開啟資料檔或紀錄檔內容，未修改、搬移或刪除任何項目。

## 觀察結果

- 資料夾存在且可讀取，第一層有 17 個子資料夾、13 個檔案。
- 通用標記：`Cache`、`Local State`、`Logs`、`Preferences`。

## 未驗證事項與判定

- 未測試刪除後的行為，也未測試是否自動重建。
- 未開啟設定或儲存檔，因此不確定是否含有只存在這裡的個人資料；「可能需要重新登入」是推測，規則文字以「可能」表述。
- 官方文件未提及此資料夾；個人規則與技能的位置記載為 `{UserProfile}/.gemini`。
- 三欄皆維持 `unknown`：`required_by: unknown`、`user_data: unknown`、`recovery: unknown`。

## 官方參考連結

- https://antigravity.google/docs/overview/
- https://antigravity.google/docs/rules/
- https://antigravity.google/docs/skills/
