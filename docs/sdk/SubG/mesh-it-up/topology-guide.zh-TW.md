# Mesh 拓撲與 Ping 指南 { #mesh-topology-and-ping-guide }

MiuTool 的 **Topology** 分頁會繪製執行中 MIU mesh 的即時樣貌：
每一台裝置、其 parent 是誰、哪些 router 彼此能夠收到對方，以及
每條連結的品質如何。在進行 [OTA 作業](OTA-guide.md)之前或之後，這是回答下列問題最快的方式：
*「我的節點是否全部都加入了？」*、*「哪個
節點是薄弱環節？」*，以及*「Leader 是否仍能連到那個遠端角落？」*

此操作不會對網路寫入任何資料。掃描只會讀取：在正式運作的 mesh 上隨時執行都很安全。

```mermaid
flowchart LR
    A["PC Tool"] -->|"UART"| B["Attached FTD<br/>(Leader or Router)"]
    B -->|"Thread diagnostics"| C["Every router<br/>and every child"]
    C --> D["Topology graph<br/>+ device table"]
```

---

## 1. 先決條件 { #1-prerequisites }

**所連接的裝置必須是 Leader 或 Router。** 掃描會使用 Thread
mesh-diagnostic command，而只有完整的 router 才能執行這些 command。睡眠中的 child
（MTD）無法執行——請將工具連接到 FTD。

**韌體必須包含 mesh diagnostics。** 下列兩個巨集在隨附的範例中都已啟用，
因此未修改的 `miu-ftd` 編譯結果可直接使用：

```c
/* examples/sub-g/mesh-it-up/miu-ftd/include/app_miu_config.h */
#define OPENTHREAD_CONFIG_TMF_NETDIAG_CLIENT_ENABLE   1
#define OPENTHREAD_CONFIG_MESH_DIAG_ENABLE            1
```

若在自訂編譯中將它們關閉，**Scan** 將找不到任何裝置，且 System
Log 會顯示此訊息：

```
[!!] this firmware has no 'meshdiag' command — rebuild the FTD with OPENTHREAD_CONFIG_MESH_DIAG_ENABLE=1
```

---

## 2. 執行掃描 { #2-running-a-scan }

<div align="center">
<img src="picture/topology-overview.jpg" width="800" alt="Topology 分頁">

<em>圖 1：掃描前的 Topology 分頁——上方為工具列，左側為圖形，
右側由上而下依序為 Devices 表格、Node details 與 Ping 面板</em>
</div>

1. 在視窗頂端選擇 **COM Port** 與 **Baud Rate**，然後點選
   **Connect**。儀表板應顯示 **Device Role: LEADER**（或 ROUTER）
   以及 **Network State: Attached**。
2. 開啟 **Topology** 分頁——它是第一個分頁。
3. 點選 **Scan**。

掃描執行期間，工具列右端的狀態文字會回報進度，
結束後會顯示摘要，例如 `142 nodes (7 routers)  38.4s`。
圖形、**Devices** 表格與 ping 目標清單會同時填入——
圖 3 顯示對 65 台裝置的 mesh 完成掃描後的同一個分頁。

掃描分三個階段執行，可在 System Log 中以 `[phase0]`、
`[phase1]`、`[phase2]` 看到：

| 階段 | 收集內容 |
| :--- | :--- |
| **phase 0** | 所連接的裝置本身：狀態、RLOC16、bin type、韌體版本，以及它自己的鄰居。 |
| **phase 1** | 整體拓撲：每個 router、每條 router 對 router 的連結，以及每條 parent-child 連結及其連結品質。 |
| **phase 2** | 對每個 router 各查詢一次 bin type 與韌體版本，並取得每個 router 的 child table（每個 child 的 MAC 即來自此處）。 |

在大型 mesh 上，phase 2 是最慢的部分。若您只需要網路的樣貌，
請在 **Options** 選單中關閉 **router details**——掃描時間會縮短到原本的一小部分。

---

## 3. 閱讀圖形 { #3-reading-the-graph }

### 3.1 圖例 { #31-legend }

圖例位於圖形的左下角。它包含各角色的顏色
**以及每個角色的即時台數**、連結品質對照，以及裝置總數，
因此匯出的圖片本身就能自我說明。

<div align="center">
<img src="picture/topology-legend.jpg" width="260" alt="Topology 圖例">

<em>圖 2：圖例，顯示掃描到每種角色的裝置數量</em>
</div>

**節點。** 顏色代表 Thread 角色；大小也跟隨角色——Leader 是
最大的圓，其次是 router，再來是 child。

