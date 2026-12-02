# 18. 評估與可觀測性

*Uncle Jack 的 Agent 筆記 · 資料查閱日期：2026-12-02 · 約 7 分鐘*

**回答看起來合理，不代表 Agent 做對了該做的事。** 要判斷它，我需要兩種資料：清楚的成功標準，以及足以看出某一次執行實際發生什麼事的證據。

<!-- lesson-layer: plain -->

## 回答看起來沒問題，過程就正確嗎？

想像 Northstar Books 請求職 Agent 找出台北的日間兼職設計工作。Agent 整理出三筆職缺，摘要看起來也很清楚。但其中一筆沒有說明工作時段。如果 Agent 仍把它描述成日間工作，回答表面上很有說服力，卻漏掉了請求中的重要條件。

只看最後的訊息，我無法知道 Agent 是不是用錯地點搜尋、忽略了職缺沒有註明時段，或是自己猜了答案。因此我把兩個問題分開看：

- **評估（evaluation）**：Agent 是否符合一組明確請求的預期？
- **可觀測性（observability）**：這一次執行實際發生了什麼事？

評估會從一組 Agent 應該能處理的例子開始，並為每個例子說清楚預期結果。「trace」（執行追蹤）則是把一次執行中的相關步驟串起來的紀錄，可能包含模型請求、工具呼叫、工具回傳的結果，以及最後的回答。Trace 能幫我檢視這次執行；評估標準則幫我判斷它是否達標。

<!-- visual-id: evaluation-observability-contrast -->
| | 評估 | 可觀測性 |
| --- | --- | --- |
| 要回答的問題 | 這個版本是否符合這些任務的預期？ | 這次執行發生了什麼事？ |
| 使用的證據 | 一組請求及其評分標準 | 單次執行的紀錄，例如模型與工具步驟 |
| 接下來能做什麼 | 修改後比較結果 | 檢查令人意外的結果，了解執行順序 |

兩者互補，不能互相取代。Trace 可以顯示 Agent 呼叫了搜尋工具，也收到一筆沒有時段資訊的職缺，但它無法判定 Agent 應不應該把那筆職缺描述成日間工作。評估可以判定這個回答不符合要求；如果沒有好用的 Trace，我卻可能不知道錯誤是從哪一步開始的。

## 什麼時候需要哪一種？

修改 Agent 前後都適合做評估：我可以重跑同一組代表性請求，檢查它是否仍符合預期。當我還在釐清什麼才算「夠好」時，評估也派得上用場。把預期寫下來，常會發現請求本身模糊到無法公平評分。

如果我想了解某次執行，就會需要可觀測性。Trace 能幫我追蹤模型與工具步驟的順序、查看過程中收到什麼資訊，並縮小問題出現的範圍。不過，它是這次執行的證據，不會自動告訴我問題的真正原因。

兩者都有侷限。評估反映的是我選的案例、標準與執行條件，不能證明 Agent 未來每次都會成功。Trace 也可能不完整，而且內容可能包含私人或敏感資訊。簡單說：用評估定義成功，再用可觀測性理解某次執行留下的證據。

<!-- lesson-layer: advanced -->

## 先決定成功要符合什麼條件

對 Northstar 來說，「找好工作」太模糊，無法讓人一致評分。我會先列出幾個 Agent 應該能處理的請求，並說明哪些證據才算好結果。以下是設計測試案例的示意，並非實際執行 Agent 後的結果：

| 請求示意 | 檢查最後的回答 | 檢查重要步驟 |
| --- | --- | --- |
| 找出台北的日間兼職設計工作 | 每份推薦的職缺都在台北，職缺說明也明確支持日班、兼職和設計工作。每筆結果都附來源。 | 搜尋請求包含「台北」和設計工作；Agent 查看職缺內容後才描述時段 |
| 職缺沒有說明工作時段 | 回答標示時段未知，不自行猜測 | Trace 顯示 Agent 從該職缺沒有收到時段資訊 |
| 職缺明確標示全職 | 不把它列為兼職匹配結果 | 回傳的職缺資料中有全職條件，能說明為何排除 |

有用的評估會同時檢查**結果**和特定的**行動**。例如，只確認回答中有職稱，可能看不出 Agent 搜尋了錯誤地點。只確認它呼叫過搜尋工具，也可能漏掉它推薦了不符合時段的工作。評分條件應聚焦在任務真正重視的部分。

有些預期很容易用固定規則檢查，例如結果是否附來源，或職缺是否明確標示全職。其他較開放的問題，例如工作是否符合某人的經驗，可能需要書面評分規準，再由人檢查一些範例。也可以讓模型依照規準判分，但模型判斷可能有變化，應拿來和人工判斷比較。Anthropic 將程式判分、模型判分與人工判分視為互補方法，各自有不同取捨；沒有一種判分方式適用於所有條件。([Anthropic，〈Demystifying evals for AI agents〉](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)。)

## 一次執行可以留下分數與足跡

