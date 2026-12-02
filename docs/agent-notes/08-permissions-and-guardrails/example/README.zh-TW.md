# 權限與防護：在執行工具前檢查

程式先檢查預先準備的請求，再決定是否執行工具。收藏搜尋可以直接執行。模擬申請需要你確認。程式也有寄信函式，但政策會拒絕寄信請求。

## 取得範例

將 [permissions.py](permissions.py) 和 [test_permissions.py](test_permissions.py) 存在同一個資料夾，也可從 [GitHub 範例目錄](https://github.com/hey-unclejack/agent101/tree/main/docs/agent-notes/08-permissions-and-guardrails/example) 取得。

## 執行與確認

需要 Python 3.10 以上，使用標準函式庫。無須安裝套件、建立帳號、設定金鑰或連網。

```bash
python3 permissions.py
```

在程式詢問時輸入 `yes`，會印出 `Fictionally submitted`。再次執行並輸入 `no`，程式會顯示未送出。兩次執行都會因政策而拒絕寄信。

```bash
python3 -m unittest -v
```

測試會驗證搜尋、核准、拒絕、未知操作，以及無效政策下的處理。

## 限制

職缺和申請都是虛構的，程式沒有聯絡任何雇主，也沒有呼叫模型。終端機詢問展示的是執行前的確認步驟。它沒有驗證身分或處理正式服務的授權。
