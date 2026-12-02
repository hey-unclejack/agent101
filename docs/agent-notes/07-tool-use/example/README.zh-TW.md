# 工具使用：本機求職小幫手

程式會依序執行兩個唯讀操作：搜尋收藏職缺，再查詢指定職缺的申請期限。這兩項請求是預先準備的資料。程式會實際分派和查詢兩筆虛構職缺。

## 取得範例

將 [tool_use.py](tool_use.py) 和 [test_tool_use.py](test_tool_use.py) 存在同一個資料夾。也可以從 [GitHub 範例目錄](https://github.com/hey-unclejack/agent101/tree/main/docs/agent-notes/07-tool-use/example) 取得。

## 執行與確認

需要 Python 3.10 以上，使用標準函式庫。無須安裝套件、建立帳號、設定金鑰或連網。

在存放檔案的資料夾執行：

```bash
python3 tool_use.py
```

程式會列出 `search_saved_jobs` 與 `get_application_deadline`。第一個結果是位於台北的 Northstar Books 客服職缺，第二個結果列出的申請期限是 `2027-12-15`。

```bash
python3 -m unittest -v
```

測試會檢查兩個工具，以及未知工具、格式不正確的參數、查不到的職缺和空白搜尋字詞。

## 限制

職缺存放在程式記憶體中。這個範例說明應用程式如何根據名稱分派工作，沒有呼叫模型、連接求職網站、儲存或送出申請。權限與人工確認留在第 8 章處理。
