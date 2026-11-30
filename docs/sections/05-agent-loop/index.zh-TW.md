# Agent Loop

*Uncle Jack 的 Agent 筆記 · 更新日期：2026-11-30 · 閱讀時間：約 7 分鐘*

<!-- lesson-layer: plain -->

## 真正有用的部分，發生在提出請求之後

Agent Loop 是模型和周圍應用程式之間反覆交接的過程。模型可能會要求執行某項操作；應用程式負責執行並回傳結果；接著模型再取得一次回答的機會。Loop 是把這些回合接起來、可以重複使用的控制流程。

想像一個日常問題：「我該買牛奶嗎？」模型看不到家裡的食物櫃。它可以請應用程式查詢家中的食物櫃庫存。應用程式查到「還剩 0 盒」後把結果傳回去。模型下一次回應就能根據這個觀察，建議把牛奶加進購物清單。

這聽起來只是一次簡單的交接，但分工很重要。提出請求不等於執行操作。模型不會自己打開食物櫃。應用程式決定如何處理請求、實際執行操作，再把結果傳回。模型收到結果後，才把它當成對話的一部分繼續回應。

```mermaid
flowchart TB
    %% visual-id: agent-loop-cycle
    accTitle: 應用程式執行工具時，Agent Loop 如何重複
    accDescr: 使用者提出問題，模型回傳一個回應。應用程式檢查這個實際回應是否包含工具請求。若有，就呼叫提供好的工具執行函式，把結果加入對話，再檢查是否已達回合上限。若未達上限，就再次詢問模型。若回應是最終答案，應用程式回傳答案並結束；若先達上限，就在沒有最終答案的情況下停止。
    start([使用者提出問題]) --> model[應用程式詢問模型]
    model --> response{回應是否要求使用工具？}
    response -->|是| execute[應用程式呼叫提供的工具執行函式]
    execute --> result[把工具結果加入對話]
    result --> limit{是否已達回合上限？}
    limit -->|否| model
    limit -->|是| stop([停止，但沒有最終答案])
    response -->|否：最終答案| finish[應用程式回傳最終答案]
    finish --> done([執行結束])
```

注意 loop 知道什麼、不知道什麼。它可以辨識回應是否要求使用工具、把請求交給執行函式，並把結果帶到下一回合。它不需要知道工具是查食物櫃、查氣溫還是讀取行事曆。這些細節屬於接到 loop 上的應用程式程式碼。

如果回應已經是最終答案，應用程式就會直接回傳，不必每個問題都執行工具。Loop 會依照收到的回應決定下一步。

當新資訊可能改變答案時，這種循環很有用。如果模型已經有足夠資訊，再多一回合只會增加等待時間。即使工具回傳了結果，模型也可能誤解它。Loop 讓模型有機會根據新資訊再次回答，但不保證答案正確。

還有一個容易出錯的地方：結果可能已經過時。也許家中食物櫃的資料更新後，有人又買了牛奶。應用程式仍可能正確回傳資料庫中的內容，但實際食物櫃已經不同。再問一次模型也無法補上這個更新。Loop 只是把資訊從一個步驟傳到下一個步驟，不會讓資料來源變得更可靠。

查詢失敗時也是如此。如果應用程式讀不到庫存，應該明確回報失敗，而不是回傳一個看起來像「什麼都沒剩」的空結果。否則下一次回答可能講得很肯定，但查詢其實根本沒有成功。

有些工具像本例一樣由應用程式執行；有些供應商也提供在自家服務上執行的工具，流程會不一樣。本章聚焦在應用程式執行的模式；第 6 章會再介紹不同工具。

<!-- lesson-layer: advanced -->

## 讓循環和示範情境分開

我參考了 shareAI-lab 的 [`code.py`](https://github.com/shareAI-lab/learn-claude-code/blob/main/s01_agent_loop/code.py) 中的 loop：詢問模型、處理工具請求、傳回結果，再次詢問。那個範例是連接 Anthropic API、可以執行 Bash 的程式開發 Agent。它展示了可運作的系統，但也把循環和特定供應商格式、特定工具放在一起。這裡我希望 loop 本身清楚而且可以替換。

範例有兩個可替換的函式。`ask_model` 提供下一次回應；`execute_tool` 執行收到的操作。Loop 會把這兩個函式當作輸入。**Callback** 就是交給另一段程式的函式，讓那段程式需要時能請它完成一項工作。

首先，loop 取得一個回應。如果是最終回應，就結束並回傳文字：

```python
--8<-- "sections/05-agent-loop/example/agent_loop.py:loop-final"
```

否則，回應就必須描述一項工具請求。Loop 將工具名稱與參數交給提供的執行函式。它本身不包含任何 pantry 專用判斷：

```python
--8<-- "sections/05-agent-loop/example/agent_loop.py:loop-dispatch"
```

執行完成後，loop 把請求和結果都加入對話。下一次呼叫 `ask_model` 時，就能看見剛才發生的事：

```python
--8<-- "sections/05-agent-loop/example/agent_loop.py:loop-feedback"
```

這些片段組成以下完整、與情境無關的循環。預設最多詢問模型 3 次；如果都沒有得到最終答案，就會明確引發錯誤，不會假裝正常完成。

```python
--8<-- "sections/05-agent-loop/example/agent_loop.py:agent-loop"
```

## 完整的本機執行範例

完整程式會把 loop 接到一個簡單的食物櫃查詢，以及一個**預先寫好回應的模型**。這些固定回應讓每次執行都一樣。範例中的回應格式是我們為了教學簡化的協定，不是任何供應商的 API 格式。

```python
--8<-- "sections/05-agent-loop/example/agent_loop.py:complete-example"
```

測試也會讓同一個 loop 接上另一個執行函式：模擬查詢台北氣溫。即使 loop 完全不知道食物櫃或氣溫是什麼，它仍會把工具結果交給下一次模型回應。其他測試則確認模型始終不回傳最終答案時，loop 會在回合上限停止，以及 pantry adapter 會拒絕不認識的工具名稱。

執行範例需要 Python 3.10 或更新版本，且只使用標準函式庫，不需要帳號、API key、安裝套件或網路連線。在 [`example/`](example/README.zh-TW.md) 目錄執行 `python3 agent_loop.py`；執行 `python3 -m unittest -v` 可跑完檢查。

這些檢查證明的是我們寫的應用程式 loop 和本機操作可以照預期執行。它**無法**證明 LLM 會自行決定呼叫工具、真實模型會正確理解回傳結果，或所有供應商都使用相同介面。OpenAI 的[函式呼叫指南](https://developers.openai.com/api/docs/guides/function-calling)與 Anthropic 的[工具使用指南](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools)都有說明這種應用程式執行流程，但各自使用不同格式。Anthropic 也說明了[在其服務上執行的工具](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works)。

我留下的可重用觀念很簡單：**Loop 負責交接對話；應用程式提供模型連線，以及可執行的工作。**

## 參考資料

- shareAI-lab，[`s01_agent_loop/README.zh.md`](https://github.com/shareAI-lab/learn-claude-code/blob/main/s01_agent_loop/README.zh.md) 與 [`code.py`](https://github.com/shareAI-lab/learn-claude-code/blob/main/s01_agent_loop/code.py)，檢視日期：2026-11-30。
- OpenAI，[Function calling](https://developers.openai.com/api/docs/guides/function-calling)，檢視日期：2026-11-30。
- Anthropic，[Define tools](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools) 與 [How tool use works](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works)，檢視日期：2026-11-30。
