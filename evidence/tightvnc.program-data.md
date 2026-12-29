# tightvnc.program-data 補充觀察與官方原始碼核對紀錄

- 日期：2026-12-29
- 路徑：`{ProgramData}/TightVNC`
- 證據性質：官方 2.8.85 固定版本原始碼封裝檔核對 ＋ 單機唯讀補充觀察（非乾淨環境，未達正式 E3）
- Windows 版本：Windows 11 24H2（組建 26100.6899）
- 軟體版本：TightVNC 2.8.85.0
- 環境：日常使用中的電腦，**不是**乾淨虛擬機或全新帳號

## 操作步驟

全程唯讀，未刪除、修改或開啟任何檔案。

1. 從 Windows 的已安裝程式清單與 `tvnserver.exe` 的檔案版本，確認 TightVNC 版本。
2. 查看 TightVNC 伺服器服務的執行狀態。
3. 確認 `{ProgramData}/TightVNC` 是否存在，並計算其中的項目數（含隱藏項目與子資料夾）。
4. 只確認登錄檔的 `HKLM\SOFTWARE\TightVNC\Server` 機碼是否存在，未讀取內容。

## 觀察結果

| 項目 | 結果 |
|---|---|
| `{ProgramData}/TightVNC` | 存在，可讀取 |
| 資料夾建立日期 | 與安裝紀錄的安裝日期同一天 |
| 子資料夾數／檔案數 | 0／0 |
| TightVNC 伺服器服務 | 執行中，啟動類型為自動 |
| `HKLM\SOFTWARE\TightVNC\Server` | 存在 |

## 官方資料對照

- 核對官方 2.8.85 固定版本原始碼封裝檔 <https://www.tightvnc.com/download/2.8.85/tightvnc-2.8.85-src-gpl.zip>（固定版本下載，非 Git commit permalink）：
  - `wix-installer/setup.wxs`（L59–61）與 `product_definitions.wxi`（L3, L23）在共用應用程式資料區建立 `TightVNC` 資料夾；
  - `components.wxs`（L196–204）、`wsconfig-lib/TvnLogFilename.cpp`（L40–49）與 `tvnserver-app/NamingDefs.cpp`（L44）確認該位置可供伺服器寫入共用執行紀錄。
- 官方更新紀錄 <https://www.tightvnc.com/whatsnew.php> 在 4.1.0 版提到 ProgramData 權限強化，但未寫出子資料夾完整名稱，故不據此推定密碼存放位置。

## 能支持與不能支持的事

- 能支持：2.8.85 官方安裝程式確實會建立 `{ProgramData}/TightVNC` 並供共用執行紀錄使用；實機觀察該資料夾存在且當下為空。
- 不能支持：較新版本會存放哪些其他檔案、刪除後的完整影響、是否會自動重建。

因此 `required_by`、`user_data`、`recovery` 三欄都填 `unknown`。
