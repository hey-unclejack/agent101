# 19.（選讀）Pi 如何準備並驗證一次 Release

*Uncle Jack 的 Agent 筆記 · Pi `v1.7.0` · 資料查閱日期：2026-12-02 · 約 6 分鐘*

**Pi 的 release 流程可以用來了解軟體如何在發布前接受檢查；它不能說明 Agent 服務開始面對使用者後如何監控。** 這個區別很重要：可下載安裝的 coding agent，和線上提供服務的 Agent，需要相關但不同的營運計畫。

<!-- lesson-layer: plain -->

## Release 不只是「程式在我的電腦上能跑」

第 19 章討論的是 Agent 服務開始面對真實使用者後，要由誰觀察、看到什麼證據才能擴大使用範圍，以及團隊如何暫停或恢復服務。

Pi 提供了另一個值得參考的例子。這裡要發布的對象是 Pi 本身，也就是使用者會安裝的 coding-agent 軟體。它的 release 文件描述了如何先建立候選版本並檢查，再對外發布。簡單來說，團隊會在乾淨的地方檢查打包後的成品，而不只是確認它在原本組裝它的工作目錄中可以運作。

檢查完成後，系統會用版本標籤啟動自動發布流程。Pi 的文件說明了 npm 套件和 Nix 建置這兩條不同路徑，也規定要等公開套件確認可用後，才能更新最新版本公告。如果其中一個自動發布步驟失敗，應處理並重跑失敗的工作，而不是重做已經建立版本標籤的整個 release 流程。([Pi 在 commit `fb0fe823539f6d04850f6e34748c01f01f212e1f` 的 release 指引](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/.pi/skills/release.md)。)

我從中看到一個可以重複使用的想法：**分享前先檢查成品，確認每一條發佈路徑，並且事先想好部分失敗時如何處理。** 不過，Pi 的 release 指引不是某次 release 通過所有檢查的證據。它也沒有回答線上 Agent 回應變慢、答案品質變差或發生事故時該怎麼辦。這些仍是第 19 章的服務營運問題。

<!-- lesson-layer: advanced -->

## 跟著候選版本走到發佈管道

這篇案例的來源是 Pi 官方 release skill，固定在 commit [`fb0fe823539f6d04850f6e34748c01f01f212e1f`](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/.pi/skills/release.md)，也就是 `v1.7.0` 的 commit。我在 2026-12-02 查閱。它記錄的是一套流程；我沒有實際執行 release。

首先，文件要求建立尚未公開的本機 release 成品。它特別指出，要離開原始碼目錄測試，避免測試時不小心讀取開發者工作目錄裡的檔案。這個細節能抓出一種不明顯的錯誤：程式可能因為偷偷使用尚未打包進發布成品的依賴項或產生檔案，看起來可以運作。

接著，團隊會快速檢查 Node 和 Bun 版本的成品，例如能否啟動、顯示版本、列出模型與帳號，以及能否使用預定的供應商送出一次真實提示。Release script 也會執行專案檢查、測試，以及封裝後安裝檢查，再替 release 建立 tag。這樣既能檢查接近使用者實際安裝的成品，也能檢查原始碼專案本身。文件說，只有遇到已知的機器負載問題並取得核准時，才可以略過測試；這不是預設的捷徑。([Pi 在固定 commit 的 release 指引](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/.pi/skills/release.md)。)

