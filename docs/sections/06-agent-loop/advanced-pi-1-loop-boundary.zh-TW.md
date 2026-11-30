# Agent Loop：Pi（1）— 讀懂 Pi 的核心循環（選讀）

*Uncle Jack 的 Agent 筆記 · 更新於 2026-11-30 · 約 7 分鐘*

理解 Agent loop 的一個好方法，是追蹤一次模型回覆，直到程式找到停止的理由，或有理由再問模型一次。Pi `v1.7.0` 的原始碼由 `runLoop` 協調這段流程：它接收模型回覆，可能把操作交給另一個執行函式，把回傳結果加進對話脈絡，再決定接下來怎麼做。（[Pi 固定版本的 `agent-loop.ts`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L172-L329)）

<!-- lesson-layer: plain -->

## 讓結果回到循環裡

想像顧客問商店的客服助理：「我上週買的熱水壺可以退貨嗎？」助理可能得先知道訂單日期。它會請系統的另一部分查詢訂單。查詢結果回來後，助理必須看見結果，才能給出有用的答覆。

我以前容易忽略 Agent loop 中「結果回來」這一段。模型要求執行某項操作，並不等於回答已經完成。程式取得操作結果，把結果放在對話脈絡裡，讓模型接著參考；如果還有工作要做，就再問模型一次。如果回覆已經是最終答案，程式就可以停止。

客服情境只是幫助理解的比喻，不代表 Pi 本身是客服產品。Pi 的原始碼遵循相同的大方向：接收回覆、交接被要求的操作、把結果留在脈絡中，再決定是否繼續。當答案取決於新結果或後續步驟時，loop 才有用。若問題只需模型直接回答、不必執行操作，一次回覆就能結束。重點不是每個助理都需要查詢功能，而是循環必須把操作結果帶回模型接下來會看到的內容，並且有停止條件。

<!-- lesson-layer: advanced -->

## 從 Pi 原始碼讀循環

Pi `v1.7.0` 將共用控制流程放在 [`runLoop`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L172-L329)。對外入口會準備新的一輪或接續既有流程，然後呼叫這個函式。不必先懂 TypeScript 也能看懂下方結構；連結則可讓你查看真正的實作。

這個函式有兩層循環。**內層循環**處理模型回覆、交給其他函式的操作，以及下次回覆前應納入的訊息。**外層循環**則能在內層工作原本要結束後，因為收到後續訊息而再開一輪。`hasMoreToolCalls` 一開始設為 true，讓內層循環先送出第一次模型請求。（[原始碼第 187–192 行](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L187-L192)）

第二張圖有個旗標需要多解釋一句。**工具批次**指同一則助理回覆中包含的一組工具呼叫。執行函式會為這組呼叫回傳 `terminate` 值；`runLoop` 會將 `hasMoreToolCalls` 設成相反值。因此，這個旗標告訴 loop 是否該繼續，不代表還有工具呼叫尚未執行。（[原始碼第 267–281 行](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L267-L281)）

第一張圖從模型回覆開始，追蹤核心循環。第二張則從 `finishTurn` 執行後接續，顯示 Pi 何時會再詢問模型，何時會結束。

```mermaid
flowchart TD
    %% visual-id: pi-core-cycle
    accTitle: Pi v1.7.0 回覆與結果循環
    accDescr: Pi 先請求模型回覆。若發生錯誤或中止，流程結束。否則，沒有工具呼叫的回覆會直接進入 finishTurn。若有工具呼叫，Pi 會檢查回覆是否碰到輸出長度上限：可能不完整的呼叫會遭拒並轉成錯誤結果；其他呼叫則交給執行函式。兩條路徑都會先把結果訊息加入脈絡，再執行 finishTurn。
    start([請求模型回覆]) --> failed{發生錯誤或中止？}
    failed -->|是| stop_error([結束本次執行])
    failed -->|否| tool_check{有工具呼叫？}
    tool_check -->|沒有| finish[執行 finishTurn]
    tool_check -->|有| truncated{碰到輸出長度上限？}
    truncated -->|是| reject[拒絕呼叫並建立錯誤結果]
    truncated -->|否| delegate[交由其他函式執行呼叫]
    reject --> append[將結果訊息加入脈絡]
    delegate --> append
    append --> finish
```

