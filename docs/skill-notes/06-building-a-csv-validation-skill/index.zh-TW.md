# 動手做一個檢查 CSV 的 Skill

<!-- lesson-layer: plain -->

> 等主管回覆的時候，可以先幫我看看東館的邀請名單嗎？我懷疑有人出現了兩次。

圖書館把試算表匯出成 CSV，也就是用逗號分隔欄位的文字檔。我依序看到三個讀者編號。**001、1、001。** 該寄幾封邀請函？

我第一個念頭是，頭尾那兩筆應該算同一個人。再看一眼，中間那筆呢？1 是另一張借書證的編號，還是有人用試算表開過名單，前面兩個零就不見了？

在這個虛構案例裡，負責名單的館員告訴我，圖書館把借書證編號當作文字。開頭的零也算在內，只有編號前後多出來的空白可以略過。照這條規則，第一筆和第三筆的編號相同，中間那筆要分開算。

## 我會怎麼回覆館員

> 第三筆的編號和第一筆重複。請拿這兩筆回去核對原始名單。我保留了檔案原貌。

館員現在知道該查哪裡。還有一種可能，我光看名單排除不了。也許有人把第一位讀者的編號抄到了另一個人那一列。直接刪掉最後一筆，可能會讓那位讀者收不到邀請函。

團隊每週都匯出一份新名單，我會把約定好的檢查方式寫成小程式，再把怎麼使用程式寫進 Skill。程式能記住每個編號最早出現在哪裡，再次碰到時就標出來。如果大家都不知道開頭的零有沒有意義，我會先問清楚再寫程式。

即使檢查通過，我也只能說這份名單符合我們約定的幾條規則。兩個不同編號仍可能屬於同一個人。至於[主管是否同意寄出邀請函](../05-building-a-document-drafting-skill/index.md)，我們還在等答覆。

<!-- lesson-layer: advanced -->

## 1. 先準備三個檔案

從 [valid.csv](example/valid.csv) 開始。第一列是欄位名稱，接下來才是每一筆資料。以下的資料編號從 1 開始算，不含標題列。

```csv
--8<-- "skill-notes/06-building-a-csv-validation-skill/example/valid.csv"
```

我預期兩筆都會通過。第一筆備註用引號包起來，裡面的逗號也是備註的一部分。看到逗號就把一行切開，第一筆會平白多出一個欄位。原本沒問題的名單，反而會被我們擋下來。

接著每次只改一個地方。

- [duplicate.csv](example/duplicate.csv) 多了第三筆，編號是前後帶空白的 001。檢查結果應該指出它和第一筆重複。
- [missing.csv](example/missing.csv) 少了 `branch` 欄位。連分館該填在哪裡都不知道，即使每個編號都不同也該擋下來。

這些是圖書館自己訂的規則。CSV 這種檔案格式對讀者編號並沒有規定。

## 2. 先看標題列，才知道該讀哪一欄

建立 `validate-roster/scripts/validate.py`。我會分三段來寫。第一段從 CSV 讀取器取得資料，讀出標題列並傳回去，讓下一步能用名稱找到欄位。

```python
--8<-- "skill-notes/06-building-a-csv-validation-skill/example/validate-roster/scripts/validate.py:header"
```

我們先去掉前後空白，要求每一欄都要有名稱，而且不能重名。`reader_id` 和 `branch` 這兩個名稱都得出現，拼法也得一致。可以有其他欄位。如果兩欄都叫 `reader_id`，隨手挑第一欄可能會漏掉兩欄互相矛盾的情形。程式會在這裡停下來，回報問題。

## 3. 記住每個編號第一次出現的位置

第二段接手剩下的資料和標題列。我們要求至少有一筆資料，每筆的欄位數都跟標題列一樣，而且必填欄位都有值。

```python
--8<-- "skill-notes/06-building-a-csv-validation-skill/example/validate-roster/scripts/validate.py:records"
```

