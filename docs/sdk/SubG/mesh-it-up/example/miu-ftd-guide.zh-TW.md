# miu-ftd 範例指南 { #miu-ftd-example-guide }

## 1. 什麼是 miu-ftd 範例？ { #1-what-is-the-miu-ftd-example }

`miu-ftd` 範例是 Mesh It Up（MIU）SDK 中 **OpenThread FTD（Full Thread Device）** 的參考實作。它整合 Sub-GHz 連線能力，提供穩健且自動化的 mesh 網路功能。此範例示範如何設定核心網路參數、使用 OpenThread CLI command，以及在裝置之間建立應用層通訊。

---

## 2.設定選項 { #2configuration-options }

`miu-ftd` 範例的行為受數個建置時期（build-time）設定選項影響，這些選項通常位於專案的 `sdk_config.h` 或類似的設定檔中。

* **`CONFIG_APP_TASK_OTA_ENABLE`**：
    啟用（`=1`）時，此設定會啟動 OTA 服務與工作。
    * **影響：** 使裝置能夠接收並處理無線韌體更新。

---

## 3. 應用程式結構與核心函式（app_task.c 深入解析） { #3-application-structure-and-core-functions-app_taskc-deep-dive }

`app_task.c` 使用 FreeRTOS 工作（task）管理應用程式的主要生命週期。

### 3.1 工作同步與安全性 { #31-task-synchronization-and-safety }
應用程式邏輯在 app_task 中執行。為確保系統穩定，它採用通知（Notification）機制與嚴格的執行緒安全（Thread-Safe）包裝。
* **工作通知（ulTaskNotifyTake）：**     
    工作會維持在阻塞狀態直到被通知，以降低 CPU 使用率。
* **執行緒安全（OT_THREAD_SAFE）：**    
    關鍵規則：務必以 OT_THREAD_SAFE 包住 OpenThread API 呼叫，以避免與 radio 工作之間發生競爭條件（race condition）。

核心迴圈範例：
```c
void app_task(void) {
    while (true) {
        otInstance* instance = NULL;
        
        /* Always wrap OpenThread API calls in OT_THREAD_SAFE 
           to prevent race conditions with the radio task. */
        OT_THREAD_SAFE(instance = otrGetInstance();)
        
        if (instance) {
            /* Application logic starts here... */
        }
        
        // Wait for next event/notification
        ulTaskNotifyTake(pdFALSE, portMAX_DELAY);
    }
}
```

* **`ot_stateChangeCallback`**：當裝置的 Thread 角色變更時觸發。現在它會直接通知 app_task 處理狀態更新。

### 3.2 應用程式服務 { #32-application-services }
`app_task.c` 整合並使用下列 MIU 服務（透過設定旗標啟用）：
* **OTA（app_ota.h）**：管理韌體更新。
* **LED 控制（app_led.h）**：管理應用程式專屬的 LED 行為。
* **UDP 服務（app_udp.h）**：管理應用程式專屬的 UDP 行為。
* **UART 控制（app_uart.h）**：管理應用程式專屬的 UART 行為。

---

## 4. 常用 OpenThread 與 MIU CLI command { #4-common-openthread-and-miu-cli-commands }

裝置同時支援標準 OpenThread CLI 與自訂的 MIU 應用程式 command，皆可透過序列埠存取。

### 4.1 標準 OpenThread command { #41-standard-openthread-commands }
裝置支援標準 OpenThread command 與自訂的 MIU 應用程式 command。

| Command | 用途 | 範例 |
| :--- | :--- | :--- |
| `state` | 回傳裝置目前的 Thread 角色（例如 leader、router）。 | `state` |
| `dataset` | 管理 Active 或 Pending Operational Dataset（網路參數）。 | `dataset panid 0x1234` |
| `ipaddr` | 顯示各種 IPv6 位址（Mesh Local、Link Local 等）。 | `ipaddr mleid` |
| `ping` | 對其他節點傳送 ICMPv6 Echo Request（ping）。 | `ping fd00::xxxx` |
| `factoryreset` | 清除儲存在 flash 記憶體中的所有 Thread 網路憑證。 | `factoryreset` |

### 4.2 MIU 應用程式 command（專有） { #42-miu-application-commands-proprietary }
專有 command 位於 `app` 命名空間下，由 `app_task.c` 中的 `_cli_cmd_miu_app` 函式實作。這些 command 對於運用 MIU 專有服務至關重要。

| Command | 用途 |
| :--- | :--- |
| `app udp send <Target IPv6> -x <Hex data>` | 傳送 UDP 十六進位資料到目標節點。 |
| `app udp send <Target IPv6> -c <String data>` | 傳送 UDP 字串資料到目標節點。 |
| `app udp port` | 顯示目前的 UDP 連接埠。 |
| `app led <on/off/toggle/flash>` | 控制 LED 0 的行為。 |
| `app mem` | 檢查動態記憶體配置資訊。 |

