# Thread 無線更新（OTA）指南 { #thread-over-the-air-ota-update-guide }

本指南將引導您從 PC 更新整個 Rafael MIU Thread
mesh 的韌體。更新分為兩個步驟，且工具幾乎會自動完成每個環節：

- **UART Download：** 透過 UART 將新的韌體 image 從 PC 複製到
  Leader 節點的 OTA flash。
- **Network OTA：** Leader 透過 Thread 網路將 image 分送到 mesh 中的每個
  節點。每個節點套用新韌體後會
  **自動重新開機**——不需要手動重新開機的步驟。

```mermaid
flowchart LR
    A["PC Tool (.bin)"] -->|"UART"| B["Leader OTA Flash"]
    B -->|"Thread mesh"| C["All Nodes"]
    C -->|"auto-reboot"| D["All Nodes Running New FW"]
```

---

## 1. 軟體設定 { #1-software-configuration }

### 1.1 啟用 OTA { #11-enable-ota }

編譯前，請在您的 `CMakeLists.txt` 中設定下列巨集：

```cmake
set(CONFIG_APP_TASK_OTA_ENABLE 1)
```

這會啟用 OTA 服務工作（task）、背景 flash 管理，以及
自動網路復原流程。

### 1.2 裝置類型（`bin_type`） { #12-device-type-bin_type }

每台裝置都帶有一個 12 位元組的 `bin_type` 字串——由 **IC 區段**加上
**角色區段**組成（例如 `miu-ftd-1301`）。這是決定裝置是否加入某次 OTA 的唯一數值：
image 內嵌其自身的 `img_bin_type`，而
裝置只會套用 `img_bin_type` 與自身 `bin_type` 相符的 image。
因此，*「要更新哪些裝置」*等同於*「要傳送哪個二進位檔」*。

`bin_type` 在**編譯時期**固定於 [`app_task.c`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/sub-g/mesh-it-up/miu-ftd/src/app_task.c)，
其中 IC 區段由您所編譯的 `CONFIG_RFxxxx` 決定，而角色
區段則來自專案（miu-ftd 或 miu-mtd）：

```c
#if defined(CONFIG_RF1301)
#define BIN_TYPE_ARR 'm','i','u','-','f','t','d','-','1','3','0','1'   // miu-ftd-1301
#elif defined(CONFIG_RT581) || defined(CONFIG_RT582)
#define BIN_TYPE_ARR 'm','i','u','-','f','t','d','-','r','5','8','1'   // miu-ftd-r581
#endif
const sys_information_t systeminfo = SYSTEMINFO_INIT(BIN_TYPE_ARR);
```

若需要不同的類型字串，請編輯 `BIN_TYPE_ARR`。若要更新多種裝置
類型，請為每種類型各編譯一個二進位檔，並對每個檔案各執行一次 OTA——每次的流程
都相同。

> 時間／重試相關常數（multicast 間隔、wake watchdog、重試次數等）
> 同樣可在
> [`app_ota.h`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/sub-g/mesh-it-up/miu-common/include/app_ota.h)
> 中調整；它們出貨時已有合理的預設值。

### 1.3 簽章 image（選用） { #13-signed-images-optional }

燒錄了 ECDSA-P256 公鑰的裝置，只會執行帶有相符簽章的
韌體。未燒錄金鑰的裝置仍會接受未簽章的
image，因此簽章為選用。

**金鑰對是在 IOT Evaluation Tool 中產生**，位於其「FOTA update
tool」頁面——而不是在此處。輸入檔名後，點選一次 **Generate** 產生
私鑰，再點選一次產生公鑰；兩者都會產生在
`IoT_EVALUATION_TOOL.exe` 旁邊。

<div align="center">
<img src="picture/iot-eval-fota-tool.jpg" width="500" alt="IOT Evaluation Tool FOTA 頁面">

<em>圖 1：在 IOT Evaluation Tool 中產生金鑰對。Sub-G 只需要兩個
<strong>Generate</strong> 按鈕——Output、Signature、
Compress 與「Output bin For ISP Tool」屬於 ISP/BLE 流程。</em>
</div>

此工具只會**載入** `private.pem` 來進行簽章；它不會產生金鑰，
而將公鑰燒錄到裝置中，則是使用 Security Boot Tool 完成。

若要簽章，請在 **OTA Download** 分頁的 **Signing key** 列中選擇金鑰
（圖 3）：