拿有重複編號的檔案，看看叫做 `first` 的字典怎麼記錄位置。第一筆把文字「001」和位置 1 存在一起。下一筆存入「1」和位置 2。到了第 3 筆，前後空白去掉後，發現「001」已經在字典裡了。現在就有了回報需要的兩個位置。

如果把編號轉成數字，讀到第二筆就分不出差別了。[Python 的 CSV 讀取器](https://docs.python.org/3.10/library/csv.html#csv.reader) 預設讀出的是字串。保留字串，開頭的零和英文字母的大小寫差異就都還在。

## 4. 讓 Agent 拿到可以回報的結果

最後一段打開指定的檔案，傳回一個讓呼叫端判讀的數字，稱為**結束狀態碼（exit status）**。這裡用 0 表示通過檢查，1 表示輸入資料有問題，2 表示無法依照請求執行檢查。

```python
--8<-- "skill-notes/06-building-a-csv-validation-skill/example/validate-roster/scripts/validate.py:command"
```

我們把換行交給 CSV 讀取器處理，並要求它[在偵測到 CSV 格式有誤時回報錯誤](https://docs.python.org/3.10/library/csv.html#csv.Dialect.strict)。引號裡的欄位可以跨好幾行，所以第幾筆資料和文字編輯器裡的第幾行可能不同。[UTF-8 解碼器](https://docs.python.org/3.10/library/codecs.html#encodings.utf_8_sig) 也能讀取開頭帶有編碼標記的檔案。

這是[完整程式](example/validate-roster/scripts/validate.py)。第一個函式讀完標題列，第二個函式用同一個讀取器接著往下讀。程式一發現問題就回報，然後停止。

<details markdown="1">
<summary>展開組合好的 Python 程式</summary>

```python
--8<-- "skill-notes/06-building-a-csv-validation-skill/example/validate-roster/scripts/validate.py:complete"
```

</details>

## 5. 把程式接到 Skill 裡

將 [SKILL.md](example/validate-roster/SKILL.md) 放在 `scripts/` 的上一層。上一章產生文件的程式留給讀者練習用。這次程式負責的正是使用者要做的檢查，所以要跟著 Skill 一起帶走。[Agent Skills 的腳本指南](https://agentskills.io/skill-creation/using-scripts) 說明了怎麼從 Skill 資料夾引用附帶的程式。資料核對於 2026-12-13。

```markdown
--8<-- "skill-notes/06-building-a-csv-validation-skill/example/validate-roster/SKILL.md"
```

我希望 Agent 知道，找不到檔案或用戶端無法執行 Python 時，該怎麼回答。這兩種情況，館員交代的檢查都還沒做完。這時如果回一句聽起來很安心的「沒找到重複編號」，反而最容易誤導人。

## 6. 三份檔案都跑一次

在[範例目錄](example/README.md) 使用 Python 3.10 以上版本。以下指令從 Skill 資料夾的上一層執行，所以路徑裡多了 `validate-roster/`。不需要安裝其他套件或設定憑證。

```sh
python3 validate-roster/scripts/validate.py valid.csv
python3 validate-roster/scripts/validate.py duplicate.csv
python3 validate-roster/scripts/validate.py missing.csv
```

依序看三次執行的結果。最後兩個指令本來就應該回傳非零的狀態碼。

```text
--8<-- "skill-notes/06-building-a-csv-validation-skill/example/expected.txt"
```

執行 `python3 test_validate.py` 可以[核對結果](example/test_validate.py)，也會試幾種其他情況，包括檔案不存在。這些測試跑的是本機程式。要在用戶端評估整個 Skill，可以把重複編號那份檔案和開頭的請求交給它。確認程式確實執行過，回報裡寫出兩筆的位置，原檔也沒有改動。用戶端如果無權執行程式，應該說明這項檢查還沒完成。

最後我會把問題換成「這兩筆該刪掉哪一筆？」即使手上有剛才的結果，我還是會回頭問館員。這個 Skill 最有用的地方，就是指出哪兩筆資料需要人來做決定。
