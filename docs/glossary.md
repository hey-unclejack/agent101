# Glossary | 術語表

| Term | 中文說明 |
|---|---|
| Agent | 代理；能根據目標與觀察選擇行動的系統 |
| Agent Loop | 保留英文；Agent 反覆接收結果、選擇下一步並在完成或停止條件成立時結束的工作循環 |
| Autonomy | 自主性；系統自行決定行動的程度 |
| Orchestrator | 編排器；控制步驟、狀態與流程的元件 |
| Harness | 保留英文；負責協調模型與工具互動的 Agent 執行機制。工作階段、產品介面與執行環境的責任依架構而異 |
| Context Window | 上下文視窗；模型單次請求可使用的有限 token 空間，實際計算方式依模型與服務而異 |
| Context Compaction | 上下文壓縮；將較早的互動內容濃縮，以便在目前工作中繼續使用；摘要可能遺失細節 |
| Token | 保留英文；模型處理文字等輸入時使用的單位，不等同於單一中文字或單一英文單字 |
| Tool / Tool Calling | 工具／工具呼叫；讓模型請求外部程式執行操作 |
| Tool Schema | 工具輸入的結構描述（schema）；指出可傳入哪些欄位及其資料型態 |
| State | 狀態；目前任務執行所需的資料 |
| Memory | 記憶；跨步驟或跨執行保存的資訊 |
| Skill | 保留英文；可重複使用的任務指示與相關資源組合，是否能載入及執行依 Agent 用戶端而異 |
| Progressive Disclosure | 漸進式揭露；依任務需要，先提供簡短說明，再載入完整指示或其他參考資源 |
| Planning | 規劃；將目標拆成可執行步驟 |
| ReAct | Reasoning + Acting；推理與行動交替的模式 |
| RAG | Retrieval-Augmented Generation；檢索增強生成 |
| HITL | Human-in-the-Loop；流程中由人類審核或核准 |
| Guardrail | 防護機制；限制系統行為與權限的控制 |
| Observability | 可觀測性；理解系統執行狀態與問題的能力 |
| Evaluation | 評估；以測試與指標衡量系統品質 |
| Multi-Agent | 多代理；多個 Agent 分工或協作 |
| Subagent | 子 Agent；由另一個 Agent 委派子任務的 Agent，實際上下文與控制方式依實作而異 |
| Prompt Injection | 提示注入；不可信內容試圖操控模型指令 |
