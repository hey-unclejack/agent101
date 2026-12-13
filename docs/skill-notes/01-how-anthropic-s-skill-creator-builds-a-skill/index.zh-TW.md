# Anthropic 的 Skill Creator 如何建構 Skill

<!-- lesson-layer: plain -->

> 這版回報單就對了。請用 Skill Creator 把我們剛才的做法寫成一個 Skill。

我說的「剛才的做法」，Claude 該留下哪一部分？假設我的工作是把客服收到的來信整理成問題回報單，交給工程團隊。有一封信是這樣寫的。

> 我用 Safari 按了「匯出」，整個頁面就變成一片空白。會不會是昨天更新害的？

假設 Claude 在第一版回報單裡把原因寫成「昨天的更新」，我會這樣改。

> 原因還不確定。給工程師看三行就好。客戶做了什麼？看到了什麼？當時用的是什麼？

這次的答案依序是按了「匯出」、頁面變成空白、使用 Safari。明天換一封信，三個答案可能全都不同。**我想留下來的，是怎麼判斷哪些資訊有根據，可以寫進回報單。**

## 如果換個人接手，我會怎麼交代？

**Skill** 是一套 Agent 遇到同類工作時能重複使用的指示。如果只整理一封信，在對話裡修正可能就夠了。每天都要把問題交給工程師的話，就值得把做法寫下來。

Anthropic 的 [Skill Creator](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L1-L28) 本身也是一個 Skill。它指導 Claude 從對話裡找出剛才的做法，寫成初稿，換幾封信試試，再跟我一起修訂。

光看第一封信，有件事無從得知。客戶沒說用哪個瀏覽器時，要先停下來追問嗎？我希望工程師能馬上拿到回報單，所以我會告訴 Claude，缺資料的那一行填「未註明」（Not stated）。

接著，試著拿「信裡提到哪個瀏覽器，就填哪個」這條指示處理另一封信。

> 我按了「列印」，頁面就變成一片空白。會不會是 Chrome 的問題？

這一封我還是會填「未註明」。客戶提到 Chrome，是在猜原因。我會把指示改成「只有客戶明確說自己用過的瀏覽器，才能填進這一欄」。

第一封信讓我定下格式，第二封才讓我看見，原來填最後一行還得做一次判斷。遇到看似理所當然的規則，我會再換個例子試試。幾個例子能幫我找出漏洞，但仍可能有沒想到的情況。

<!-- lesson-layer: advanced -->

## 先分清楚兩份 `SKILL.md`

Claude 先讀 [Anthropic 的 `skill-creator/SKILL.md`](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L1-L28)，從中得知**怎麼建構一個 Skill**。接著要寫的 `issue-brief/SKILL.md`，則是給日後接手的 Agent 讀，告訴它**怎麼整理問題回報單**。訪談和審閱工具留在 Skill Creator 這一端。

我在 2026-12-13 核對了這份原始碼。以下用示意對話、草稿和可能的回答，依序拆解在 Claude Code 裡建立新 Skill 的過程。手上已經有草稿的人，可以直接從試跑開始。

## 1. 從對話找出要保留的做法

在 [Capture Intent](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L45-L54) 這一段，Skill Creator 要 Claude 先回頭看對話。用過哪些工具？先做了什麼？使用者改過哪裡？輸入和產出長什麼樣子？從上面的對話，Claude 能找出原信、我要求拿掉的推測，以及我接受的三行格式。對話裡也沒有人要求它到系統裡開單。

Claude 接著會跟我確認四件事。

1. **要做什麼？** 把一封客戶來信整理成給工程師的問題回報單。
2. **什麼時候用？** 我要求整理內部回報單，或把問題交給工程團隊處理時。寫回信給客戶是另一件事。
3. **結果長什麼樣子？** 依序列出操作（Action）、看到的結果（Observed result）和使用環境（Environment），每欄一行。
4. **要不要準備測試案例？** 要。每個欄位都能回到原信，核對客戶說過的話。

到這裡，我已經能用一句話交代這份工作。讀完來信，挑出客戶實際描述的情況，整理成三行交給工程師。

## 2. 追問範例裡看不出來的決定

