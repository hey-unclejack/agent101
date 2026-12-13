# 動手做一個起草文件的 Skill

<!-- lesson-layer: plain -->

> 請把週五的筆記整理成一頁，交給圖書館主管。我們需要主管決定東館的邀請函能不能寄。

我手上已經有一份[週報](../04-building-a-weekly-update-skill/index.md)。上面寫了 Mei 確認過櫃檯服務時間，Jo 寫好了初稿，Lin 打算去檢查無階梯通道。為什麼還要再寫一份文件？

主管得回答一個問題。**通道檢查通過後，團隊就可以寄出邀請函嗎？** 如果把這句話埋在進度報告的最後面，主管讀完，回一句「謝謝大家更新進度」，這件事可能就擱著了。

我會把問題擺在最前面，再交代主管做決定需要的事實、還得滿足的條件，以及點頭之後團隊打算做什麼。

## 我想讓主管看見的兩個空白

團隊平常寫這種決策摘要，都會填上誰負責、何時要完成。看過筆記，很容易順手填上 Jo 和週一。

Jo 負責的是寫初稿。週一要去現場的是 Lin。這兩件事都沒交代邀請函由誰寄、何時寄。我會把這兩個問題留給主管。誰來寄？要在哪一天寄出？

這就是我喜歡用模板的原因。即使原始資料漏了幾件事，模板每次都會問到。起草的人也有地方寫下還缺哪些資訊。一份排版漂亮、期限卻是猜來的文件，還不如一份能讓主管一眼看出缺了什麼的草稿。

如果只需要傳一則簡短的訊息，我大概直接問就好。好幾個團隊都得送件給同一位主管時，用同一份模板，主管就不用每次都找半天才知道該決定什麼。審稿的人還是得確認，原本在請示的事，有沒有被寫成已經核准。

<!-- lesson-layer: advanced -->

## 1. 把版面和寫作指示分開

先建一個 `decision-brief` 資料夾。把每次都要照著做的步驟寫進 `SKILL.md`，把文件的架構放在 `assets/brief-template.txt`。產出文件時會用到的模板，就屬於 [Agent Skills 規格裡的靜態資源](https://agentskills.io/specification)。

我希望負責排版的人想挪動一個段落時，只需要改一個地方。Skill 可以交代各欄該怎麼填，再請 Agent 照模板裡的欄位順序撰寫。

這份[模板](example/decision-brief/assets/brief-template.txt) 裡，每個以錢字號開頭的字都標出一個待填的位置。這是這次練習採用的標記方式。

```text
--8<-- "skill-notes/05-building-a-document-drafting-skill/example/decision-brief/assets/brief-template.txt"
```

填之前先讀一遍欄位名稱。「請主管決定的事」要寫成問題。「前提條件」交代哪些事得先完成。負責人和期限都屬於「核准後的下一步」。看清楚這層關係，就知道不能從別的工作借個日期來填。

## 2. 交代 Agent 何時要讀模板

我在 [Skill 檔案](example/decision-brief/SKILL.md) 裡寫明相對路徑，也交代找不到模板時該怎麼辦。[Skill Creator 指引](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L73-L98) 建議在主要指示裡指出任務需要哪些資源。[撰寫指南](https://agentskills.io/skill-creation/best-practices) 也舉例說明，對產出格式有要求時，怎麼把格式寫清楚。資料核對於 2026-12-13。

```markdown
--8<-- "skill-notes/05-building-a-document-drafting-skill/example/decision-brief/SKILL.md"
```

這裡可能缺兩種東西，處理方式不同。少了模板，我無法保證符合慣用格式，會先請對方提供檔案。模板在手上，筆記卻沒提到負責人，我還是能先交一份有用的草稿，把問題留下來等人確認。

## 3. 逐欄找出能填的內容

這次回到週五原本的工作紀錄。上一章最後提到的「提早檢查」只是假設。Agent 收到請求時，手上有這份[專案筆記](example/project.txt)。

```text
--8<-- "skill-notes/05-building-a-document-drafting-skill/example/project.txt"
```

我會先把資料分成四組。

1. **請示事項。** 團隊希望取得有條件的核准。保留問句，也保留條件。
2. **事實依據。** 服務時間確認了，初稿也有了。這兩件事都無法代替主管做決定。
3. **前提條件。** Lin 打算週一去走一趟，檢查結果還不知道。
4. **工作交接。** 接下來打算寄出邀請函。我沒有依據把工作派給寫初稿的人，也不能把檢查日當作寄信期限。

這就是我會拿給主管看的[草稿](example/draft.txt)。

```text
--8<-- "skill-notes/05-building-a-document-drafting-skill/example/draft.txt"
```

「寄出東館邀請函」放在這裡，讀的人看得到上面的「核准後的下一步」。如果有人只抄這一行去建待辦，得把條件一起帶過去。這個 Skill 的工作到起草就結束了。

## 4. 分兩次檢查文件

我把剛剛的選擇存成一份[欄位對照檔](example/fields.json)。模板裡每個名稱都有對應的值。那兩個還沒有答案的問題，我也特地寫進去了。對照檔少了一筆，代表起草時漏填了一欄。

在[範例目錄](example/README.md) 用 Python 3.10 以上版本執行 `python3 render.py`。[產生文件的程式](example/render.py) 會把提供的值填進真正的模板，再和存好的草稿比對。它還會從副本中刪除 `owner` 這一筆，確認少填一欄就會中斷。這項檢查用的是 Python 的[模板替換功能](https://docs.python.org/3.10/library/string.html#template-strings)。

這個本機測試只檢查文件怎麼組合。對照檔由人填寫，執行時不會呼叫模型。程式放在 Skill 資料夾外，重用這個 Skill 時只需要指示和模板。

接著把填好的文件拿回去對照專案筆記。假設把對照檔和草稿裡的負責人都改成 Jo，兩份檔案依然一致。可是筆記裡有哪一句話說 Jo 接下了寄信的工作？一句也沒有。這就是值得花時間做[人工審查](https://agentskills.io/skill-creation/evaluating-skills) 的地方。

## 5. 只改一個事實，看看其他欄位會不會跟著變

多給 Agent 一句話。「Jo 答應等主管核准、通道檢查也通過後，就負責寄出邀請函。」

我預期負責人那一欄會填上 Jo，期限仍然要問。主管核准和通道檢查都還是前提。如果草稿這時出現「週一寄出」，就表示這個 Skill 還沒辦法把日期和對應的工作配對。

我會把這個測試和模板一起保存。以後改了 Skill，再試一次，就知道它能不能補上一個空白，同時保留另一個還沒有答案的問題。