---

## 5. 網路參數設定 { #5-network-parameter-settings }

您可以在 `app_task.c` 的 `otdatasetInit` 函式中找到預設的網路設定。此範例使用下列 `AppNetworkConfig` 結構來定義初始的 Thread 網路參數：

```c
AppNetworkConfig netconfig = {
    .networkName = "Rafael Miu",
    .extPanId = {0x00, 0x0d, 0xb8, 0x00, 0x00, 0x00, 0x00, 0x00},
    .networkKey = {0x00, 0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x77,
                    0x88, 0x99, 0xaa, 0xbb, 0xcc, 0xdd, 0xee, 0xff},
    .meshLocalPrefix = {0xfd, 0x00, 0x0d, 0xb8, 0x00, 0x00, 0x00, 0x00},
    .pskc = {0x74, 0x68, 0x72, 0x65, 0x61, 0x64, 0x6a, 0x70,
              0x61, 0x6b, 0x65, 0x74, 0x65, 0x73, 0x74, 0x00},
    .channel = 1,
    .panId = 0xabcd
};
```

若這是您第一次執行此裝置，或想 reset 所有已儲存的網路參數，強烈建議在將裝置升級為 leader 之前，先使用下列 command  reset flash 記憶體：

```bash
factoryreset
```

---

## 6. Sub-GHz 頻段與資料速率設定 { #6-sub-ghz-frequency-data-rate-configuration }

MIU SDK 運用 Rafael RT58x 的 Sub-GHz 功能，可彈性設定頻段與資料速率。這些項目是在**編譯時期（compile-time）**透過特定的設定巨集來定義，通常位於 `sdk_config.h` 或專案的 `CMakeLists.txt` 中。

* **頻段（例如 `CONFIG_SUBG_FREQUENCY_BAND_915`）**：
    這些巨集決定裝置運作的 Sub-GHz 頻段。可選項目包括：
    * `CONFIG_SUBG_FREQUENCY_BAND_915`（915 MHz）
    * `CONFIG_SUBG_FREQUENCY_BAND_868`（868 MHz）
    * `CONFIG_SUBG_FREQUENCY_BAND_470`（470 MHz）
    * `CONFIG_SUBG_FREQUENCY_BAND_433`（433 MHz）
      
    預設通常選用 `HOSAL_RF_BAND_SUBG_915M`。

* **資料速率（例如 `CONFIG_SUBG_DATA_RATE_FSK_300K`）**：
    這些巨集用來選擇 Sub-GHz 通訊的實體層資料速率。可選項目包括：
    * `CONFIG_SUBG_DATA_RATE_FSK_300K`（300 kbps FSK）
    * `CONFIG_SUBG_DATA_RATE_FSK_200K`（200 kbps FSK）
    * `CONFIG_SUBG_DATA_RATE_FSK_100K`（100 kbps FSK）
    * `CONFIG_SUBG_DATA_RATE_FSK_50K`（50 kbps FSK）
    * `CONFIG_SUBG_DATA_RATE_OQPSK_25K`（25 kbps OQPSK）
      
    預設通常為 `HOSAL_RF_PHY_DATA_RATE_300K`。

**重要：** 若要讓裝置在同一個 mesh 網路中通訊，它們在編譯時**必須設定相同的頻段與資料速率**。

-----

## 7. 開始使用：建立 Mesh 網路（兩台裝置） { #7-getting-started-forming-a-mesh-network-two-devices }

本節示範如何使用兩台 `miu-ftd` 裝置建立基本的 Mesh 網路。請確保兩台裝置都已燒錄 `miu-ftd.bin` 韌體（如有需要，請參閱[快速入門指南](../Quick-start.md)）。

### 7.1 裝置 1：成為 Leader { #71-device-1-becoming-the-leader }

裝置 1 開機後，您會先在 UART 終端機看到預設設定輸出：

```
Mesh It Up FTD
Band             : SubG_915M
Data Rate        : 300K
Active Timestamp : 1
Channel          : 1
Wake-up Channel  : 0
Ext PAN ID       : 000db80000000000
Mesh Local Prefix: fd00:0db8:0000:0000::/64
Network Key      : 00112233445566778899aabbccddeeff
Network Name     : Rafael Miu
Link Mode        : 1, 1, 1
PAN ID           : 0xabcd
Extaddr          : 5600000000000000
UDP PORT         : 0x162e
```

接著，檢查裝置目前的 Thread 網路角色。一開始應為 `detached`：