[Interview and Research](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L56-L60) 這一段要求 Claude 釐清例外情況、範例檔、需要用到的資源，以及怎樣才算做對了。如果工程團隊有固定表單，這時就可以先看表單。這個例子裡，還有一個決定需要我來做。

> **Claude**　「使用環境」要填哪些資訊？有一行填不出來怎麼辦？
>
> **我**　瀏覽器和裝置，知道哪個就寫哪個。三行都保留，整行沒資料就填「未註明」。

有了這個回答，Claude 就知道資料不足時怎麼處理。至於客戶只是順口提到某個瀏覽器時該怎麼辦，我們還沒談到。

## 3. 寫下 Skill 的名稱和說明

依照 [Agent Skills 規格](https://agentskills.io/specification)，一個 Skill 至少要有一個資料夾，裡面放一份 `SKILL.md`。檔案開頭有兩行各三個短橫線，中間是一組用 YAML 格式寫的欄位。必填的 `name` 要和資料夾同名，這裡我取名為 `issue-brief`。

另一個必填欄位 `description` 要交代兩件事。只寫「協助處理客服信件」太寬了，連起草道歉信都符合。我會把訪談得到的輸入和產出寫進第一句，說清楚這個 Skill 能把客戶來信整理成內部回報單。第二句再寫，使用者要求回報問題或轉交工程團隊時，就適合用它。

為什麼「轉交工程團隊」要放在這裡？依照 [Skill Creator 的說明](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L62-L98)，Claude 先看到名稱和說明，再決定要不要讀正文。下方草稿用 `>-` 把一段說明分成好幾行書寫。

## 4. 把訪談的答案寫成操作指示

[撰寫指引](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L115-L139) 建議直接寫出該怎麼做，並交代原因。打開[第一版草稿](example/draft/issue-brief/SKILL.md)，正文開頭「把觀察和猜測分開」來自我第一次的修正。「缺資料就填未註明」來自後來的追問。最後三行才是回報單各欄的填法。

```markdown
--8<-- "skill-notes/01-how-anthropic-s-skill-creator-builds-a-skill/example/draft/issue-brief/SKILL.md"
```

拿原信對照這份草稿，我會先寫出自己預期看到的三行。

> **操作**　按下「匯出」
>
> **看到的結果**　頁面變成一片空白
>
> **使用環境**　Safari

這個工作用一份檔案就能說清楚。[其他資料夾](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L73-L98) 則視需要加入。欄位說明很長，可以另放在 `references/`，並在正文交代何時要讀。製作回報單要套用的模板可以放在 `assets/`。如果試跑幾次都看見 Agent [重寫相同的轉檔程式](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L298-L304)，就可以把程式收進 `scripts/` 供往後使用。

## 5. 把最拿不準的那一行變成測試案例

有了草稿，Skill Creator 才會[擬出 2–3 個貼近實際工作的請求](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L141-L161)，請使用者過目。兩次我都請 Claude 把信整理成給工程師的回報單，只改變信裡提到 Chrome 的方式。

- 「我用 Chrome 按了『列印』，頁面就變成一片空白。」我預期最後一行填 Chrome。
- 「我按了『列印』，頁面就變成一片空白。會不會是 Chrome 的問題？」我預期填「未註明」。

在 [`evals/evals.json`](example/issue-brief/evals/evals.json) 裡，每一題都有編號 `id`、給 Agent 的請求 `prompt`、供審閱者核對的預期結果 `expected_output`，以及輸入檔清單 `files`。這兩題的信件內容直接寫在請求裡，清單就留空。預期答案另外存放，避免在出題時先把答案告訴 Agent。

## 6. 用同一題做對照，再請使用者看結果

[Claude Code 的做法](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L163-L205) 是每一題都交給兩個子 Agent，讓它們各自處理同一個請求。其中一個會拿到草稿的路徑。另一個直接處理來信，不給它這個新 Skill，產出就成了**對照基準（baseline）**。如果要改的是既有 Skill，就在動手前先留一份舊版做對照。

Skill Creator 在新 Skill 的資料夾旁邊另開工作目錄。第一輪結果放在 `issue-brief-workspace/iteration-1/`，每一題底下再用 `with_skill/outputs/` 和 `without_skill/outputs/` 分別存放兩份產出。

趁兩個子 Agent 還在工作，Claude 會把預期結果拆成可以逐項核對的**檢查條件（assertions）**。以第二題來說，操作有寫「列印」嗎？有說頁面變成空白嗎？使用環境有填「未註明」嗎？如果兩份回報單都答對了，光憑這一題，還很難說草稿帶來多少幫助。

[審閱流程](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L221-L282) 會把每一項的判定和依據寫進 `grading.json`。Claude 執行 `eval-viewer/generate_review.py` 產生審閱頁。**Benchmark** 分頁彙整通過率、耗時和 token 用量。我則可以在 **Outputs** 分頁逐份看回報單、留下意見。沒有子 Agent 可用時，指引也提供了[直接在對話裡審閱的做法](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L420-L432)。

## 7. 找出讓 Agent 填錯的那一句，改寫它

假設用了草稿的兩份回報單，最後一行都寫「使用環境　Chrome」，我會在第二份回報單下方留言。

> 第二封信只在猜原因時提到 Chrome。我們還不知道客戶用的是哪個瀏覽器。

Claude 讀取 `feedback.json`，再把這則意見[整理成其他案例也適用的規則](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L292-L321)。如果一律不准填 Chrome，第一題又會錯。[修訂版](example/issue-brief/SKILL.md) 只改最後一條指示，把「信裡有提到」改成「客戶明確說自己用過」。

```markdown
--8<-- "skill-notes/01-how-anthropic-s-skill-creator-builds-a-skill/example/issue-brief/SKILL.md"
```

想直接比對兩版，可以在[範例目錄](example/README.md) 用 Python 3.10+ 執行 `python3 compare.py`。[比對程式](example/compare.py) 只讀取本機檔案，列出修改的文字和兩份預期回報單。這些答案是為教學撰寫的範例，這裡沒有實際呼叫 Claude 試跑。

接下來，Skill Creator 會把兩題連同對照組再跑一次，結果放進 `iteration-2/`。我還會多試一封信。「我在平板上按了『列印』，頁面變成一片空白。改用 Firefox 會有幫助嗎？」改得好的話，這次應該保留「平板」，略過 Firefox。每輪看完結果都可以再修訂，直到使用者滿意，或繼續改也沒有明顯幫助。

## 8. 另外檢查 Claude 什麼時候會選用這個 Skill

剛才我們直接把草稿路徑給了其中一個子 Agent。平常沒人提示，Claude 會自己選用它嗎？這時可以另外[測試 Claude 能否根據說明，在適當的時機選用這個 Skill](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L333-L404)。這個版本的指引請 Claude 先擬出 20 個日常請求。測試前，作者可以逐題調整問法，也可以更正「應選用」或「應略過」的標記。以下舉兩個例子。

- 「請把這串客服信件整理成給工程團隊的問題回報單。」預期選用。
- 「請根據這串客服信件回覆客戶，問他當時用哪個瀏覽器。」預期略過。

[測試腳本](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/scripts/run_eval.py#L35-L178) 會先把候選說明放進一個臨時的 Claude Code 命令，再看 Claude 在執行初期有沒有透過 `Skill` 或 `Read` 呼叫取用它。遇到無關的工具呼叫，測試也可能提早結束。[最佳化腳本](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/scripts/run_loop.py#L189-L235) 會比較幾種候選說明，Claude 可以把選出的版本寫回 `description`，讓使用者看改了什麼。如果 Claude 已選用這個 Skill，卻填錯瀏覽器，我會回頭看第 4 步寫的操作指示。

## 9. 打開套件，看看最後交出去的是什麼

依照[交付指引](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L408-L416)，環境裡有 `present_files` 工具時，Claude 會進行打包。[打包腳本](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/scripts/package_skill.py#L17-L104) 會先檢查檔案結構，再建立副檔名為 `.skill` 的 ZIP 壓縮檔，略過 Skill 根目錄下的 `evals/` 資料夾。

我在本機用這個版本的腳本打包修訂後的資料夾，再打開 `issue-brief.skill` 檢查。裡面只有一份 `issue-brief/SKILL.md`，逐一比對位元組，內容和修訂版完全相同。那兩封用來測試的信留在作者手邊。交給下一個人的，是我們從信裡學到的判斷方法。
