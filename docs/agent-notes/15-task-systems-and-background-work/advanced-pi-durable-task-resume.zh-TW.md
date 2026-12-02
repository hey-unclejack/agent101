# 15.（選讀）Pi Durable 如何恢復一項任務

*Uncle Jack 的 Agent 筆記 · Pi Durable `v1.7.0` · 查閱日期：2026-12-02 · 約 6 分鐘*

Pi 的程式庫裡有一個仍在實驗階段的套件，名稱是 `@earendil-works/pi-durable`。這篇筆記會追蹤 README 中的一個小例子：提醒事項先等到指定時間，再送出通知。內容是根據 Pi Durable `v1.7.0` 的原始資料整理，不代表每個 Pi 應用程式都這樣運作。套件也提醒，API 在不同版本之間可能隨時變動。([Pi Durable `v1.7.0` README](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/README.md?plain=1#L1-L5))

<!-- lesson-layer: plain -->

## 等待時，不必一直讓任務執行

README 把這個提醒事項分成兩個階段。第一階段等到指定時間，第二階段送出提醒。兩者之間，任務會先記下之後要從哪裡繼續，接著停止執行程式碼。

我想弄懂的關鍵就在這個暫停。背景任務不一定要讓程式一直在迴圈裡查看時間。Pi Durable 可以記下任務正在等待的狀態，以及一個檢查點——在這個例子裡，就是之後要接著執行 `deliver` 階段。等待狀態保存後，這次任務執行就會結束；等待期間不會持續執行程式碼。([Pi Durable README，〈Sleeping and Waking Up〉，`v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/README.md?plain=1#L140-L164))

如果原本的程式結束了，保存的狀態只有在下一個程式開啟同一份持久儲存資料時，才能幫助任務恢復。README 說明，`MemoryStorage` 只把資料留在記憶體中；若要在程式重新啟動後保留工作階段，則可使用 SQLite 或 JSONL 儲存方式。因此，選擇哪種儲存方式，會影響系統能否實現它承諾的恢復能力。([Pi Durable README，〈Persist and Resume〉](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/README.md?plain=1#L115-L127)；[〈Storage〉](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/README.md?plain=1#L1020-L1028))

下面的時序圖依照文件描述的路徑整理。這不是我實際執行提醒程式的結果：範例中的 `notify()` 由宿主應用程式提供，README 沒有規定宿主如何送出通知。

```mermaid
sequenceDiagram
    %% visual-id: pi-durable-reminder-resume
    accTitle: Pi Durable 保存等待中的任務，並在後續程式中恢復
    accDescr: 宿主應用程式啟動一項提醒。Pi 任務執行器將等待狀態、期限與 deliver 檢查點寫入持久儲存。這次任務執行結束後，等待期間不會持續執行程式碼，因此程式可以停止。稍後啟動的程式開啟同一份儲存資料，並恢復執行器。執行器等到期限到達後呼叫 deliver。通知功能由宿主應用程式提供，接著執行器保存已完成的結果。
    participant Host as 宿主
    participant Store as 保存狀態
    participant Runner as Pi 執行器
    Note over Host: 第一個程式
    Host->>Runner: 啟動
    Runner->>Store: 保存等待與檢查點
    Note over Runner,Store: 執行結束。等待期間不跑程式碼。
    Note over Host: 稍後重新啟動
    Host->>Store: 開啟工作階段
    Host->>Runner: 恢復
    Runner->>Runner: 等待，再執行 deliver
    Runner->>Host: notify()
    Runner->>Store: 保存完成結果
```

本章主文的區分在這裡仍然適用：任務在背景等待，而保存的檢查點讓恢復成為可能。Pi 的實作替這些概念加上具體名稱，但不代表每一種任務系統都會用同一種方式運作。

<!-- lesson-layer: advanced -->

## 暫停時，Pi 保存了什麼

Pi Durable 把任務稱為 durable state machine（可保存狀態並在之後繼續的狀態機）。在提醒事項範例裡，`wait` 階段會呼叫 `runtime.sleepUntil(...)`，傳入期限與檢查點；檢查點的階段名稱是 `deliver`。Pi 會一起記錄等待資訊與檢查點。等待狀態保存完成後，這個階段就結束；任務不會讓函式持續執行到期限到達。

這個界線很重要，因為程式重新啟動後，一個階段可能會從頭開始執行。README 說明，等待之後要做的工作應放在下一個階段；下一階段需要的資料則透過檢查點取得。因此，`deliver` 是獨立的一步，而不是把等待之後的程式碼繼續放在 `wait` 裡。([Pi Durable README，〈Sleeping and Waking Up〉，`v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/README.md?plain=1#L140-L164))

檢查點不是提醒事項的最終結果，它記錄的是任務接下來要從哪裡繼續。程式重啟後，宿主會開啟同一份 SQLite 或 JSONL 工作階段，再呼叫 Pi Durable 的任務執行器 `harness.resume()`。這個執行器負責協調任務執行與排程。Pi 的排程器會啟用任務排程，並讓期限已到的等待中任務可以繼續執行。如果期限尚未到，排程器會繼續等待；若宿主取代了 Pi 內建的計時器，就必須自行提供喚醒機制。([Pi Durable `v1.7.0` 排程器](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/src/harness/scheduler.ts#L525-L534)；[保存與恢復](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/README.md?plain=1#L115-L127)；[計時器與宿主喚醒](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/README.md?plain=1#L164-L166))

這仍然只是單一套件的設計。把資料存在檔案裡，不代表宿主一定會準時喚醒任務；`MemoryStorage` 也無法在程式重新啟動後保留任務狀態。Pi 的文件展示了任務機制與儲存選項；宿主仍要負責選擇適合的儲存方式，並在執行環境有需要時喚醒任務執行器。([Pi Durable README，`v1.7.0` 的儲存後端](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/README.md?plain=1#L1020-L1028))

## 保存檢查點，不代表通知只會送出一次

範例中的 `deliver` 階段會等待 `notify(text)` 執行完，接著才寫入代表任務結束的 `completed` 結果。同一份 README 也說明，程式重新啟動後，階段會從頭執行。根據這兩點，我可以推想一個可能的故障空檔：宿主可能已成功送出通知，但程式在寫入完成狀態前就停止。任務恢復後，`deliver` 便可能再次呼叫通知功能。

這是根據文件記載的操作順序所做的推論，不是 Pi 實際發生故障的紀錄。範例沒有承諾通知一定只會送出一次。真實宿主需要自行處理重複副作用，例如讓通知請求可以安全重試，或辨認每則通知的識別碼。這和本章主文提醒的「重試可能會重複執行動作」是同一類問題。([Pi Durable README，`v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/README.md?plain=1#L140-L164)；[第 15 章：重試可能會重複執行動作](index.zh-TW.md))

閱讀一套聲稱能恢復任務的框架時，我會問三個問題：**它保存了什麼狀態？什麼會喚醒已保存的工作？下次檢查點保存前，哪些副作用可能已經發生？** Pi Durable `v1.7.0` 提供了一個可以檢視的答案；實驗階段的狀態與宿主需要承擔的責任，也提醒我這個答案有適用範圍。

## 參考資料

- Pi，[`@earendil-works/pi-durable` `v1.7.0` README](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/README.md)，查閱日期：2026-12-02。
- Pi，[`v1.7.0` 任務排程器原始碼](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/src/harness/scheduler.ts)，查閱日期：2026-12-02。