接著，release script 會準備版本 commit 並推送 tag。依照文件描述，tag 會啟動自動化流程。npm 路徑會發布套件，確認公開的每個套件都能以 tag 上的版本取得，之後才更新 Pi 最新版本標記。另一條 Nix 路徑會建置 tag 對應的原始碼；只有建置成功，`stable` 管道才會前進。文件也說，Nix 建置失敗時，`stable` 會保留上一個版本。Tag 無法就地修正，因此文件建議在 main 分支修好問題，再放進之後的 release。([Pi 在固定 commit 的 release 指引](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/.pi/skills/release.md)；[Pi `v1.7.0` release](https://github.com/earendil-works/pi/releases/tag/v1.7.0)，查閱日期：2026-12-02。)

```mermaid
sequenceDiagram
    %% visual-id: pi-release-gates
    accTitle: Pi 文件中描述的 release 檢查與發佈路徑
    accDescr: 維護者建立尚未公開的候選版本，並檢查 Node 和 Bun 成品。若檢查通過，維護者會執行 Pi 的 release script；script 會在準備並推送版本 tag 前，執行專案檢查、測試和封裝後安裝檢查。Tag 會啟動 CI release 工作。接著兩條路徑並行：一條發布 npm 套件，再由 CI 確認 tag 對應的版本與套件檔案都能取得，才能更新 Pi 最新版本標記。只有 npm 發布或公告失敗，才進入文件記載的修復與重跑流程。另一條建置 tag 對應的 Nix 原始碼，只有成功才推進 stable 分支；失敗時保留先前的 stable 版本，將修正留待下一個 release。這是依來源重建的流程，不是 v1.7.0 實際執行紀錄。
    actor Maintainer as 維護者
    participant Local as 本機 release 建置
    participant Release as Release script
    participant CI as 發布自動化
    participant NPM as npm registry
    participant Marker as 最新版本標記
    participant Nix as Nix stable 管道
    Maintainer->>Local: 建立未公開的候選版本
    Local-->>Maintainer: Node 和 Bun 成品
    alt 快速檢查通過
        Maintainer->>Release: 跑專案檢查、測試與封裝安裝檢查；準備 release
        Release->>CI: 推送版本 tag
        Note over CI: Tag 啟動發佈工作
        par npm 發佈路徑
            CI->>NPM: 發布 tag 對應的套件版本
            CI->>NPM: 檢查 tag 對應的版本與套件檔案
            NPM-->>CI: 回覆套件是否可取得
            alt 套件已驗證
                CI->>Marker: 更新最新版本標記
            else 套件尚未驗證
                Note over Marker: 保留先前的版本標記
            end
        and Nix 發佈路徑
            CI->>Nix: 建置 tag 對應的原始碼
            alt Nix 建置成功
                CI->>Nix: 推進 stable 管道
            else Nix 建置失敗
                Note over Nix: 保留先前 stable；下一個 release 再帶入修正
            end
        end
        opt npm 發布或公告失敗
            Maintainer->>CI: 修正問題並重跑 npm 工作
            Note over CI: 不要為已推送的 tag 重跑 release script
        end
    else 快速檢查失敗
        Maintainer->>Local: 修正候選版本，通過檢查後再打 tag
    end
```

這個流程有不只一項成功條件。就算 tag 已經存在，發布工作也可能還在等候修復。npm 最新版本標記會等到套件可取得的檢查完成；Nix stable 分支則會等建置成功。和只勾選一個「完成」框相比，這些分開的關卡更清楚呈現 release 目前的狀態。它們也讓復原方式更明確：能修正後重跑的發佈工作就處理該工作；如果 tag 對應的原始碼本身需要修改，就留待下一個版本。

## 發布失敗不等於服務回復

Pi 的文件把兩種狀況區分開來：一種是套件發布工作失敗，讓 release 尚未公告；另一種是已經對使用者提供服務的版本出問題。前者是發佈自動化遇到問題。文件建議檢查失敗工作，修正後重跑該工作；不要為已推送的 tag 再建立第二次 release。

第二種情況屬於第 19 章：如果線上 Agent 造成傷害或停止服務，營運人員可能需要暫停服務，或恢復到上一個應用程式版本。Release pipeline 能產出軟體成品，但它本身不會判斷線上 Agent 是否有用、安全或可用。

還有一個證據界線要注意：release skill 告訴我維護者被要求怎麼做，卻沒有執行紀錄能證明 Pi `v1.7.0` 的每個步驟都實際通過，也不能證明 release 後沒有使用者問題。我可以根據原始碼分析關卡與復原方式，但不能把流程指示當成成功報告。

我會留下這個簡單結論：**讓 release 關卡看得見，檢查實際成品、確認每條發佈路徑，並規劃部分失敗時的處理方式。使用者開始依賴 Agent 後，還需要另外準備監控與復原計畫。**

## 參考資料

- Pi，[固定在 commit `fb0fe823539f6d04850f6e34748c01f01f212e1f` 的 release 指引](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/.pi/skills/release.md)，查閱日期：2026-12-02。
- Pi，[`v1.7.0` release](https://github.com/earendil-works/pi/releases/tag/v1.7.0)，發布日期：2026-11-27；查閱日期：2026-12-02。
- Google SRE，[Deployment Strategies for Product Launches](https://sre.google/sre-book/reliable-product-launches/)，查閱日期：2026-12-02；第 19 章引用它說明面向使用者的分階段發布，並非 Pi 流程的證據。
