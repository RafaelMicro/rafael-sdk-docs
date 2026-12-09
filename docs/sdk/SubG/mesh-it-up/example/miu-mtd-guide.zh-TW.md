# miu-mtd 範例指南 { #miu-mtd-example-guide }

## 1. 什麼是 miu-mtd 範例？ { #1-what-is-the-miu-mtd-example }

'miu-mtd' 範例示範最小化 Thread 裝置（Minimal Thread Device，MTD）的實作。它特別針對大部分時間處於低功耗睡眠狀態的電池供電裝置進行最佳化。裝置會定期喚醒，向其 parent（FTD）「輪詢（poll）」訊息，在維持為 mesh 網路一員的同時，達到極佳的能源效率。

---

## 2. 設定選項 { #2-configuration-options }

`miu-mtd` 範例的行為由數個建置時期（build-time）選項控制：

* **`CONFIG_HOSAL_SOC_IDLE_SLEEP = y`**：
    啟用 MCU 閒置睡眠（idle-sleep）功能。當沒有任何作用中的工作（task）執行時，MTD 會自動進入低功耗睡眠模式。

* **`CONFIG_HOSAL_SOC_SLEEP_TIMER_ID = 4`**：
    定義在睡眠與喚醒週期中，用來維持計時準確度的硬體計時器。

* **`CONFIG_APP_TASK_OTA_ENABLE`**：
    啟用（`=1`）時，此設定會啟動 OTA 服務與工作。
    * **影響：** 使裝置能夠接收並處理無線韌體更新。

---

## 3. 應用程式結構（app_task.c 深入解析） { #3-application-structure-app_taskc-deep-dive }

### 3.1 工作同步與安全性 { #31-task-synchronization-and-safety }
應用程式邏輯在 app_task 中執行。對 MTD 而言，通知（Notification）機制是電源管理的主要驅動力。

* **工作通知（ulTaskNotifyTake）：**  
工作會維持在阻塞（blocked）狀態。阻塞期間，SoC 會進入低功耗睡眠模式（Idle-Sleep）。只有在無線電收到資料、計時器到期，或發生本地中斷（例如按下按鈕）時才會喚醒。

* **執行緒安全（OT_THREAD_SAFE）：** 
關鍵規則：務必以 OT_THREAD_SAFE 包住 OpenThread API 呼叫。這對 MTD 至關重要，可確保裝置在睡眠與作用中模式之間切換時，協定堆疊（stack）受到保護。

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

### 3.2 應用層服務 { #32-application-layer-services }
`app_task.c` 整合並使用下列 MIU 服務（透過設定旗標啟用）：
* **Over-the-Air（OTA）（app_ota.h）**：管理韌體更新。
* **LED 控制（app_led.h）**：管理應用程式專屬的 LED 行為。
* **UDP 控制（app_udp.h）**：管理應用程式專屬的 UDP 行為。
* **UART 控制（app_uart.h）**：管理應用程式專屬的 UART 行為。

---

## 4. 無 CLI 介面 { #4-no-cli-interface }

`miu-mtd` 範例**不會**提供 CLI 介面。所有行為皆由編譯／燒錄時儲存在 flash 中的 dataset 驅動。沒有任何執行時期的 command 可供輸入——裝置開機後會讀取其設定，並立即自主開始網路運作。

若要變更網路參數（例如 channel、PAN ID、network key），請更新 `app_task.c` 中的值並重新燒錄韌體。

---

## 5. Sub-GHz 頻段與資料速率設定 { #5-sub-ghz-frequency-data-rate-configuration }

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

## 6. 網路連接流程 { #6-network-attach-flow }

MTD 不接受以 CLI 輸入來控制網路。開機時，它會讀取儲存在 flash 中的 Thread dataset（網路名稱、PAN ID、network key、channel 等），並立即開始掃描可連接的 parent FTD。不需要任何手動 command。

> 首次開機（或乾淨燒錄後），MTD 會使用編譯時內建的預設 dataset 並開始掃描。在開啟 MTD 電源之前，請確保網路上至少已有一台使用相同 dataset 的 FTD（Leader/Router）正在執行。

開機時，下列設定會輸出到 UART 終端機：

```
Mesh It Up MTD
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

裝置以 `detached` 狀態啟動，並會持續嘗試尋找並加入網路：

```
Current role     : detached
```

**成功加入網路（連接完成）**

當 MTD 成功連接到 parent FTD 後，您會看到類似以下的輸出：

```
Current role       : child
Rloc16             : 4002
Extend Address     : 0200000000000000
RLOC IPv6 Address  : fd00:db8:0:0:0:ff:fe00:4002
Mesh IPv6 Address  : fd00:db8:0:0:200:0:0:0
local IPv6 Address : fe80:0:0:0:0:0:0:0
```

若裝置在約 1 分鐘內未轉為 `child`，請確認 FTD parent 正在執行，且兩台裝置編譯時使用相同的頻段、資料速率與網路參數。


##  7. 省電行為 { #7-power-saving-behavior }

MTD 範例以低功耗運作為優先。
閒置時，系統會透過 hosal_soc_sleep() 進入深度睡眠，同時利用 CONFIG_HOSAL_SOC_SLEEP_TIMER_ID 維持準確的時間。

喚醒之後：

* 系統時間會自動補償。

* 待處理的事件（例如重試加入或網路訊息）會無縫繼續。

## 8. 變更網路參數 { #8-changing-network-parameters }

由於 MTD 沒有 CLI，無法在執行時期變更網路參數。若要使用不同的網路設定：

1. 在 `app_task.c` 中以所需的值（channel、PAN ID、network key 等）更新 `AppNetworkConfig` 結構。
2. 重新編譯並重新燒錄韌體。

-----

## 9. 後續步驟 { #9-next-steps }

您已成功使用 `miu-mtd` 裝置建立基本的 Mesh 網路，接下來可以探索更進階的功能：

* **探索其他範例：** 學習執行 `miu-ftd` 或 `miu-sniffer`，以了解不同的 MIU 範例。
    * [`miu-ftd 範例指南`](miu-ftd-guide.md)
    * [`miu-sniffer 範例指南`](miu-sniffer-guide.md)
* **了解 MIU 服務：** 深入了解 Rafael 專有的 OTA 功能。
    * [`OTA 指南`](../OTA-guide.md)
