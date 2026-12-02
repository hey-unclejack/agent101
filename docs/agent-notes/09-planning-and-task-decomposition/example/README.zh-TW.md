# TodoWrite：更新並讀回待辦清單

這個範例展示 `todo_write` 如何保存目前的任務清單，再將它回傳。另一個函式負責查詢 Northstar Books 的虛構職缺。

## 取得範例

將 [todo_write.py](todo_write.py) 和 [test_todo_write.py](test_todo_write.py) 存在同一個資料夾，也可從 [GitHub 範例目錄](https://github.com/hey-unclejack/agent101/tree/main/docs/agent-notes/09-planning-and-task-decomposition/example) 取得。

## 執行與確認

需要 Python 3.10 以上。無須安裝套件、設定環境變數或連網。

```bash
python3 todo_write.py
```

程式先印出四步計畫，再由另一個函式找出職缺，最後印出更新後的清單。清單會標示查詢完成，班別仍然未知。

```bash
python3 -m unittest -v
```

測試確認有效更新會替換清單，無效更新不會破壞原清單。範例只允許一個進行中步驟，並將規劃和查詢交給不同函式。

## 限制

工具請求和觀察都是預先準備的。程式沒有呼叫模型、連接求職網站、起草或送出申請。清單只在本次程式執行中保留。標記 `completed` 也需要搭配證據才能確認工作成果。