OpenTelemetry 把 **span** 定義為一項工作的紀錄，把 **trace** 定義為彼此連結、呈現相關工作如何串起來的 spans。對 Agent 來說，這可以整理模型請求、工具呼叫等事件。OpenTelemetry 的 GenAI 慣例也描述了 Agent 和工具的 spans，但這些專為 GenAI 設計的慣例仍標示為 `Development`；它們會持續變動，並不是所有 Agent 都必須採用的格式。([OpenTelemetry，〈Traces〉](https://opentelemetry.io/docs/concepts/signals/traces/)；[GenAI agent spans](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-agent-spans.md)，查閱日期：2026-12-02。)

下方順序圖顯示一個評估案例如何產生兩種證據：判分機制（grader）依標準檢查結果；人則能在結果有異時檢視 Trace。Northstar 的請求與系統步驟都是示意，並非實際擷取的執行紀錄。

```mermaid
sequenceDiagram
    %% visual-id: eval-trace-feedback
    accTitle: 評估 Agent 執行結果，並用 Trace 改善後續測試
    accDescr: 維護者選擇測試案例與評分標準。對每個案例，案例集會把請求送給 Agent 執行環境。執行環境將模型與工具事件送到 Trace 記錄器，並回傳最後答案。判分機制會依標準檢查答案與特定行動，再回報結果。若結果出乎預期，維護者會檢查該次執行的 Trace，並可將已確認、描述清楚的失敗案例加入案例集。
    actor Maintainer as 維護者
    participant Cases as 評估案例集
    participant Agent as Agent 執行環境
    participant Trace as Trace 記錄器
    participant Grader as 判分機制
    Maintainer->>Cases: 選擇請求與成功標準
    loop 每個測試案例
        Cases->>Agent: 傳送請求
        Agent-->>Trace: 記錄模型與工具事件
        Agent-->>Grader: 回傳最後答案
        Trace-->>Grader: 提供特定行動的證據
        Grader-->>Maintainer: 回報各項標準的結果
        opt 結果出乎預期
            Maintainer->>Trace: 檢視這次執行順序
            opt 已確認有清楚描述的失敗案例
                Maintainer->>Cases: 將失敗案例加入案例集
            end
        end
    end
```

Trace 可以幫我縮小檢查範圍：也許 Agent 搜尋了台北，卻把沒有時段資訊的職缺當成已確認的事實。確認案例和標準後，我可以調整 Agent、修正模糊的測試，或新增一個代表真實失敗的案例。接著再跑一次相同案例集，比較結果。OpenAI 目前的 Agent workflow 評估指南也描述了類似的實作流程：檢查 Trace、把觀察到的失敗變成可重複測試的案例，並在修改後檢查這些案例。([OpenAI，〈Evaluate agent workflows〉](https://developers.openai.com/api/docs/guides/agent-evals)。)

這個循環無法保證每一個分數都公平。請求、預期答案或評分規則本身也可能不清楚。Anthropic 建議檢查評估對話紀錄和判分方式，因為看起來像 Agent 失敗的結果，也可能來自模糊的任務或有問題的判分規則。只有當案例和檢查標準真的衡量重要事情時，分數才有用。([Anthropic，〈Demystifying evals for AI agents〉](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)。)

## 讓紀錄有用，也要有所節制

Trace 可能揭露不該隨意保存的細節。Agent 的輸入和輸出可能包含個人或機密資料。OpenTelemetry 目前的 GenAI 慣例建議預設不要記錄提示、指示、輸入與輸出；只有在有合理需求時才選擇啟用。即使不保存原始文字，仍可留下有用的中繼資料，例如執行了哪一步、是否完成，以及花了多久。([OpenTelemetry，〈Capturing instructions, inputs, and outputs〉](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-spans.md#capturing-instructions-inputs-and-outputs)，查閱日期：2026-12-02。)

單次執行時間、錯誤次數或工具呼叫次數等營運數字，可以顯示系統是否變慢或更常出錯，但無法告訴我 Agent 的回答是否切題、有來源根據，或遵守使用者的限制。模型輸出也可能變動，所以一次測試成功不足以證明它能穩定成功；要把代表性案例和評估範圍的限制一起說清楚。([OpenAI，〈Evaluation best practices〉](https://developers.openai.com/api/docs/guides/evaluation-best-practices)。)

我會記住一個實用流程：先寫下好結果的標準，拿代表性請求測試；遇到意外時檢查 Trace；理解失敗後，再更新測試案例。評估讓我能重複提出同一個問題，可觀測性則提供調查答案的證據。

## 參考資料

- OpenAI，[Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)，查閱日期：2026-12-02。
- OpenAI，[Evaluate agent workflows](https://developers.openai.com/api/docs/guides/agent-evals)，查閱日期：2026-12-02。
- Anthropic，[Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)，查閱日期：2026-12-02。
- OpenTelemetry，[Traces](https://opentelemetry.io/docs/concepts/signals/traces/)，查閱日期：2026-12-02。
- OpenTelemetry，[GenAI agent spans](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-agent-spans.md) 與 [GenAI span content capture](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-spans.md#capturing-instructions-inputs-and-outputs)，查閱日期：2026-12-02；GenAI 專用慣例目前標示為 `Development`。