| 顏色 | 角色 |
| :--- | :--- |
| 紅色 | Leader |
| 藍色 | Router |
| 綠色 | Child（睡眠中的 child 顏色相同——是否睡眠顯示在 **Mode** 欄，而不是圓點上） |

**連結。** **實線**代表 router 對 router 的連結；**虛線**代表
parent-child 連結。顏色為 OpenThread 的連結品質，也就是接收端
對連結餘裕（link margin）所做的分級（0–3）：

| 顏色 | 連結品質 | 意義 |
| :--- | :--- | :--- |
| 灰色 | lq3 | 良好——一般情況，刻意採用不顯眼的顏色使其不搶眼 |
| 琥珀色 | lq2 | 普通 |
| 紅色 | lq1 | 不佳——這些是值得檢視的連結 |
| 深灰色 | lq0 | 未知／未量測 |

健康的 mesh 幾乎全是灰色。只有在有值得調查之處才會出現顏色。

> router 對 router 連結的兩端會各自獨立分級，
> 且兩者的分級常常不同。將游標移到連結上可同時看到兩端的分級，
> 若有收集到 RSSI 也會一併顯示。

### 3.2 瀏覽操作 { #32-moving-around }

| 操作 | 結果 |
| :--- | :--- |
| 滑鼠滾輪 | 放大／縮小 |
| 拖曳空白處 | 平移 |
| 拖曳節點 | 移動該節點；開啟 **physics** 時，其鄰居會跟著移動，圖形會再次穩定下來 |
| 將游標移到節點上 | 顯示提示框，包含 RLOC16、角色、MAC、bin type、韌體版本、mode |
| 將游標移到連結上 | 顯示提示框，包含兩端各自的連結品質，若有收集則含 RSSI |
| 點選節點 | 在 **Node details** 中顯示完整詳細資料，且圖形會淡化除該節點及其連結對象以外的所有項目 |
| 點選空白處 | 取消所有淡化 |

**Fit** 會縮小檢視，直到整個網路都顯示在畫面上，且不移動任何項目。
**Reset layout** 會從頭重新擺放每個節點，並捨棄您拖曳過的任何節點位置。
執行掃描時會自動執行這兩項動作。

<div align="center">
<img src="picture/topology-focus.jpg" width="800" alt="已選取單一節點">

<em>圖 3：包含 65 台裝置的 mesh，已選取 router 0xd000——其連結保持亮起，
其餘則淡化，且 Node details 會在右側填入內容</em>
</div>

---

## 4. 工具列 { #4-toolbar }

### 4.1 Options { #41-options }

共六個開關，皆為選用。前三個會讓掃描收集更多資料，
因此耗時較長；後三個僅影響顯示，沒有額外成本。

| 開關 | 預設 | 效果 |
| :--- | :--- | :--- |
| **router details** | 開 | 對每個 router 各做一次診斷查詢：bin type 與韌體版本。若要快速、僅取得樣貌的掃描，請關閉。 |
| **ip6 addrs** | 開 | 收集每台裝置的 IPv6 位址。Ping 會以 mesh-local EID 為目標；若未開啟，ping 會退而使用 RLOC 位址。 |
| **router RSSI** | 開 | 對每個 router 額外查詢一次其 neighbour table，為 router 對 router 的連結加上 RSSI。Child 連結本身已帶有 RSSI。 |
| **link signal** | **關** | 在每條連結上印出連結品質與 RSSI。在數百條連結上各顯示一個數字，是造成畫面雜亂最大的單一來源，因此預設為關閉——提示框中已有這些資訊。 |
| **focus links** | 開 | 點選裝置時，淡化除該裝置及其連結以外的所有項目。 |
| **physics** | 開 | 讓圖形保持彈性。關閉後可手動擺放節點，且節點會停留在您放下的位置。 |

<div align="center">
<img src="picture/topology-options.jpg" width="420" alt="Options 選單">

<em>圖 4：Options 選單</em>
</div>

### 4.2 Role 與 Search { #42-role-and-search }

**Role** 會將檢視縮小到單一角色（`leader`、`router`、`child`、
`sleepy-child`）。**Search** 可比對 RLOC16、extended MAC、bin type 或韌體
版本；按下 Enter 可將檢視跳到第一個符合項目。符合的數量
會顯示在輸入框旁。

符合的裝置會保持明亮，其餘則淡化，圖形與
**Devices** 表格皆是如此。這也是限定 ping 掃描範圍的方式——請見 §5。