第二張圖接續 `finishTurn` 後的延續判斷：

```mermaid
flowchart TD
    %% visual-id: pi-loop-continuation
    accTitle: Pi v1.7.0 延續與停止條件
    accDescr: finishTurn 執行後，若判斷要求結束，Pi 就立即停止。否則，它會檢查內層循環是否應繼續：工具批次沒有要求終止，或仍有待處理的 steering 訊息。若否，接著檢查是否有排入後續訊息，再檢查是否明確要求延續。任一延續路徑都會開始另一輪外層循環，並進入下一次模型請求。以上條件都不成立時，Pi 會送出 agent_end 並結束。
    start([finishTurn 執行後]) --> end_decision{finishTurn 是否選擇結束？}
    end_decision -->|是| stop_end([送出 agent_end])
    end_decision -->|否| inner_check{繼續內層循環？
批次仍要繼續或有待處理訊息}
    inner_check -->|是| next_request([請求下一次回覆])
    inner_check -->|否| followup_check{有排入後續訊息？}
    followup_check -->|是| outer_round[開始新一輪外層循環]
    followup_check -->|否| continuation{是否明確要求延續？}
    continuation -->|是| outer_round
    continuation -->|否| stop_natural([送出 agent_end])
    outer_round --> next_request
```

菱形代表程式實際檢查的條件；方框代表程式執行的工作。特別要留意，圖中沒有表示模型自行判定是否有權限執行工具；這些圖只描述 loop 的控制流程。第 7 章會介紹工具是什麼，以及應如何設計工具執行。

當回覆包含工具呼叫時，`runLoop` 會先檢查停止原因。如果模型碰到輸出長度上限，Pi 會視呼叫參數為可能不完整，跳過執行並建立錯誤結果。否則才把呼叫交給 `executeToolCalls`；本文把這個函式視為黑箱。無論走哪條路，`runLoop` 都會把結果訊息加入 `currentContext.messages`。這是循環接起來的關鍵：下次進入內層循環時，Pi 能準備一個包含這些結果的新請求。（[原始碼第 267–295 行](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L267-L295)）

模型回覆也可能在處理工具前就結束。如果停止原因是 `error` 或 `aborted`，Pi 會呼叫 `finishTurn`、送出結束事件並返回。這個提早結束的路徑，和工具呼叫的長度上限檢查是兩回事。（[原始碼第 250–265 行](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L250-L265)）

處理完回覆後，Pi 會呼叫 `finishTurn`。設定好的判斷可以要求結束整次執行；若沒有，loop 會檢查工具批次是否要求繼續，或是否仍有待處理的 steering 訊息。內層循環沒有立即待辦後，程式再檢查後續訊息和明確的延續要求。如果都沒有，就送出 `agent_end`。這些是 Pi 自己的 hook 與分支，不是每個 Agent 都必須照抄的清單。（[原始碼第 289–329 行](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L289-L329)）

這裡有個實用的讀程式習慣：每次模型回覆後，都問自己：**有哪些新資訊加進了脈絡？又是哪個條件讓流程繞回去？** 這個問題能幫我們看懂循環，不必一次讀完 952 行。Pi 如何串流事件，以及排隊訊息的確切時機，還有另一層細節；我留到下一篇 Pi 選讀再談。工具如何設計與執行則留給第 7 章「Tool Use」。

我檢視的是 Pi `v1.7.0`，發布於 2026-11-27；截至 2026-11-30，[官方版本頁面](https://github.com/earendil-works/pi/releases)將它標記為最新版本。上面的控制流程描述的是這個 tag。其他 Agent 可以採取不同的循環結構。

## 參考資料

- Pi，[v1.7.0 的 `agent-loop.ts`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts)，特別是 `runLoop` 和 `streamAssistantResponse`；查閱日期：2026-11-30。
- Pi，[v1.7.0 版 How Pi Works](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/how-pi-works.md)；查閱日期：2026-11-30。
- Pi，[官方版本列表](https://github.com/earendil-works/pi/releases)；查閱日期：2026-11-30。