- **Browse...** — 選擇 `private.pem`。若誤選公鑰，
  會被拒絕並附上說明。
- **Clear** — 回到未簽章的 image。
- 若未設定金鑰，會顯示 `None -- image will be UNSIGNED`。

**FOTA image** 方塊會接著在其 `Signing:` 行回報結果——
`UNSIGNED` 或 `signed, stage-1 verify size N`。傳送前請檢查該行。

工具接著會以與 bootloader 完全相同的方式驗證 image。**若驗證
失敗，將不會建置任何內容，也不會傳送任何資料。**

---

## 2. UART 韌體下載（PC → Leader） { #2-uart-firmware-download-pc-leader }

在此階段，工具會透過 UART 將韌體 image 傳輸到 Leader 節點的 OTA
flash。工具會自動處理所有協定切換——傳輸期間您
不需要輸入任何 CLI command。

### 2.1 SOP { #21-sop }

**步驟 1 — 連線**

1. 透過 UART 將 Leader 節點連接到 PC。
2. 開啟 **MiuTool**，並前往 **OTA Download** 分頁。
3. 選擇 **COM Port** 與 **Baud Rate**：
   - `115200` — 標準速率，相容於所有設定。
   - `2000000` — 高速（建議使用，每次傳輸約 25 秒）。
4. 點選 **Connect**。

<div align="center">
<img src="picture/ota-tool-connection.jpg" width="600" alt="工具連線">

<em>圖 2：序列埠設定</em>
</div>

**步驟 2 — 選擇韌體**

1. 點選 **Browse...** 並選擇已編譯的二進位檔（`miu-ftd.bin`、
   `miu-mtd.bin` 等）。
2. 工具會自動讀取韌體版本與 bin_type、壓縮
   image，並加上 FOTA header。若已設定簽章金鑰
   （請見 1.3），它也會在傳送前對 image 簽章並進行自我檢查。

<div align="center">
<img src="picture/ota-tool-load-file.jpg" width="450" alt="檔案選擇">

<em>圖 3：選擇韌體二進位檔與簽章金鑰</em>
</div>

**步驟 3 — 開始下載**

1. 點選 **Start OTA Download**。工具會關閉裝置 log、清除 OTA
   flash，並自動串流傳送 image。
2. 等待進度列到達 100%。

<div align="center">
<img src="picture/ota-tool-progress.jpg" width="600" alt="下載進度">

<em>圖 4：下載進行中</em>
</div>

**步驟 4 — 驗證**

您可以透過兩種方式確認所儲存的 image：

**選項 A — CLI。** 在 Leader 上輸入 `ota`：

```
> ota
ota state          : Done
ota image version  : 0x34594a38
ota image bin type : miu-ftd-1301
ota image size     : 0x00043426
ota image crc      : 0xf2820a13
current bin version: 0x335b5b32
```

**選項 B — Network OTA 分頁。** Network OTA 分頁頂端的 **OTA Flash Image**
列會顯示相同的 `version` 與 `bin_type`。點選 **Refresh** 可
重新讀取。

<div align="center">
<img src="picture/ota-tool-flash-info.jpg" width="600" alt="OTA Flash Image 列">

<em>圖 5：OTA Flash Image 列，顯示所儲存的 version 與 bin_type</em>
</div>

---

## 3. Network OTA（Leader → Mesh） { #3-network-ota-leader-mesh }

image 存入 Leader 的 OTA flash 後，此階段會將它推送到整個
mesh。

### 3.1 運作方式（自動） { #31-how-it-works-automatic }

您只需點選一次 **Start OTA**，然後觀察裝置表格。在幕後，
韌體會自行執行多階段流程：

> 它會先**喚醒**任何睡眠中的裝置，將 image 以 **multicast** 同時傳送給所有節點，
> 然後逐一走訪網路中的每個**節點以補齊任何缺少的
> 片段**。只有 bin_type 與 image 相符的裝置才會參與。當節點
> 取得完整的 image 後，會驗證 CRC 並**自行重新開機**——您
> 永遠不需要傳送重新開機 command。

```mermaid
flowchart TD
    S["Click ▶ Start OTA"] --> W["Wake sleeping devices"]
    W --> M["Multicast image to all nodes in parallel"]
    M --> G["Fill in missing pieces, node by node"]
    G --> R["Each node verifies CRC and auto-reboots"]
    R --> D["Whole mesh running new firmware"]
```