常見用法：OTA 之後，在 **Search** 中輸入舊的韌體版本，即可
準確看出哪些裝置沒有套用更新，以及它們位於 mesh 中的哪個位置。

---

## 5. Ping { #5-ping }

**Ping** 面板用來量測裝置是否真的可連線，以及
封包在 mesh 中往返所需的時間。

**單一裝置。** 從 **Target** 清單中選擇該裝置（或在圖形中點選它，這會
在清單中選取該裝置），設定參數，然後點選 **Ping**。

| 參數 | 預設 | 說明 |
| :--- | :--- | :--- |
| **count** | 5 | 封包數量 |
| **size** | 16 | Payload 位元組數 |
| **interval** | 1.0 | 封包之間的間隔秒數 |
| **timeout** | 3 | 等待每個回應的秒數 |

大的百分比數字為成功率。旁邊的長條會即時為每個
封包顯示一格，下方一行則列出已傳送／已接收／遺失數量，
以及最小／平均／最大往返時間。

<div align="center">
<img src="picture/topology-ping.jpg" width="460" alt="單一裝置的 Ping 結果">

<em>圖 5：對單一 router 進行 ping——5 個回應中收到 5 個，往返時間 47 / 53 / 66 ms</em>
</div>

**所有裝置。** 將目標選為 **all devices** 並點選 **Ping**。
工具會掃描目前 Role/Search 篩選條件所顯示的每台裝置，每輪對每台
裝置各送一個封包，**count** 則變成輪數。結果會以 `received/sent` 的形式
填入 **Devices** 表格的 **Ping** 欄，因此您可以依該欄排序，
一眼找出無法連線的節點。

所連接的裝置本身永遠不會納入掃描——ping 自己沒有任何意義。

大型 mesh 的掃描需要一段時間：每輪對每台裝置各送一個封包，
因此 65 台裝置的網路以預設 5 輪計算就是 325 個封包。若您只想知道
究竟有哪些裝置會回應，請先以
**Role** 或 **Search** 縮小範圍，或將 **count** 降為 1。

> 睡眠中的 child 會在其自己的 poll 週期回應，因此其往返時間
> 主要取決於 poll 週期，而非 mesh。MTD 上時間偏長但一致是正常的；
> 真正重要的是 **lost** 封包。

---

## 6. 匯出 { #6-export }

**Export** 會要求輸入一個檔名，並在其旁寫入三個檔案：

| 檔案 | 內容 |
| :--- | :--- |
| `<name>.csv` | 每台裝置一列：RLOC16、角色、ping 結果、router id、extended MAC、bin type、韌體版本、mode、Thread 版本、mesh-local EID |
| `<name>_links.csv` | 每條連結一列：類型、兩端、兩端各自的連結品質、兩端各自的 RSSI |
| `<name>.png` | 與畫面上完全相同的圖形，圖例繪製於角落 |

這些 CSV 為含 BOM 的 UTF-8，因此 Excel 可直接開啟。這是將網路狀態
附加到測試報告的常用方式。

---

## 7. 疑難排解 { #7-troubleshooting }

| 症狀 | 原因與解決方式 |
| :--- | :--- |
| `[!!] not connected` | 請先連線到 COM port。 |
| `no meshdiag in firmware` | 所連接的裝置編譯時未啟用 `OPENTHREAD_CONFIG_MESH_DIAG_ENABLE`。請重新編譯並重新燒錄。 |
| `scan returned no devices -- check the log` | 裝置有回應，但沒有列出任何項目。請檢查 System Log：通常是所連接的裝置不是 Leader/Router，或尚未連接到網路。 |
| 出現 router 但沒有 child | **router details** 已關閉——child table 來自 phase 2。 |
| 裝置出現在圖形中但 ping 失敗 | 該裝置在拓撲中（其 parent 有回報它），但沒有回應 IPv6。若為睡眠中的 child，請先調高 **timeout**。 |
| Ping 目標看起來像 RLOC 位址 | 掃描時 **ip6 addrs** 為關閉。請開啟並重新掃描，才能 ping mesh-local EID。 |
| 圖形一團混亂 | 點選 **Reset layout**，再點選 **Fit**。若想手動排列，請關閉 **physics**。 |

---

## 8. 相關文件 { #8-related-documents }

* [`OTA-guide.md`](OTA-guide.md) — 更新整個 mesh 的韌體
* [`miu-ftd-guide.md`](example/miu-ftd-guide.md) — 編譯並執行 FTD 範例
* [`miu-mtd-guide.md`](example/miu-mtd-guide.md) — 編譯並執行 MTD 範例
