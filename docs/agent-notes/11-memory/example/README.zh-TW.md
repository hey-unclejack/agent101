# Northstar 記憶儲存範例

這個本機元件示範如何保存使用者確認過的偏好，讓它能在另一個指令中取回，也能
修正或刪除。範例只操作儲存資料，沒有呼叫模型，也不會判斷一則自然語言請求
是否與保存的資訊有關。

## 需求

- Python 3.10 或更新版本
- 不需要第三方套件、API key 或網路連線

## 執行

從[範例目錄](https://github.com/hey-unclejack/agent101/tree/main/docs/agent-notes/11-memory/example)
取得 [`memory_store.py`](memory_store.py) 和 [`test_memory_store.py`](test_memory_store.py)，
存到同一個資料夾。在該資料夾開啟終端機，於 macOS 或 Linux 的同一個 shell
依序執行以下指令。第一道指令先建立暫存資料夾，供新資料庫使用。程式接著保存一項
使用者請 Northstar 記住的偏好。

```bash
DEMO_DIR=$(mktemp -d)
DB_PATH="$DEMO_DIR/northstar-memory.sqlite3"
python3 memory_store.py --db "$DB_PATH" remember \
  --user demo-user \
  --key work_hours \
  --value "daytime preferred" \
  --source "user explicitly asked Northstar to remember this preference"
```

預期輸出如下。

```text
Saved memory: work_hours
```

再執行另一道指令取回剛才的紀錄。

```bash
python3 memory_store.py --db "$DB_PATH" recall \
  --user demo-user \
  --key work_hours
```

輸出會包含保存的值、來源及更新時間。時間是執行時所產生的。

要修正紀錄，可用同一組使用者和 key 再執行 `remember`，並提供新的值和來源。
要刪除紀錄，執行下列指令。

```bash
python3 memory_store.py --db "$DB_PATH" forget \
  --user demo-user \
  --key work_hours
rm -r "$DEMO_DIR"
```

這個暫存資料夾讓操作過程和其他範例資料隔開。最後一行會移除該資料夾及其中的
資料庫檔案。

## 驗證

在同一個資料夾執行測試。

```bash
python3 -m unittest -v
```

測試會確認另一個指令程序能取回保存項目、不同使用者無法取回彼此的紀錄、修正後會
替換目前的值與來源，以及 `forget` 能移除紀錄。

## 限制

指令會直接指定記憶的 key。範例沒有語意搜尋、模型推論或完整的 Agent。資料庫沒有
登入、加密、到期規則或正式環境的多使用者控制。`user_id` 在這裡是用來限定查詢
範圍的欄位。
