# 規則新增與維護流程

本專案是**純資料夾知識資料庫（Open Dataset）**，外加資料驗證與編譯打包工具。每條規則只回答三件事：這個資料夾是什麼、刪了會怎樣、有哪些條件要注意。產品紅線以 [AGENTS.md](AGENTS.md) 為準，輸出格式以 [CONTRACT.md](CONTRACT.md) 為準；本文件與兩者衝突時，以它們為準。

流程：`0 分工 → 1 選題 → 2 查證 → 3 撰寫與複核 → 4 離線驗證 → 5 打包發布`

---

## 0. 與下游軟體的職責分工

| 事項 | 本庫 `dirtome` | 下游 [`dirtome-desktop`](https://github.com/jason87216/dirtome-desktop) 或其他相容客戶端 |
|---|---|---|
| 收集、查證、撰寫、翻譯規則 | 負責 | 不負責 |
| 規則格式驗證、編譯打包 | 負責 | 依契約讀取 |
| 掃描使用者電腦、顯示燈號與說明 | 不負責 | 負責 |
| 互動驗證（使用者看到的結果對不對） | 不負責 | 負責，並回報去識別化線索 |

`validator scan` 只是維護者自己抽查比對結果用的**選配**工具，不是收錄規則的必要步驟。它產生的 `reports/` 永遠不進版本控制。

## 1. 選題

待辦清單在 [BACKLOG.md](BACKLOG.md)。新題目來自三個管道：

1. **分類盤點**：依類別（系統、瀏覽器、開發工具、遊戲等）盤點常見軟體在 Windows 上的資料位置。
2. **社群高頻提問**：論壇、問答站裡反覆出現的「這個資料夾是什麼、能不能刪」。只當線索，不當證據，也不抄文字。
3. **下游回報**：相容客戶端回報的未命中資料夾。只收路徑樣式（如 `{LocalAppData}/Foo`），不收使用者名稱、專案名稱、檔名或完整絕對路徑。

**隔離來源**：`Winapp2.ini`、`ludusavi-manifest`、`SD Maid SE` 連選題都不看。不開啟、不搜尋、不拿來比對缺漏，避免授權污染。不慎看到時，該題目改由沒看過的人處理，或直接放棄。

**優先級**：P0 是多數使用者會遇到、且誤刪後果嚴重或占用空間大；P1 是常見但影響較小；P2 是特定族群或低頻。

## 2. 一手查證

| 等級 | 來源 | 能否單獨支持事實 |
|---|---|---|
| E1 | 官方文件、官方支援頁 | 可以 |
| E2 | 該軟體開源原始碼，附 commit permalink（固定到某一版的永久連結） | 可以 |
| E3 | 乾淨環境（虛擬機或全新帳號）實測紀錄 | 可以，但需註明軟體版本與日期 |
| E4 | 第三方整理、部落格、論壇 | 不行，只作線索 |

E3 紀錄可存為 `evidence/<rule-id>.md`，內容包含：Windows 版本、軟體版本、操作步驟、觀察到的結果、日期。紀錄不得含使用者名稱、機器名稱或個人檔案。

**保守原則**：逐欄查證，`required_by`、`user_data`、`recovery` 哪一欄查無實證，就填 `unknown`。不因為「通常是這樣」而推定。特別是：

- `recovery: automatic` 要有「刪掉後會自動重建」的依據。
- 一個資料夾裡混有快取與個人資料時，依最嚴重的內容填，或拆成父子兩條規則。
- `sources` 要指到支持該事實的頁面，不是官網首頁。

## 3. 原創撰寫與獨立複核

淨室撰寫：讀懂一手來源後關掉頁面，用自己的話寫。規則文字以 CC BY 4.0 釋出。

檢核表：

- [ ] 沒有複製、翻譯或改寫任何外部規則庫或文件段落。
- [ ] `purpose` 說明它是什麼；`if_deleted` 說明後果與前提；`advice` 只寫注意事項。
- [ ] 百科語氣：不叫人清理，不用「安心」「完全不影響」「絕對安全」之類的保證。
- [ ] 沒有清理指令、CLI 操作步驟、刪除用萬用字元。
- [ ] 工程術語第一次出現時附括號白話說明。
- [ ] `zh-TW` 與 `en` 意思一致（條件與例外兩邊都有）。
- [ ] 沒有燈號欄位；沒有 `user_data: true` 配 `recovery: automatic`；`applies_to: subtree` 只用於紅燈規則。
- [ ] `sources` 是 HTTPS，`accessed` 是實際查閱日期。

**獨立複核**：由沒有撰寫該規則的人（或代理）重新打開來源，逐欄核對 `match` 與 `facts`，並讀一次雙語文字。作者不能自我核准。複核者找不到依據的欄位改回 `unknown`。

## 4. 離線驗證

不需要掃描任何真機。

1. 在 [tests/fixtures/windows-v1-cases.json](tests/fixtures/windows-v1-cases.json) 為新規則補 `match_cases`：至少一個正例和一個反例；有 `exclude_paths`、`parent_contains`、`self_contains` 或 `subtree` 時，各補對應案例。
2. 執行並保留指令與輸出：

```powershell
.\.venv\Scripts\python.exe -X utf8 -m validator validate-rules
.\.venv\Scripts\pytest.exe -v
```

任一失敗就不進下一步。

## 5. 打包與 `revision` 發布

```powershell
.\.venv\Scripts\python.exe -X utf8 -m validator build --revision <N>
```

- 產出 `dist/` 下的兩個 `.json.gz`（zh-TW、en）與 `manifest.json`；`dist/` 不進版本控制。
- **確定性**：相同的規則與 `revision` 會產生位元組相同的 `.json.gz`。`manifest.json` 的 `published_at` 是打包時間，每次不同。
- **`revision` 只增不減**。已發布的內容有任何變更（含只改文字）就 +1，不重用舊號。規則的 `content_hash` 只涵蓋 `match`、`facts`、`applies_to`，不能用它判斷文字有沒有改。
- `--revision` 預設是 1，發布時一定要明確指定。
- 規則 `id` 發布後不改名、不挪作他用；要停用就設 `status: deprecated`。
- 線上更新需要的 `manifest.json.sig` 簽章見 CONTRACT.md；目前打包工具不產生簽章。
- 提交與推送只在維護者要求時執行。