由於整個 mesh 會平行接收再進行修補，在大型且有損耗的網路上，一次完整更新
可能耗時數分鐘至約 1–1.5 小時。
只要讓工具持續執行，並觀察 **Done** 計數上升即可。

> **給工程師：** mesh 端的 wire protocol、各節點狀態機，以及
> 逐階段的順序，記載於[附錄 C](#appendix-c--network-ota-protocol-thread-mesh-side)。
> 一般使用時**不需要**其中任何內容。

### 3.2 SOP { #32-sop }

開啟 **Network OTA** 分頁並連線到 Leader 節點。

<div align="center">
<img src="picture/ota-tool-network-ota-overview.jpg" width="700" alt="Network OTA 分頁總覽">

<em>圖 6：Network OTA 分頁——控制項（左）、即時裝置表格（右）</em>
</div>

**步驟 1 — 確認 Leader 上的 image**

頂端的 **OTA Flash Image** 列會顯示目前儲存在 Leader 中的
`version` 與 `bin_type`（來自 UART Download）。點選 **Refresh** 可
重新讀取。

**步驟 2 — 開始 OTA**

1. 設定參數（預設值適用於大多數設定）：
   - **Segments** — 每次 burst 的 chunk 數量（預設 `255`）。
   - **Interval ms** — 封包之間的延遲（預設 `1000`）。
2. 點選 **▶ Start OTA**。

按鈕會變成 **■ Stop OTA**，且裝置表格會自動開始填入——不需要另外的
掃描步驟。每個有回應的節點都會顯示為一列：

| 欄位 | 說明 |
| :--- | :--- |
| **IPv6 / RLOC** | 節點在 mesh 中的位址 |
| **BinType** | 節點上執行的韌體類型 |
| **Version** | 目前的韌體版本 |
| **State** | OTA 進度（`Idle`、接收中、`Done`、`Reboot` 等） |
| **Progress** | 完成百分比 |
| **RxMode** | 無線電強制開啟（`1`）或正常睡眠（`0`） |

摘要會顯示 **Devices** 與 **Done** 的計數。請等待直到 **Done = N/N**。
到達 `Done`/`Reboot` 的節點正在套用新韌體，之後會以新版本
重新上線。

<div align="center">
<img src="picture/ota-tool-network-ota-table.jpg" width="700" alt="Network OTA 裝置表格">

<em>圖 7：Network OTA 期間的即時裝置表格</em>
</div>

> 使用 **⟳ Poll Now** 可強制立即重新整理表格，並使用 **🕒 Timeline
> (HTML)** 匯出各裝置的進度時間軸，以便用於報告。

**步驟 3 — 補齊落後的節點（若有）**

若在網路穩定後仍有少數節點未達 `Done`：

1. 先點選 **■ Stop OTA** 結束 multicast 工作階段。multicast OTA 執行期間，
   unicast 會被鎖定。
2. 選取未完成的列——點選 **Select → Old** 可選取所有不在
   目標版本的項目，或手動勾選列。
3. 點選 **→ Unicast: Selected**。

**Stop OTA** 與 **→ Unicast: Selected** 兩個按鈕都顯示在
控制面板中（見圖 6）——此步驟不需要額外的畫面。

工具會以 unicast 逐一更新這些節點，直到它們完成。執行期間，
按鈕會變成 **■ Stop Unicast**。

這就是完整的流程——**不需要手動重新開機**，也**不需要手動喚醒**
的步驟。開始新的工作階段前，可使用 **Clear Table** reset 檢視。

> 若之後要確認每個節點都已改用新韌體，請使用
> **Topology** 分頁：先掃描，再將舊版本輸入 **Search**，即可看出哪些
> 裝置（若有）沒有套用更新，以及它們位於 mesh 中的哪個位置。
> 請見 [`topology-guide.md`](topology-guide.md)。

---

## 4. CLI command 參考 { #4-cli-command-reference }

這些 command 由工具代您發出；列出它們僅供參考與手動
診斷之用。

| Command | 說明 |
| :--- | :--- |
| `ota` | 列印已儲存的 OTA image 資訊與目前狀態。 |
| `ota erase` | 手動清除 OTA flash 分割區。 |
| `ota download` | 進入 UART 下載模式（由工具自動觸發）。 |
| `ota start <segments> <interval_ms>` | 啟動 network OTA（wake → multicast → gap-fill → auto-reboot）。 |
| `ota send <ipv6>` | 以 unicast 將 image 傳送到單一節點。 |
| `ota stop` | 中止目前的 OTA 工作階段。 |
| `ota status <ipv6> <ftd/mtd/all> <timeout_ms>` | 查詢符合條件之節點的 OTA 狀態。 |
| `ota self` | 列印此節點自身的 OTA 狀態。 |
| `ota debug <level>` | 設定 OTA debug log 的詳細程度。 |

---

## 附錄 A — UART 二進位協定（UART Download） { #appendix-a-uart-binary-protocol-uart-download }

一般使用時不需要本節——工具會自動處理二進位
協定。此處提供僅供整合與除錯之用。

所有封包都使用下列 frame。除非另有註明，多位元組欄位皆為 **little-endian**。

| 欄位 | 大小 | 說明 |
| :--- | :--- | :--- |
| Preamble | 4 bytes | `FF FC FC FF`（固定） |
| Length | 1 byte | 從 Cmd ID 到 Payload 結尾的位元組數（不含 Preamble 與 Checksum） |
| Cmd ID | 4 bytes | Command 識別碼 |
| Address | 2 bytes | `00 00`（host → device） |
| Mode | 1 byte | `00` |
| Payload | N bytes | Command 專屬資料 |
| Checksum | 1 byte | 從 Length 到 Payload 結尾所有位元組總和的 1 的補數 |

**Flash Erase Request**
```
FF FC FC FF  07  00 00 00 F0  00 00  00  08
```

**Flash Erase ACK**
```
FF FC FC FF  0B  00 80 00 F0  00 00  00  00 00 00 00  84
```

**OTA Data Packet** — 每個 chunk 傳送一次（最多 221 位元組資料）：

| 欄位 | 大小 | 值 |
| :--- | :--- | :--- |
| Preamble | 4 B | `FF FC FC FF` |
| Length | 1 B | 7 + payload 長度 |
| Cmd ID | 4 B | `01 00 00 F0` |
| Address | 2 B | `00 00` |
| Mode | 1 B | `00` |
| file_type | 2 B | `01 00`（固定） |
| manufacturer_code | 2 B | `34 12`（固定） |
| file_version | 4 B | 來自 FOTA header 的韌體版本 |
| file_size | 4 B | FOTA image 的總大小（位元組） |
| total_packets | 4 B | 封包總數（N） |
| current_index | 4 B | 此封包的索引（從 0 起算） |
| data_length | 2 B | 此封包中的資料位元組數 |
| data | ≤221 B | FOTA image chunk |
| Checksum | 1 B | 1 的補數 checksum |

**OTA Data ACK**
```
FF FC FC FF  0B  00 80 00 F0  00 00  00  [current_index: 4B LE]  [checksum]
```

**Finish Command**
```
FF FC FC FF  07  02 00 00 F0  00 00  00  06
```

**Finish ACK**
```
FF FC FC FF  0B  00 80 00 F0  00 00  00  00 00 00 00  84
```

**NACK (Device Error)**
```
FF FC FC FF  0B  00 90 00 F0  00 00  00  [status: 4B]  [checksum]
```

## 附錄 B — FOTA Image 格式 { #appendix-b-fota-image-format }

傳送前，工具會從原始韌體二進位檔建立 FOTA image：

| 欄位 | 大小 | 說明 |
| :--- | :--- | :--- |
| version | 4 bytes | 韌體版本（從二進位檔中的 `VerGet` 標記擷取） |
| bin_type | 12 bytes | 韌體類型字串，例如 `miu-ftd-1301` |
| crc32 | 4 bytes | 壓縮後 payload 的 CRC32（big-endian） |
| start_address | 4 bytes | `00 00 00 00`（保留） |
| end_address | 4 bytes | 壓縮後 payload 的大小（位元組，big-endian） |
| signature_len | 4 bytes | 簽章所涵蓋的壓縮後 payload 長度（big-endian）。未簽章的 image 為 `00 00 00 00`；請見 1.3 |
| payload | N bytes | LZMA 壓縮的韌體（FORMAT_ALONE、dict=64KB、lc=3、lp=0、pb=2） |

## 附錄 C — Network OTA 協定（Thread mesh 端） { #appendix-c-network-ota-protocol-thread-mesh-side }

一般使用時**不需要**本節——工具與韌體會自動執行
整個 mesh 端的交換流程。此處提供給想在協定層級
理解、監聽（sniff）或除錯 network OTA 的工程師。

### C.1 角色與參與條件 { #c1-roles-and-participation }

這些是 Thread 拓撲角色，與二進位檔類型無關：

| 角色 | 說明 |
| :--- | :--- |
| **Leader** | OTA image 的來源；在 multicast 階段擔任 multicast 傳送端；確認每個 Router；服務其自身的 child。 |
| **Router**（FTD） | 隨時保持清醒；接收 multicast／由 Leader 補齊；服務其自身的 child。 |
| **Child**（MTD / SED） | 睡眠中的葉節點；被喚醒以接收 image，僅作為接收端。 |

單次 OTA 只攜帶**一個**二進位檔。裝置是否參與並套用該 image，
完全由 `bin_type` 是否相符決定：

- 每台裝置都有自己的 `bin_type`（12 位元組的 IC + 角色字串，例如
  `miu-ftd-1301` 或 `miu-mtd-1301`），於編譯時期固定並儲存在
  `systeminfo` 中。
- image 內嵌 `img_bin_type`（位於 flash 偏移 `0x20`，亦即 seq 0 之內）。
- 接收到 image 時，裝置會將 `img_bin_type` 與自己的
  `bin_type` 比較：只有相符時才會寫入、套用並重新開機；不相符則
  不參與。

若要更新多種裝置類型，請對每個二進位檔各執行一次 OTA——**每次的流程
都相同**。`miu-ftd-1301` / `miu-mtd-1301` 僅為範例。

### C.2 封包格式 { #c2-packet-formats }

每個封包以其 **CoAP URL** 識別；payload 為下方的 packed struct，
欄位順序 = wire 順序。`bin_type` / `img_bin_type` 為 12 位元組的
IC + 角色字串。

**`ota/data` — DATA（image 資料封包）**

| `version` | `size` | `crc` | `seq` | `segments` | `interval` | `is_unicast` | `data` |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| 4 B | 4 B | 4 B | 2 B | 2 B | 2 B | 1 B | 256 B |

| 欄位 | 說明 |
| :--- | :--- |
| `seq` | 此封包的序號（從 0 起算） |
| `segments` | 每個封包的 payload 大小（位元組） |
| `interval` | multicast 傳送間隔（ms） |
| `is_unicast` | 1 = unicast 補齊／手動傳送；0 = multicast |

> DATA **不含** `bin_type` 欄位：image 的 `img_bin_type` 內嵌於
> image 內容中（偏移 `0x20`，位於 `seq 0` 之內），並隨資料一同寫入 flash。
> wake／confirm 階段所使用的預先篩選 `img_bin_type`，則是由 `ota/rxmode` 與
> `ota/execute` 明確攜帶。

**`ota/req` — BITMAP（缺少片段清單）**

| `version` | `total_num` | `byte_offset` | `byte_len` | `data` |
| :-: | :-: | :-: | :-: | :-: |
| 4 B | 2 B | 2 B | 2 B | `byte_len` |

- 接收端將其完整的 bitmap 傳送給傳送端（bit = 1 表示已有／bit = 0 表示缺少）。
- `version`：識別此次 OTA；不相符者會被丟棄。
- `total_num`：bitmap 所描述的片段總數；`data`：原始 bitmap 位元組。
- `byte_offset` / `byte_len`：對於非常大的 image，bitmap 會被切分（每則訊息 ≤256 B）；通常以單一訊息傳送（offset = 0）。

**`ota/resp` — RESPONSE（補齊資料）**

| `version` | `size` | `crc` | `seq` | `segments` | `data` |
| :-: | :-: | :-: | :-: | :-: | :-: |
| 4 B | 4 B | 4 B | 2 B | 2 B | 256 B |

- 傳送端依據對方的 bitmap，一次批次推送缺少的片段，不等待每個封包的 ack。

**`ota/status` — STATUS**

GET（查詢）：

| `flag=0x40` | `device_type` | `report_time` |
| :-: | :-: | :-: |
| 1 B | 1 B | 2 B (ms) |

- `device_type`：`0x50` = FTD / `0x51` = MTD / `0x52` = ALL。

REPORT（回覆）：

| `flag=0x41` | `version` | `rxmode` | `state` | `progress_bar` | `bin_type` | `dst_ipv6` | `src_mleid` | `state_remain_ms` | `state_enter_tick` | `rloc16` |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| 1 B | 4 B | 1 B | 1 B | 1 B | 12 B | 16 B | 16 B | 4 B | 4 B | 2 B |

| 欄位 | 說明 |
| :--- | :--- |
| `rxmode` | 1 = rx-on（清醒）／0 = sleepy |
| `state` | 目前的 OTA 狀態（見 C.3） |
| `progress_bar` | 接收進度百分比；`== 100` 表示 bitmap 已滿 |
| `bin_type` | 裝置自身的 `bin_type`（用於識別裝置） |
| `dst_ipv6` | 路由目的位址 |
| `src_mleid` | 傳送端的 Mesh-Local EID：穩定的裝置鍵值 |
| `state_remain_ms` | 目前狀態的計時器觸發前所剩的時間（0 = 沒有計時器） |
| `state_enter_tick` | 進入目前狀態時的 tick（原始的 `xTaskGetTickCount()`）；工具會乘以 `portTICK_PERIOD_MS` 並將相鄰樣本相減，以得到前一個狀態的停留時間。重新開機時會 reset，因此負的差值代表曾發生重新開機。 |
| `rloc16` | RLOC16：高 6 位元 = router id，低 10 位元 = child id——可用來重建 parent/child 拓撲。 |

**`ota/execute` — EXECUTE（command）**

| `flag` | `time` | `bin_type` | `img_bin_type` |
| :-: | :-: | :-: | :-: |
| 1 B | 2 B (ms) | 12 B | 12 B |

| `flag` | Command |
| :--- | :--- |
| `0x61` | REBOOT |
| `0x62` | STOP |
| `0x63` | PHASE3（wake 預先通知／confirm 完成後自我觸發） |
| `0x64` | PHASE2 |
| `0x65` | PHASE3_CHILD |
- `time`：通常為毫秒；在 per-child 階段，此欄位改為攜帶 `total_num`（片段總數）。
- `bin_type`：此處攜帶 image 中繼資料（version/size/crc），用於冷啟動補齊。
- `img_bin_type`：此次執行的二進位檔類型；不相符的接收端會回覆 Idle。

**`ota/rxmode` — RXMODE（喚醒／睡眠）**

| `OnWhenIdle` | `version` | `img_bin_type` | `total_segments` | `interval` |
| :-: | :-: | :-: | :-: | :-: |
| 1 B | 4 B | 12 B | 2 B | 2 B |

- `OnWhenIdle`：1 = 切換為 rx-on（清醒）／0 = 回到 sleepy。
- `img_bin_type` / `total_segments` / `interval`：讓 child 比對自己的 `bin_type`，並估計必須保持清醒多久。

**CoAP 傳輸類型**

| URL | 封包 | 條件 | 類型 | 備註 |
| :--- | :--- | :--- | :--- | :--- |
| `ota/data` | DATA | multicast | NON | Multicast 廣播 |
| `ota/data` | DATA | unicast | CON | 手動 `ota send` 單一裝置更新；接收端會回 ack |
| `ota/req` | BITMAP | unicast | NON | 接收端傳送其完整的缺少清單 |
| `ota/resp` | RESPONSE | unicast | NON | 推送補齊資料（使用 NON 以避免耗盡 buffer） |
| `ota/status` | STATUS | any | NON | 查詢／回報 |
| `ota/execute` | EXECUTE | any | NON | Wake 預先通知／confirm |
| `ota/rxmode` | RXMODE | unicast | NON | 預先喚醒／per-child 喚醒 |

### C.3 各狀態行為 { #c3-per-state-behavior }

**Leader / Router（FTD）**

| 狀態 | 行為 |
| :--- | :--- |
| `OTA_IDLE` | 初始狀態／OTA 結束。 |
| `OTA_PHASE1_RECEIVING` | 接收 multicast；每個封包寫入 flash 並更新 bitmap。 |
| `OTA_PHASE1_FILLING` | 用於手動 `ota send` 單一裝置補齊流程。 |
| `OTA_PHASE2_CONFIRMING` | **僅限 Leader：** 逐一對每個 Router 傳送 confirm command、檢查 bitmap 是否為 100%、補齊缺口；主迴圈結束後會再重新掃描所有 Router 一次（grace re-scan）。 |
| `OTA_PHASE2_FILLING` | **僅限 Router：** 收到 confirm command 後，將其 bitmap 傳送給 Leader，並被批次推送缺少的片段。 |
| `OTA_PHASE3_CONFIRMING` | 逐一對每個 child 傳送 per-child command 並等待 bitmap；約 10 秒後重送，3 次無回應後略過。 |
| `OTA_PHASE3_REPAIRING` | 收到 child 的 bitmap 後，批次推送缺少的片段，再重新檢查 bitmap 並補齊差異，直到 child 回報 100%。 |
| `OTA_PHASE3_WAITING` | bitmap 未滿且沒有計時器——為**終端閒置狀態**：不 poll、不自動復原、保留 bitmap。只有外部觸發才會離開（見 C.4）。 |
| `OTA_UNICAST_RECEIVING` | 接收手動 `ota send` 的 unicast 資料。 |
| `OTA_DONE` | 資料完整（CRC 通過）；等待 per-child 收尾或開機訊號。 |
| `OTA_REBOOT` | 已寫入開機資訊；等待重新開機進入新韌體。 |

**Child（MTD / SED）**

| 狀態 | 行為 |
| :--- | :--- |
| `OTA_IDLE` | 初始狀態／OTA 結束；維持 SED 睡眠。 |
| `OTA_PHASE0_PREWAKE` | 收到 RXMODE ON 且 `bin_type` 相符後短暫進入；切換為 rx-on 以等待第一個 DATA 封包；wake watchdog 逾時時，保留 bitmap 並回到 `OTA_PHASE3_WAITING` 與睡眠。 |
| `OTA_PHASE1_RECEIVING` | 與 Router 一同接收 multicast；視窗到期（或提早達 100%）時回到 sleepy；若 bitmap 未滿則移到 `OTA_PHASE3_WAITING`。 |
| `OTA_PHASE3_FILLING` | 被 per-child command 喚醒後：將其 bitmap 傳送給 Router，被批次推送補齊資料，寫入 flash 與 bitmap 直到 100%。 |
| `OTA_PHASE3_WAITING` | 與 FTD 相同：終端閒置，回到睡眠，不 poll，保留 bitmap。 |
| `OTA_UNICAST_RECEIVING` | 接收手動 `ota send` 的 unicast 資料。 |
| `OTA_DONE` | 資料完整（CRC 通過），已寫入開機資訊；等待 per-child command，或在 fallback 逾時後自行重新開機。 |
| `OTA_REBOOT` | 重新開機進入新韌體。 |

### C.4 階段流程 { #c4-stage-flow }

child（sleepy）只會在兩個時間點被喚醒，且都需要 `bin_type`
相符；一旦接收完成或逾時，就會回到 sleepy：

1. **Pre-wake：** 收到 RXMODE ON → 切換為 rx-on，並與 Router 一同
   接收 multicast。
2. **Per-child fill：** 未被 pre-wake 涵蓋的，或在 multicast 之後
   仍缺少片段的，會被逐一喚醒以補齊。

```mermaid
sequenceDiagram
    participant L as Leader
    participant R as Router
    participant C as Child
    Note over L,C: Stage 0 - Pre-wake (3 rounds, 10s apart)
    L->>R: multicast pre-announce (img_bin_type)
    R->>C: RXMODE ON to own sleeping children
    Note over C: bin_type match → rx-on + wake watchdog, mismatch → stay asleep
    Note over L,C: Stage 1 - Multicast (whole mesh, in parallel)
    L->>R: ff03::1 OTA DATA (per packet)
    L-->>C: same multicast
    Note over R,C: write flash + bitmap, full + CRC → Done
    Note over C: not full → Ph3:Waiting (sleepy child also sleeps)
    Note over L,R: Stage 2 - Per-Router confirm
    loop per Router, until 100% (max 3 rounds)
        L->>R: confirm (ask for bitmap)
        R->>L: ota/req current bitmap
        L->>R: ota/resp push missing segments
    end
    Note over L,C: Stage 3 - Per-child fill (every child, by its own parent)
    loop each Router - per own child, until 100% (max 3 rounds)
        R->>C: per-child command (unicast, img_bin_type)
        Note over C: no wake packet, self-wakes on match, else stays asleep
        C->>R: ota/req current bitmap
        R->>C: ota/resp push missing segments
    end
    loop Leader - per own child, until 100% (max 3 rounds)
        L->>C: per-child command (unicast, img_bin_type)
        C->>L: ota/req current bitmap
        L->>C: ota/resp push missing segments
    end
    Note over L,C: full + CRC → write boot info → auto-reboot, pure forwarder → Idle
```
