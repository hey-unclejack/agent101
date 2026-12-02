# Northstar MCP 職缺搜尋範例

這個本機範例示範 MCP client 如何探索並呼叫另一個 server 程序所提供的工具。
Server 會搜尋程式裡的虛構 Northstar Books 職缺。過程中不會連線到求職網站或
呼叫語言模型。

## 需求

- Python 3.11 或更新版本
- MCP Python SDK `2.3.0`
- 不需要帳號、API key、網路服務或模型存取權限

## 安裝

從[範例目錄](https://github.com/hey-unclejack/agent101/tree/main/docs/agent-notes/17-mcp-and-external-capabilities/example)
取得 [`mcp_job_demo.py`](mcp_job_demo.py) 和 [`requirements.txt`](requirements.txt)，
存到同一個資料夾。在該資料夾開啟終端機，建立並啟用虛擬環境，再安裝指定版本的
套件。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

如果使用 Windows PowerShell，請用 `py -3 -m venv .venv` 建立虛擬環境，
執行 `.venv\Scripts\Activate.ps1` 啟用後再安裝套件。

## 執行

```bash
python mcp_job_demo.py
```

Client 會以 server 模式啟動同一個檔案作為子程序，列出可用的 MCP 工具，再呼叫
`search_jobs` 搜尋台北職缺。預期輸出如下。

```json
[
  {
    "title": "Bookshop Operations Assistant",
    "city": "Taipei",
    "schedule": "day shift"
  },
  {
    "title": "Editorial Assistant",
    "city": "Taipei",
    "schedule": "hybrid"
  }
]
```

## 驗證

程式以狀態碼 0 結束，並印出上面兩筆台北的範例職缺。如果 server 的工具清單沒有
`search_jobs`，或工具回報錯誤，程式會以錯誤結束。

## 限制

這個範例透過標準輸入與輸出（stdio）實際交換 MCP 訊息，資料則是存在記憶體中的
虛構職缺。範例範圍是本機協定交換，沒有模型選擇工具、遠端託管、身分驗證、
使用者核准或即時求職網站結果。