```
Current role     : detached
```

若要建立 mesh 網路，請使用下列 OpenThread CLI command 將裝置 1 升級為 **Leader**：

```bash
state leader
```

### 7.2 裝置 2：加入 Mesh 網路 { #72-device-2-joining-the-mesh-network }

裝置 2 開機後會顯示與裝置 1 相同的初始設定與 detached 角色：

```
Mesh It Up FTD
Band             : SubG_915M
Data Rate        : 300K
Active Timestamp : 1
Channel          : 1
Wake-up Channel  : 0
Ext PAN ID       : 000db80000000000
Mesh Local Prefix: fd00:0db8:0000:0000::/64
Network Key      : 00112233445566778899aabbccddeeff
Network Name     : Rafael Miu
Link Mode        : 1, 1, 1
PAN ID           : 0xabcd
Extaddr          : 0200000000000000
UDP PORT         : 0x162e
```

接著，檢查裝置目前的 Thread 網路角色。一開始應為 `detached`：

```
Current role     : detached
```

**成功加入網路（連接完成）**

裝置 2 會自動掃描並連接到裝置 1 的網路。通常約 1 分鐘內即可完成。若裝置在 1 分鐘後仍維持 `detached`，請確認兩台裝置編譯時使用相同的頻段、資料速率與網路參數。

裝置 2 成功加入網路後，您會看到類似以下的輸出：

```
Current role       : child
Rloc16             : 4002
Extend Address     : 0200000000000000
RLOC IPv6 Address  : fd00:db8:0:0:0:ff:fe00:4002
Mesh IPv6 Address  : fd00:db8:0:0:200:0:0:0
local IPv6 Address : fe80:0:0:0:0:0:0:0
```

至此，您已成功建立由兩台裝置組成的 Thread Mesh 網路！

-----

## 8. UDP 通訊與應用程式控制 command { #8-udp-communication-and-application-control-commands }

`miu-ftd` 範例包含基本的 UDP 通訊功能，讓裝置能傳送與接收資料，包括應用程式專屬的控制 command。MIU SDK 提供專用的 CLI command，用來操作這些應用層功能。

### 8.1 傳送原始 UDP 資料（`app udp send`） { #81-sending-raw-udp-data-app-udp-send }

您可以將任意的十六進位或字串資料，作為 UDP payload 傳送到指定的 IPv6 位址。這對於測試原始資料傳輸很有幫助。

* **語法：**
    ```bash
    app udp send <ipv6> -x <hex data>
    app udp send <ipv6> -c <string data>
    ```
* **範例：傳送原始十六進位資料：**
    將 `123456` 以十六進位資料傳送到裝置 2 的 Mesh IPv6 位址：
    ```bash
    app udp send fd00:db8:0:0:200:0:0:0 -x 123456
    ```

### 8.2 其他應用程式 command（`app help`） { #82-other-application-commands-app-help }

若要查看其他基本的應用層 CLI command，請輸入 `app help`：

```bash
app help
```

輸出：

```
app udp send <ipv6> -x <hex data>
app udp send <ipv6> -c <string data>
app udp port
app led <on/off/toggle/flash>
app mem
```

-----

## 9. 透過 CLI 設定網路參數 { #9-setting-network-parameters-via-cli }

除了預設設定之外，您也可以使用 OpenThread CLI 動態調整各種 Thread 網路參數。

```bash
dataset panid 0x1234
dataset commit active
```

這些設定會儲存在 flash 記憶體中，並在重新開機後自動載入。您可以使用 `dataset active` 確認變更結果。

> 📚 **更進階的 dataset 用法：**
> 請參閱完整的 OpenThread [dataset CLI 文件](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/components/network/mesh-it-up/miu_openthread/src/cli/README_DATASET.md)，以了解 `networkkey`、`channel`、`panid` 等其他 command。

> ❗ **提醒：**
> 如需完整的 OpenThread CLI command 清單，請參閱 [OpenThread CLI README](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/components/network/mesh-it-up/miu_openthread/src/cli#readme)。
> 常見範例：`state`、`dataset`、`factoryreset`。

-----

## 10. 後續步驟 { #10-next-steps }

您已成功使用 `miu-ftd` 裝置建立基本的 Mesh 網路，接下來可以探索更進階的功能：

* **探索其他範例：** 學習執行 `miu-mtd` 或 `miu-sniffer`，以了解不同的 MIU 範例。
    * [`miu-mtd 範例指南`](miu-mtd-guide.md)
    * [`miu-sniffer 範例指南`](miu-sniffer-guide.md)
* **了解 MIU 服務：** 深入了解 Rafael 專有的 OTA 功能。
    * [`OTA 指南`](../OTA-guide.md)
