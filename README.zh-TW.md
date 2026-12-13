# Agent 101 | Uncle Jack 的 Agent 筆記

[English](README.md)

Agent Notes 是 Agent 101 的雙語系列，共 20 章，介紹 AI Agent 如何運作與實作。每章先用白話說明觀念，再透過圖表或可執行的範例拆解實作。部分章節另有選讀，可以對照固定版本的 Pi 等專案原始碼。

## 從第 1 章開始

- [第 1 章　什麼是 Agent？](https://hey-unclejack.github.io/agent101/zh-TW/agent-notes/01-what-is-an-agent/)
- [Agent Notes 大綱與選讀清單（英文）](docs/agent-notes/outline.md)
- [Skill Notes 大綱（英文）](docs/skill-notes/outline.md)

想動手寫程式，可以從[呼叫一次模型](docs/agent-notes/05-making-a-model-call/example/README.zh-TW.md)開始，也可以先跑[本機工具範例](docs/agent-notes/07-tool-use/example/README.zh-TW.md)，無須呼叫模型或設定 API key。最後的[整合專題](docs/agent-notes/20-integrated-agent-capstone/index.zh-TW.md)以求職 Agent 串起模型循環、唯讀搜尋和使用者確認。

## 專案結構

| 路徑 | 內容 |
| --- | --- |
| [docs/agent-notes/](docs/agent-notes/) | 英文原文、繁體中文譯文與各章範例 |
| [docs/skill-notes/](docs/skill-notes/) | 系列大綱與 Agent Skill 實作導讀 |
| [mkdocs.yml](mkdocs.yml) | 網站導覽及語言設定 |

## 本機預覽

在專案根目錄執行以下指令。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
mkdocs serve
```

開啟[本機網站](http://127.0.0.1:8000/agent101/)。要確認網站能以嚴格模式建置，可執行以下指令。

```bash
mkdocs build --strict
```

## 授權

本站原創的網站程式與可執行範例採 [MIT 授權](LICENSE)，著作權人為 heyunclejack（2026）。

文章、翻譯、圖表與圖片不在此 MIT 授權範圍內。轉載或改作第三方資料時，須遵循來源的原授權，並依其規定保留署名和相關聲明。附上參考連結不等於取得使用許可。
