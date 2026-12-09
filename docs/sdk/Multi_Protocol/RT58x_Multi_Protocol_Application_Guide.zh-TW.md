# RT58x Zigbee/BLE 多協定應用指南 { #rt58x-zigbeeble-multi-protocol-application-guide }

## 簡介 { #introduction }

多協定應用程式會在單一 RT58x SoC 上同時執行兩個協定堆疊：透過 IEEE 802.15.4 的 Zigbee 堆疊，以及透過 BLE 的 Bluetooth LE host，兩者共用同一個 2.4 GHz 無線電。
這讓產品在保有 Zigbee 功能的同時，還能提供 BLE channel，用於配置（provisioning）、
診斷、序列埠透傳與韌體更新。

本指南以
[`examples/zigbee-ble/zb-ble-lighting-app`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/zigbee-ble/zb-ble-lighting-app)
說明其架構與應用程式開發流程，該範例結合了：

* 一個 **Zigbee 可調光燈具**（Basic、Identify、Groups、Scenes、On/Off、Level Control，外加 OTA
  Upgrade client），以及
* 一個 **BLE peripheral**，提供用於序列埠透傳的 Transparent Service（TRSP），以及用於透過 BLE 進行韌體更新的 FOTA
  service。

單一協定的開發請參閱
[Zigbee Application Note](../Zigbee/zigbee_application_note.md) 與
[RT58x BLE SDK Application Guide](../BLE/RT58x_BLE_SDK_Application_Guide.md)；本指南著重於
同時執行兩者時特有的事項。

## 目錄 { #table-of-contents }

1. [系統架構](#1-system-architecture)
2. [應用程式開發](#2-application-development)
3. [BLE Transparent Service (TRSP)](#3-ble-transparent-service-trsp)
4. [執行 Demo](#4-running-the-demo)
5. [韌體更新（OTA）](#5-firmware-update-ota)
6. [參考資料](#references)

---

## 1. 系統架構 { #1-system-architecture }

### 1.1 多協定 RF 模式 { #11-multi-protocol-rf-mode }

兩個堆疊共用同一個無線電，因此 RF 子系統必須以多協定模式啟動，且
多協定 RF 韌體必須連結進映像檔。以下三處設定必須一致：

| 位置 | 設定 |
|---|---|
| `src/main.c` | `hosal_rf_init(HOSAL_RF_MODE_MULTI_PROTOCOL)` |
| `default-*.config` | `CONFIG_RF_FW_INCLUDE_MULTI_2P4G=y`, `CONFIG_RF_MCU_CONST_LOAD_SUPPORTED=y` |
| `CMakeLists.txt` | `sdk_add_compile_options(-DSET_SYS_CLK=1)` |

`HOSAL_RF_MODE_MULTI_PROTOCOL` 會載入 2.4 GHz 多協定 RF 韌體，該韌體會在
BLE link layer 與 802.15.4 MAC 之間分時共用無線電。單一協定的編譯（例如
`CONFIG_RF_FW_INCLUDE_PCI=y` 搭配 `HOSAL_RF_MODE_RUCI_CMD`）無法同時服務兩個堆疊 — 後
啟動的堆疊將無法傳送。

BLE host 及其 service 也必須在設定中啟用：

```
CONFIG_BUILD_COMPONENT_BLUETOOTH=y
CONFIG_BUILD_COMPONENT_BLUETOOTH_LE_HOST=y
CONFIG_BLUETOOTH_LE_SERVICE_GAP=y
CONFIG_BLUETOOTH_LE_SERVICE_GATT=y
CONFIG_BLUETOOTH_LE_SERVICE_DIS=y
CONFIG_BLUETOOTH_LE_SERVICE_TRSP=y
CONFIG_BLUETOOTH_LE_SERVICE_FOTA=y
CONFIG_BLE_SUPPORT_NUM_CONN_MAX=1
CONFIG_BUILD_COMPONENT_ZIGBEE=y
```

### 1.2 Task 架構 { #12-task-architecture }

```
  +---------------------------- User Application ----------------------------+
  |                                                                          |
  |   app_main_loop()  "app-zigbee"          ble_trsp_task()  "app-ble"      |
  |        ^                                       ^                         |
  |        | task notification                     | g_app_msg_q (40 msgs)   |
  |        | + g_zb_app_evt_var bitmask            |                         |
  |        |                                       |                         |
  |   zboss_signal_handler()                  ble_evt_handler()              |
  |   zigbee_zcl_msg_handler()                ble_svcs_trsps_evt_handler()   |
  |                                           ble_svcs_fotas_evt_handler()   |
  +--------|-------------------------------------------|---------------------+
           |                                           |
  +--------v----------------------+     +--------------v---------------------+
  |  zbStackTask  "zb-thread"     |     |  BLE host task                     |
  |  Zigbee 3.0 & network stack   |     |  HCI TX task                       |
  |                               |     |  BLE host stack + GATT services    |
  +--------|----------------------+     +--------------|---------------------+
           |                                           |
           |  802.15.4 frames                          |  HCI commands / ACL
           |                                           |
  +--------v-------------------------------------------v---------------------+
  |  __rf_proc  "hoasl-rf"                                                   |
  |  Multi-protocol 2.4 GHz RF firmware  (802.15.4 MAC + BLE link layer)     |
  +--------|-----------------------------------------------------------------+
           |
  +--------v-----------------------------------------------------------------+
  |  HOSAL peripheral drivers (GPIO, UART, PWM, Flash, WDT, LPM)             |
  +--------|-----------------------------------------------------------------+
           |
  +--------v-----------------------------------------------------------------+
  |  RT58x hardware platform                                                 |
  +--------------------------------------------------------------------------+
```

每個方塊都是獨立的 FreeRTOS task。這些 task 由 `zigbee_app_init()`
（`app-zigbee`）、`zbStart()`（`zb-thread`）、`ble_trsp_app_init()`（`app-ble`，以及透過 `ble_host_stack_init()` 建立的 BLE host 與
HCI TX task）和 `hosal_rf_init()`（`hoasl-rf`）所建立；task
參數位於這些呼叫之中，以及
[`rtos/config/rt582/FreeRTOSConfig.h`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/zigbee-ble/zb-ble-lighting-app/rtos/config/rt582/FreeRTOSConfig.h)。

兩個應用程式 task 刻意保持獨立：彼此互不阻塞，因此緩慢的
Zigbee 操作（network steering、flash 寫入）不會使 BLE 連線停頓，反之亦然。
兩個堆疊的優先權皆高於任一應用程式 task，因此即使應用程式忙碌，
協定時序仍能獲得保障。

### 1.3 並行規則 { #13-concurrency-rules }

由於現在有兩個應用程式 task 與兩個堆疊並存，必須遵守三條規則。

**1. 將每一個 ZBOSS 呼叫包在 `ZB_THREAD_SAFE()` 中。** Zigbee 堆疊執行於 `zbStackTask`，因此任何
從 `app-zigbee`、`app-ble` 或 timer callback 呼叫的
ZBOSS API，都必須取得堆疊鎖（`zbLock()` / `zbUnlock()`）：

```c
/* From the BLE task: a TRSP command triggers a Zigbee factory reset. */
ZB_THREAD_SAFE(zigbee_do_factory_reset();)

/* From the application task: read network parameters after joining. */
ZB_THREAD_SAFE(g_panid          = zb_get_pan_id();
               g_short_addr     = zb_get_short_address();
               g_joined_channel = zb_get_current_channel();)
```

當呼叫會回傳值時，請使用 `ZB_THREAD_SAFE_RET(ret, ...)`。已在堆疊
context 中執行的程式碼 — `zigbee_zcl_msg_handler()` 與 `zboss_signal_handler()` — 已持有該鎖，
不得再次取得。這兩個巨集皆定義於
[`components/network/zigbee/zboss_port/include/zigbee_platform.h`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/components/network/zigbee/zboss_port/include/zigbee_platform.h)。

**2. 將兩種事件機制分開。** Zigbee 端使用 task notification 加上
事件 bitmask；BLE 端則使用由 counting semaphore 保護的 FreeRTOS queue。兩者不可
互換：

| | Zigbee 應用程式 task | BLE 應用程式 task |
|---|---|---|
| 發送訊號 | `ZIGBEE_APP_NOTIFY(ebit)` / `ZIGBEE_APP_NOTIFY_ISR(ebit)` | `ble_app_request_set(host_id, request, from_isr)` |
| 載體 | `g_zb_app_evt_var` bitmask + `xTaskNotifyGive()` | `app_queue_t` 的 `g_app_msg_q` queue |
| 取用 | `ZIGBEE_APP_GET_NOTIFY(sevent)` | `xQueueReceive(g_app_msg_q, ...)` |
| 事件 | `ZB_APP_EVENT_INIT`, `ZB_APP_EVENT_NOT_JOINED`, `ZB_APP_EVENT_JOINED` | `APP_REQUEST_ADV_START`, `APP_REQUEST_TRSPS_DATA_SEND`, `APP_REQUEST_FOTA_TIMER_EXPIRY` |

**3. 遵守中斷 context 的限制。** `ZIGBEE_APP_NOTIFY_ISR()` 與
`ble_app_request_set(..., from_isr = true)` 是可在 ISR 中安全使用的版本；UART RX callback 與
WDT ISR 會使用它們（或僅設定旗標），且絕不呼叫會阻塞的 API。`main.c` 中的 WDT ISR 就是
一個實際範例：它設定 `g_wdt_timeout_warn`，並讓 `app_main_loop()` 印出訊息，因為
`log_error()` 需要取得 UART semaphore，而這無法在 ISR 中取得。

### 1.4 檔案結構 { #14-file-structure }

```
examples/zigbee-ble/zb-ble-lighting-app/
├── CMakeLists.txt
├── Kconfig
├── default-RT582-EVB.config
├── default-RT583-EVB.config
├── default-RT584H-EVB.config
├── default-RT584HA4-EVB.config
├── default-RT584L-EVB.config
├── include
│   ├── ble_app.h                 BLE application queue / request / link-state types
│   ├── ble_profile.h             Service-info structure per link, MAX_NUM_CONN_* limits
│   ├── ble_trsp_app.h            ble_trsp_app_init() — the BLE subsystem entry point
│   ├── device_api.h              PWM light control interface
│   ├── zigbee_api.h              Zigbee events, scene/startup databases, attribute accessors
│   └── zigbee_zcl_msg_handler.h  ZCL message handler prototype
├── rtos
│   ├── CMakeLists.txt
│   └── config
│       ├── rt582/FreeRTOSConfig.h
│       └── rt584/FreeRTOSConfig.h
└── src
    ├── main.c                    Entry point, start-up sequence, Zigbee app loop, WDT
    ├── ble_trsp_app.c            BLE task, host callbacks, TRSP + FOTA handling, TRSP UART
    ├── ble_profile_app.c         Per-link profile data instance
    ├── ble_profile_def.c         Service combination and attribute-database mapping
    ├── zigbee_api.c              Network start-up, ZBOSS signal handler, persistence
    ├── zcl_construction.c        Attributes, clusters, endpoints, OTA client attributes
    ├── zigbee_zcl_msg_handler.c  ZCL command handling (On/Off, Level, Scenes, Groups, …)
    └── device_api.c              PWM light output
```

Zigbee 端的檔案所扮演的角色，與單一協定的 Zigbee 範例相同；四個
`ble_*` 檔案以及 `main.c` 中的 BLE 部分，則是雙協定整合所新增的內容。

### 1.5 編譯設定 { #15-build-configuration }

* **`CMakeLists.txt`** — 列出原始檔（包含三個 `ble_*.c` 檔案）、啟用 BLE
  編譯選項、依晶片設定 EnhancedFlashDataset 區域、選擇 Zigbee 角色巨集，
  並以 `sdk_set_main_file()` + `setup_project(zb-ble-lighting-app)` 作結：

  ```cmake
  sdk_add_compile_options(-DBLE_SUPPORT_NUM_CONN_MAX=${CONFIG_BLE_SUPPORT_NUM_CONN_MAX}
                          -DBLE_PAWR_SELECT=${CONFIG_SUPPORT_PAWR})
  sdk_add_compile_options(-DSET_SYS_CLK=1)

  if (CONFIG_HOSAL_SOC_IDLE_SLEEP)
      add_definitions(-DZB_ED_ROLE -DZB_USE_SLEEP)
  endif()
  ```

  因此 `CONFIG_HOSAL_SOC_IDLE_SLEEP` 在編譯期就決定了該版本是市電供電的
  router 還是會睡眠的 end device；它會一併改變 Zigbee 角色、低功耗設定與
  watchdog 策略。隨附的設定檔皆未設定它，亦即為 **router**。

* **EnhancedFlashDataset 區域** — 於 `CMakeLists.txt` 中依晶片設定：

  | 晶片 | `EFD_START_ADDR` | `ENV_AREA_SIZE` |
  |---|---|---|
  | RT581 / RT582 | `0xF0000` | `0x4000` |
  | RT583 | `0x1E0000` | `0x10000` |
  | RT584H / RT584L | `0x101E0000` | `0x10000` |
  | RT584HA4 | `0x103E0000` | `0x10000` |

* **`Kconfig`** — 應用程式自己的選單。此範例提供 TRSP 操作用的 UART：

  | 選項 | 預設值 |
  |---|---|
  | `CONFIG_APP_TRSP_OPERATION_UART_PORT` | 1 |
  | `CONFIG_APP_TRSP_OPERATION_UART_TX_PIN` | 28 |
  | `CONFIG_APP_TRSP_OPERATION_UART_RX_PIN` | 29 |
  | `CONFIG_APP_TRSP_OPERATION_UART_BAUDRATE` | 115200 |

  支援的 baud rate 為 115200、38400、57600、500000、1000000 與 2000000；其他任何值都會使
  編譯因 `#error` 而中止。

* **`default-<CHIP>-EVB.config`** — 每個支援的晶片（RT582、
  RT583、RT584H、RT584HA4、RT584L）各有一份預先產生的設定檔。此檔案是 CMake 樹唯一讀取的輸入。除了 §1.1 中的
  多協定設定之外，它還會選用 `CONFIG_ZIGBEE_BLE_EXAMPLE=y`、
  `CONFIG_ZIGBEE_BLE_LIGHTING_APP=y`、`CONFIG_APP_WDT_ENABLE=y`、
  `CONFIG_BUILD_COMPONENT_ENHANCED_FLASH_DATASET=y`，以及 stdio UART
  （`CONFIG_UART_STDIO_PORT=0`，TX GPIO17，RX GPIO16，115200）。

---

## 2. 應用程式開發 { #2-application-development }

### 2.1 應用程式流程 { #21-application-flow }

```
main()
 ├─ uart_stdio_init() / vHeapRegionsInt() / hosal_flash_init()
 ├─ enhanced_flash_dataset_init() ──► check_reboot_count()
 ├─ hosal_rf_init(HOSAL_RF_MODE_MULTI_PROTOCOL)      ─► starts "hoasl-rf"
 ├─ hosal_lpm_init()
 ├─ zigbee_app_init()   ─► creates "app-zigbee", pwm_ctl_init()
 ├─ zbStart()           ─► creates "zb-thread"
 ├─ ble_trsp_app_init() ─► queues/semaphores, ble_host_stack_init(), TRSP UART,
 │                         FOTA timer, creates "app-ble"
 └─ vTaskStartScheduler()

 "app-zigbee"                              "app-ble"
   register device context                   ble_init()
   install endpoint handlers                   host callbacks, PHY, address, MTU,
   ZIGBEE_APP_NOTIFY(ZB_APP_EVENT_INIT)        profile init, ble_fota_init()
        │                                    APP_REQUEST_ADV_START
        v                                         │
   wait for notification  <── zboss_signal_handler v
        │                     zigbee_zcl_msg_handler   wait on g_app_msg_q
        v                                              │
   INIT      → zigbee_app_nwk_start()                   ├─ QUEUE_TYPE_APP_REQ  → ble_app_main()
   NOT_JOINED→ bdb_start_top_level_commissioning()      └─ QUEUE_TYPE_OTHERS   → ble_evt_handler()
   JOINED    → restore scene/startup state,                                      service handlers
               start the Zigbee OTA client
```

### 2.2 初始化 { #22-initialization }

```c
int main(void) {
    uart_stdio_init();
    vHeapRegionsInt();
    hosal_flash_init();
    log_info("%s version : %s", CONFIG_BUILD_PROJECT, CONFIG_PROJECT_VERSION);

    enhanced_flash_dataset_init();
    check_reboot_count();
    hosal_rf_init(HOSAL_RF_MODE_MULTI_PROTOCOL);
    hosal_lpm_init();
#ifdef ZB_USE_SLEEP
    hosal_lpm_ioctrl(HOSAL_LPM_SET_POWER_LEVEL, HOSAL_LPM_SLEEP);
    hosal_lpm_ioctrl(HOSAL_LPM_ENABLE_WAKE_UP_SOURCE, HOSAL_LOW_POWER_WAKEUP_GPIO);
#endif

    zigbee_app_init();
    zbStart();
    ble_trsp_app_init();
    vTaskStartScheduler();
    while(1) {;}
}
```

順序很重要：

1. **先初始化 stdio、heap 與 flash** — 之後的所有動作都會輸出 log 並使用 heap。
2. **先 `enhanced_flash_dataset_init()` 再 `check_reboot_count()`** — 在讀取重新開機計數器之前，持久性資料集
   必須已可使用（見 §2.10）。
3. **在任一堆疊之前先 `hosal_rf_init(HOSAL_RF_MODE_MULTI_PROTOCOL)`** — 兩個堆疊都要附掛到
   RF 子系統，因此它必須先存在。
4. **`zigbee_app_init()` → `zbStart()`** — `zigbee_app_init()` 會執行 OTA bank 檢查、建立
   `app-zigbee` task 並初始化 PWM 輸出；`zbStart()` 則建立堆疊 task 及其
   鎖。
5. **最後才是 `ble_trsp_app_init()`** — 它會建立 BLE queue 與 semaphore、啟動 BLE host
   堆疊、初始化 TRSP UART 與 FOTA timer，並建立 `app-ble` task。

請注意，真正啟動上述所有 task 的是 `vTaskStartScheduler()`；在此之前沒有任何東西會執行，所以
兩個堆疊是平行啟動，而非依序啟動。

### 2.3 Zigbee 應用程式迴圈 { #23-zigbee-application-loop }

`src/main.c` 中的 `app_main_loop()` 就是 `app-zigbee` task。在進入迴圈之前，它會向堆疊登錄
endpoint 定義，並為每個 endpoint 安裝 ZCL handler：

```c
ZB_THREAD_SAFE(
    ZB_AF_REGISTER_DEVICE_CTX(&simple_desc_light_ctx);
    for (int i = 0; i < simple_desc_light_ctx.ep_count; i++) {
        ZB_AF_SET_ENDPOINT_HANDLER(
            simple_desc_light_ctx.ep_desc_list[i]->ep_id,
            zigbee_zcl_msg_handler);
    }
)
ZIGBEE_APP_NOTIFY(ZB_APP_EVENT_INIT);
```

此迴圈接著會等待 task notification，收集待處理的事件位元並進行分派：

| 事件 | 動作 |
|---|---|
| `ZB_APP_EVENT_INIT` | `zigbee_app_nwk_start(ZIGBEE_CHANNEL_ALL_MASK(), 32, 0)`；若重新開機計數器有要求，則執行 `zigbee_do_factory_reset()` |
| `ZB_APP_EVENT_NOT_JOINED` | `bdb_start_top_level_commissioning(ZB_BDB_NETWORK_STEERING)` |
| `ZB_APP_EVENT_JOINED` | `scene_db_check()`、`startup_db_check()`、`set_startup_status()`，儲存協定標記，讀取並記錄 PAN ID／short address／channel |

`zigbee_app_nwk_start()` 同時也決定裝置的角色。若為 router 版本，它會呼叫
`zb_set_network_router_role(channel_mask)` 與 `zb_set_max_children(32)`；若定義了 `ZB_USE_SLEEP`，
則改為設定會睡眠的 end device（`zb_set_network_ed_role()`、
`ED_AGING_TIMEOUT_64MIN`、`zb_set_rx_on_when_idle(0)`，以及 1000 ms 的 keep-alive）。IEEE 位址取自
OTP MAC 位址；若 OTP 欄位為空白，則退而使用 flash unique ID。

### 2.4 Zigbee 堆疊 Signal Handler { #24-zigbee-stack-signal-handler }

`src/zigbee_api.c` 中的 `zboss_signal_handler()` 執行於堆疊 context，並將 ZBOSS signal 轉換為
應用程式事件：

| Signal | 處理方式 |
|---|---|
| `ZB_ZDO_SIGNAL_SKIP_STARTUP` | `zboss_start_continue()` |
| `ZB_BDB_SIGNAL_DEVICE_FIRST_START`, `ZB_BDB_SIGNAL_STEERING`, `ZB_BDB_SIGNAL_DEVICE_REBOOT` | 失敗時通知 `ZB_APP_EVENT_NOT_JOINED`；成功時通知 `ZB_APP_EVENT_JOINED`，並排程於 2 秒後啟動 Zigbee OTA client |
| `ZB_COMMON_SIGNAL_CAN_SLEEP` | `zb_sleep_now()`（僅限睡眠版本） |
| `ZB_ZDO_SIGNAL_LEAVE` | 當 `leave_type == ZB_NWK_LEAVE_TYPE_RESET` 時：reset 持久性資料集、抹除 FOTA bank-information sector，然後執行 `sys_software_reset()` |

OTA client 是從加入網路的路徑啟動，而不是在開機時啟動：

```c
ZIGBEE_APP_NOTIFY(ZB_APP_EVENT_JOINED);
ZB_SCHEDULE_APP_ALARM(zb_zcl_ota_upgrade_init_client, param,
                      ZB_MILLISECONDS_TO_BEACON_INTERVAL(2 * 1000));
```

### 2.5 ZCL 訊息處理 { #25-zcl-message-handling }

`src/zigbee_zcl_msg_handler.c` 中的 `zigbee_zcl_msg_handler()` 會接收所有送往
應用程式 endpoint 的 ZCL command，並實作燈具的行為：屬性讀取與寫入、Basic
reset、Identify、Groups（add / remove / remove-all，包含 add-if-identifying）、完整的 Scenes
command set（add、view、remove、remove-all、store、recall、get-membership、enhanced add/view、copy）、
On/Off（on、off、toggle、off-with-effect、on-with-recall-global-scene、on-with-timed-off）以及 Level
Control（move、step、move-to-level，含與不含 On/Off）。調光漸變與定時關閉的行為
由軟體 timer 驅動，最終的亮度則透過
`pwm_ctl_set_level()` 套用。

Handler 程式碼執行於堆疊 context，因此**不得**將其 ZBOSS 呼叫包在 `ZB_THREAD_SAFE()` 中。

### 2.6 Endpoint 與 Cluster 定義 { #26-endpoint-and-cluster-definition }

`src/zcl_construction.c` 宣告屬性、cluster 與 endpoint。共定義兩個 endpoint：

| Endpoint | Device ID | Clusters | 角色 |
|---|---|---|---|
| 1 (`LIGHT_EP`) | `ZB_HA_DIMMABLE_LIGHT_DEVICE_ID` (0x0101) | Basic, Identify, Groups, Scenes, On/Off, Level Control | Server |
| 10 | `ZB_HA_DIMMABLE_LIGHT_DEVICE_ID` (0x0101) | OTA Upgrade | Client |

Basic cluster 的識別資訊為 `RafaelMicro` / `Light0001`，date code 與軟體 build ID 為
`20220121`。OTA Upgrade client 的屬性（`upgrade_server`、`file_offset`、`file_version`、
`downloaded_file_ver`、`image_status`、`manufacturer`、`image_type` 等）在此宣告，並由應用程式透過
`zigbee_api.h` 中的存取函式（`z_get_file_version()`、
`z_set_file_version()`、`z_set_OTA_status()` 等）存取。預設的 `file_version` 為 `0x01010101`。

### 2.7 BLE 應用程式 Task { #27-ble-application-task }

`ble_trsp_app_init()` 建立 BLE 端，並建立 `app-ble` task：

```c
g_app_msg_q  = xQueueCreate(APP_QUEUE_SIZE, sizeof(app_queue_t));
semaphore_cb  = xSemaphoreCreateCounting(BLE_APP_CB_QUEUE_SIZE, BLE_APP_CB_QUEUE_SIZE);
semaphore_isr = xSemaphoreCreateCounting(APP_ISR_QUEUE_SIZE, APP_ISR_QUEUE_SIZE);
semaphore_app = xSemaphoreCreateCounting(APP_REQ_QUEUE_SIZE, APP_REQ_QUEUE_SIZE);
...
ble_host_stack_init(&ble_task_level);
app_uart_init();
g_fota_timer = xTimerCreate("fota-tmr", pdMS_TO_TICKS(1000), pdTRUE, (void *)0, fota_timer_handler);
xTaskCreate(ble_trsp_task, "app-ble", BLE_TRSP_TASK_STACK_SIZE, NULL, BLE_TRSP_TASK_PRIORITY, NULL);
```

`ble_task_level` 是一個 `ble_task_priority_t`（宣告於 `ble_api.h`），其中帶有
BLE host 與 HCI TX task 的優先權，這些 task 由 `ble_host_stack_init()` 建立。

單一 queue 承載所有種類的 BLE 工作項目，每一類生產者各有一個 counting semaphore 來預留
容量，使任何生產者都無法餓死其他生產者：

| 生產者 | Semaphore | 槽位數 |
|---|---|---|
| BLE host callback | `semaphore_cb` | `BLE_APP_CB_QUEUE_SIZE` = 32 |
| 由 ISR 產生的請求（UART RX） | `semaphore_isr` | `APP_ISR_QUEUE_SIZE` = 2 |
| 由 task 產生的請求 | `semaphore_app` | `APP_REQ_QUEUE_SIZE` = 6 |

Queue 深度為三者之和（40）。Task 在放入 queue 之前會先取得 semaphore，
消費端則在處理完項目後歸還，因此一連串的 host 事件絕不會塞滿 queue，
也不會使 ISR 無法投遞。

`ble_trsp_task()` 先執行一次 `ble_init()`，請求開始廣播，然後分派 queue 項目：

```c
switch (p_app_q.param_type) {
case QUEUE_TYPE_APP_REQ:
    if (p_app_q.from_isr) { xSemaphoreGive(semaphore_isr); }
    else                  { xSemaphoreGive(semaphore_app); }
    ble_app_main(&p_app_q.param.app_req);
    break;

case QUEUE_TYPE_OTHERS:
    switch (p_app_q.param.pt_tlv->type) {
    case APP_GENERAL_EVENT:                          /* GAP / ADV / connection events  */
        ble_evt_handler((ble_evt_param_t *)p_app_q.param.pt_tlv->value);
        break;
    case APP_SERVICE_EVENT:                          /* dispatched to the service      */
        ...att_db_link[host_id].p_server_db[cb_index]->att_handler(p_svcs_param);
        break;
    case APP_L2CAP_DATA_EVENT:
    default:
        break;
    }
    vPortFree(p_app_q.param.pt_tlv);
    xSemaphoreGive(semaphore_cb);
    break;
}
```

### 2.8 BLE Host Callback 與事件處理 { #28-ble-host-callbacks-and-event-handling }

三個 callback 會將 host 事件移入應用程式 queue；每個 callback 都會配置一個 `ble_tlv_t`、複製
事件內容並投遞，失敗時則釋放 semaphore 並釋放緩衝區：

| Callback | 登錄對象 | Payload |
|---|---|---|
| `ble_app_event_cb()` | `APP_GENERAL_EVENT` | `ble_evt_param_t` |
| `ble_service_data_cb()` | `APP_SERVICE_EVENT` | `ble_evt_att_param_t` |
| `ble_l2cap_data_cb()` | `APP_L2CAP_DATA_EVENT` | `ble_l2cap_evt_param_t` |

```c
ble_host_callback_set(APP_GENERAL_EVENT,    ble_app_event_cb);
ble_host_callback_set(APP_SERVICE_EVENT,    ble_service_data_cb);
ble_host_callback_set(APP_L2CAP_DATA_EVENT, ble_l2cap_data_cb);
```

接著 `ble_evt_handler()` 會在 task context 中處理一般事件：

| 事件 | 處理方式 |
|---|---|
| `BLE_ADV_EVT_SET_ENABLE` | 將連線狀態更新為 `STATE_ADVERTISING` / `STATE_STANDBY` |
| `BLE_GAP_EVT_CONN_COMPLETE` | 設為 `STATE_CONNECTED`，記錄 host ID |
| `BLE_GAP_EVT_CONN_PARAM_UPDATE` | 記錄更新內容 |
| `BLE_GAP_EVT_PHY_READ`, `BLE_GAP_EVT_PHY_UPDATE` | 記錄 TX/RX PHY |
| `BLE_ATT_GATT_EVT_MTU_EXCHANGE` | 將協商後的 MTU 儲存於 `g_trsp_mtu`（用於 TRSP 分段） |
| `BLE_ATT_GATT_EVT_WRITE_SUGGESTED_DEFAULT_DATA_LENGTH`, `BLE_ATT_GATT_EVT_DATA_LENGTH_CHANGE` | 記錄結果 |
| `BLE_GAP_EVT_DISCONN_COMPLETE` | `ble_fota_disconnect()`，設為 `STATE_STANDBY`，重新開始廣播 |

斷線時重新開始廣播，意味著裝置無需任何使用者操作，隨時都能透過 BLE 連上。

### 2.9 BLE 應用程式請求 { #29-ble-application-requests }

`ble_app_request_set()` 可從 task 或中斷 context 向 BLE task 投遞請求，
並由 `app_peripheral_handler()` 執行：

| 請求 | 處理方式 |
|---|---|
| `APP_REQUEST_ADV_START` | Reset GATT/TRSP/FOTA service 資料、`ble_cmd_default_mtu_size_set()`、`adv_init()`、`adv_enable()`，並將 `g_trsp_mtu` reset 為最小值 |
| `APP_REQUEST_TRSPS_DATA_SEND` | 將待傳送的 UART 緩衝區以 notification（或 indication，視 CCCD 而定）送出；失敗時設定 `g_data_send_pending` 並重新排入 queue |
| `APP_REQUEST_FOTA_TIMER_EXPIRY` | `ble_fota_timerexpiry_handler(host_id)` |

廣播使用 `ADV_TYPE_ADV_IND`，間隔為 160 個單位（100 ms），涵蓋所有 channel，
廣播 payload 僅攜帶 flags，裝置名稱 `LIGHTING_TRSP` 則放在 scan
response 中。

### 2.10 BLE 初始化順序與 HCI 節流 { #210-ble-initialization-sequence-and-hci-pacing }

`ble_init()` 在 `ble_trsp_task()` 開始時執行一次：

1. 登錄三個 host callback，
2. `ble_cmd_phy_controller_init()`，
3. `ble_cmd_read_unique_code()` — 成功時，從 MP sector 設定裝置位址與 identity resolving key；
   否則退而使用 `DEVICE_ADDR` 中的 static random 位址，
4. `ble_cmd_resolvable_address_init()`，
5. `ble_cmd_suggest_data_len_set(BLE_GATT_DATA_LENGTH_MAX)`，
6. `server_profile_init(APP_TRSP_P_HOST_ID)` — GAP、GATT、DIS、TRSPS 與 FOTAS，
7. `ble_fota_fw_buffer_flash_check()` 與 `ble_fota_init()`。

每個 HCI 負擔較重的步驟之間，會以 `ble_hci_cmd_step_delay()`（20 ms）與
`ble_wait_hci_cmd_queue_ready()` 隔開，後者會等待直到 HCI command queue 與 common queue 都有剩餘
容量：

```c
static bool ble_wait_hci_cmd_queue_ready(TickType_t timeout_ticks) {
    TickType_t start_ticks = xTaskGetTickCount();

    for (;;) {
        if ((g_hci_tx_cmd_handle != NULL) && (g_hci_common_handle != NULL) &&
            (uxQueueSpacesAvailable(g_hci_tx_cmd_handle) > 4U) &&
            (uxQueueSpacesAvailable(g_hci_common_handle) > 5U)) {
            return true;
        }
        if ((xTaskGetTickCount() - start_ticks) >= timeout_ticks) {
            return false;
        }
        vTaskDelay(pdMS_TO_TICKS(10));
    }
}
```

這種節流在多協定編譯中特別重要：無線電是共用的，因此 HCI command 的消化速度
比僅有 BLE 的應用程式更慢，連續發出初始化 command
可能使 HCI queue 溢位。新增更多初始化步驟時，請保留這種節流機制。

### 2.11 持久性資料、復原與 Watchdog { #211-persistence-recovery-and-watchdog }

**持久性資料。** EnhancedFlashDataset 儲存四個 key：

| Key | 內容 |
|---|---|
| `reboot` | 供下方復原機制使用的重新開機計數器 |
| `scenedb` | `scene_db_t` — 全域 scene、16 筆的 scene 表、16 筆的 group 表 |
| `startupdb` | `startup_entry_t` — 上次的 On/Off 狀態、上次的 level、StartUpOnOff、StartUpCurrentLevel |
| `prot` | 目前使用的協定標記，於加入網路後寫入 |

當 key 不存在時，`scene_db_check()` 與 `startup_db_check()` 會建立空白紀錄；
`set_startup_status()` 會還原所設定的開機行為，並據此驅動 PWM。

**重新開機計數復原。** `check_reboot_count()` 會在開機時遞增 `reboot` key，等待 500 ms
後再將其清除。因此正常完成的重新開機會使計數器維持為零，而
快速連續五次開關電源會使其達到五並設定 `reset_to_default`，當處理 `ZB_APP_EVENT_INIT` 時，這會觸發
`zigbee_do_factory_reset()`。這讓使用者有辦法對沒有按鈕的裝置進行
恢復原廠設定。

**Watchdog。** 當 `CONFIG_APP_WDT_ENABLE=y` 時，應用程式會以 8 秒逾時與
500 ms 的警告中斷啟動 WDT（prescale 32，即 1 MHz）。餵狗策略依編譯類型而定：

* **Router（沒有 `ZB_USE_SLEEP`）** — 計數器持續運作，因此 `app_main_loop()` 以 1 秒逾時等待其
  notification，並在每次迴圈迭代時餵 WDT。
* **會睡眠的 end device（`ZB_USE_SLEEP`）** — WDT 在睡眠時被凍結，且 task 會無限期阻塞，
  因此餵狗改由 `vApplicationIdleHook()` 執行：進入 idle 就證明系統
  正常，這與應用程式 task 是否被通知無關。若有 task 持續空轉而不讓出，idle task 永遠無法執行，
  因此真正的當機仍會觸發 reset。

`WDT_TIMEOUT_MS` 必須大於最長的連續*清醒*處理突發時間 — network steering、
flash 抹除/寫入、OTA 區塊處理 — 而不是睡眠週期。啟動時會檢查
`hosal_wdt_reset_event_get()`，因此即使當機導致警告無法
印出，仍能回報先前發生過 watchdog reset。

---

## 3. BLE Transparent Service (TRSP) { #3-ble-transparent-service-trsp }

### 3.1 Service 與 Characteristic UUID { #31-service-and-characteristic-uuids }

Transparent Service 是 Rafael 專有的 service，用來透過 BLE 模擬序列埠。此類
service 的定義方式請參閱
[RT58x BLE SDK Service & Profile Guide](../BLE/RT58x_BLE_SDK_Service_Profile_Guide.md)；實作位於
[`components/network/bluetooth/ble-host/ble-service/trsps/`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/components/network/bluetooth/ble-host/ble-service/trsps)。

| Service | UUID | 說明 |
|---|---|---|
| TRSP Service | `00112233445566778899AABBCCDDEEFF` | 透過 BLE 傳輸的序列資料 |

| Characteristic | UUID | 屬性 | 說明 |
|---|---|---|---|
| `UDATR01` | `101112131415161718191A1B1C1D1E1F` | Read | client 可讀取的靜態資料 |
| `UDATNI01` | `303132333435363738393A3B3C3D3E3F` | Notify / Indicate | 裝置到 client 的資料 |
| `UDATRW01` | `505152535455565758595A5B5C5D5E5F` | Read / Write / Write-without-response | client 到裝置的資料 |

### 3.2 Profile 組成 { #32-profile-composition }

`include/ble_profile.h` 宣告每條連線的 service 資訊與連線上限
（`MAX_NUM_CONN_GAPS`、`_GATTS`、`_DIS`、`_TRSPS`、`_FOTAS`，皆為 1），而 `src/ble_profile_def.c`
將這些 service 組合成 link 0 的屬性資料庫：

```c
const ble_att_param_t *const att_service_comb00[] = {
    &ATT_NULL_INVALID,
    ATT_GAPS_SERVICE,
    ATT_GATTS_SERVICE,
    ATT_DIS_SERVICE,
    ATT_TRSPS_SERVICE,
    ATT_FOTAS_SERVICE,
};
```

此範例是單一連線的 peripheral（`CONFIG_BLE_SUPPORT_NUM_CONN_MAX=1`），
`src/ble_profile_app.c` 提供唯一的 profile 資料執行個體，其
`gap_role = BLE_GAP_ROLE_PERIPHERAL`。`server_profile_init()` 會依序初始化每個 service，並
登錄兩個應用程式 handler — `ble_svcs_trsps_evt_handler` 與
`ble_svcs_fotas_evt_handler`。

### 3.3 BLE 到 UART 的資料路徑 { #33-ble-to-uart-data-path }

寫入 `UDATRW01` 的資料，會先交給頻內 command 解析器（§3.5），否則
轉送至 TRSP UART：

```c
static void ble_svcs_trsps_evt_handler(ble_evt_att_param_t *p_param) {
    if (p_param->gatt_role != BLE_GATT_ROLE_SERVER) {
        return;
    }

    switch (p_param->event) {
    case BLESERVICE_TRSPS_UDATRW01_WRITE_EVENT:
    case BLESERVICE_TRSPS_UDATRW01_WRITE_WITHOUT_RSP_EVENT:
        if (p_param->length != 0U) {
            if (handle_trsp_command(p_param->data, p_param->length)) {
                break;
            }
            (void)hosal_uart_send(&trsp_uart_dev, p_param->data, p_param->length);
        }
        break;

    case BLESERVICE_TRSPS_UDATRW01_READ_EVENT:
        /* answer a read request with a fixed string */
        ...
        break;
    }
}
```

### 3.4 UART 到 BLE 的資料路徑 { #34-uart-to-ble-data-path }

TRSP UART 以中斷 RX 模式運作。`uart_data_handler()` 會累積字元，並在一行結束（`\n` 或 `\r`）
或緩衝區達到 `g_trsp_mtu - 3` bytes 時送出緩衝區內容 —
這是在協商後的 MTU 下，單一 notification 所能容納的最大 payload：

```
UART1 RX ISR
   uart0_rx_callback() ─► uart_data_handler(ch)
        │  on '\n'/'\r' or (index >= g_trsp_mtu - 3)
        v
   trsp_data_send_from_isr(buffer, length)
        │  copy into g_rx_buffer[g_uart_index] (UART_BUFF_DEPTH = 2)
        v
   ble_app_request_set(APP_TRSP_P_HOST_ID, APP_REQUEST_TRSPS_DATA_SEND, true)
        │
        v
   "app-ble": app_peripheral_handler()
        │  ble_svcs_trsps_server_send(... hdl_udatni01 ...)
        │  notification if the CCCD selects notify, indication if it selects indicate
        v
   BLE client
```

兩個緩衝區輪流使用，而 `g_data_send_pending` 提供反壓（back-pressure）：當有傳送
尚未完成時，新的 ISR 資料會被丟棄，而不是覆寫尚未傳送的緩衝區。
若傳送失敗，該請求會重新排入 queue。

### 3.5 頻內 command { #35-in-band-commands }

`handle_trsp_command()` 會在接收到的 TRSP payload 被轉送到 UART 之前先行檢查，這
讓 BLE client 不需要額外的 GATT service 就能控制 Zigbee 端。此範例實作了
一個 command：

```c
static bool handle_trsp_command(const uint8_t *data, uint16_t length) {
    static const uint8_t leave_cmd[] = "Leave";

    if ((length == (sizeof(leave_cmd) - 1U)) &&
        (memcmp(data, leave_cmd, sizeof(leave_cmd) - 1U) == 0)) {
        printf("TRSP command: Leave -> factory reset\n");
        ZB_THREAD_SAFE(zigbee_do_factory_reset();)
        return true;
    }

    return false;
}
```

回傳 `true` 表示已消耗該 payload，因此不會回送到 UART。若要新增 command，請擴充此
函式 — 並請記得它執行於 `app-ble` task，因此每個 ZBOSS 呼叫都需要
`ZB_THREAD_SAFE()`（§1.3）。

---

## 4. 執行 Demo { #4-running-the-demo }

### 4.1 前置條件 { #41-prerequisites }

* **一片 RT58x EVB**，已燒錄本範例。支援的目標：RT582、RT583、RT584H、RT584HA4 與
  RT584L EVB。
* **一個可加入的 Zigbee 網路** — 任何已啟用 permit-join 的 Zigbee 3.0 coordinator。
* **一個 BLE client** — 能瀏覽 GATT service 並寫入 characteristic 的手機 App 或 PC 工具；
  FOTA 更新另外還需要 Rafael 行動應用程式。
* **序列埠連線：**

  | 用途 | UART | 腳位 | 設定 |
  |---|---|---|---|
  | 除錯主控台（log 輸出） | UART0 | TX GPIO17, RX GPIO16 | 115200 8N1 |
  | TRSP 操作 UART | UART1 | TX GPIO28, RX GPIO29 | 115200 8N1（可設定，§1.5） |

  只要有除錯主控台就足以跟著操作 demo。只有在想測試雙向透傳時，才需要將 TRSP UART 連接到第二個終端機。

### 4.2 編譯與燒錄 { #42-build-and-flash }

```bash
cmake -DCUSTOM_CONFIG_DIR="examples/zigbee-ble/zb-ble-lighting-app/default-RT582-EVB.config" \
      -S . -B build_zb_ble -G Ninja
cmake --build build_zb_ble -j16
```

請確認 `arm-none-eabi-gcc`、`cmake` 與 `ninja` 位於 PATH 中。請參閱
[設定指南](../SDK_Setup/sdk_setup.md)。CMake 會在第一次建立
建置目錄時設定 generator。若之後要更換 generator，請刪除建置目錄，
再重新執行 cmake command。

編譯後會將映像檔寫入建置目錄，檔名為 `zb-ble-lighting-app_<CHIP>.elf/.bin/.hex`。
toolchain 設定與 Rafael extension 請參閱[設定指南](../SDK_Setup/sdk_setup.md)。
燒錄程序請參閱[編譯範例](../SDK_Setup/sdk_build_examples.md)。

若要變更設定，請在儲存庫根目錄執行 `python3 -m menuconfig`，並將結果儲存覆寫
範例的 `.config` 檔案。

### 4.3 加入 Zigbee 網路 { #43-joining-a-zigbee-network }

Reset 後，裝置會記錄其版本與 MAC 位址、啟動兩個堆疊並開始 network
steering。成功後，主控台會回報網路參數：

```
zb-ble-lighting-app version : <version>
15p4 MAC Address : XX:XX:XX:XX:XX:XX:XX:XX
ZigBee APP init
BLE advertising
ZigBee APP joined
startup status: onoff = 0, level = 1
Protocol: Zigbee
PAN ID: 1213, Short Addr: 4E8D, Channel: 12
```

兩個應用程式 task 各自獨立輸出 log，因此 Zigbee 與 BLE 各行之間的確切交錯順序
每次開機都可能不同。

若沒有任何網路接受該裝置，會引發 `ZB_APP_EVENT_NOT_JOINED`，並由
`bdb_start_top_level_commissioning(ZB_BDB_NETWORK_STEERING)` 重試。請在
coordinator 上啟用 permit-join 並 reset 裝置，以立即重試。網路參數是持久保存的，因此在重新開關電源
之後，裝置無需重新配置（commissioning）即可重新加入先前的網路。

請注意，BLE peripheral 全程都在廣播 — 它不會等待 Zigbee 端
加入網路，加入網路也不會中斷廣播。

### 4.4 透過 Zigbee 控制燈具 { #44-controlling-the-light-over-zigbee }

裝置加入網路後，燈具會回應 endpoint 1 上的標準 ZCL command：

| Cluster | 行為 |
|---|---|
| On/Off | On、Off 與 Toggle 會在目前 level 與 0 之間切換 PWM 輸出；支援 off-with-effect 與 on-with-timed-off |
| Level Control | Move、Step 與 Move-to-Level 會對 PWM 輸出調光，含與不含 On/Off 連動；漸變由 timer 驅動 |
| Identify | 在 `IdentifyTime` 的期間內，以 50 % 每 200 ms 閃爍輸出，然後還原先前的狀態 |
| Groups | 最多 16 個群組成員身分，儲存於 `scenedb` |
| Scenes | 最多 16 個 scene，儲存 On/Off 狀態、level 與轉換時間，儲存於 `scenedb` |

開機行為遵循 `StartUpOnOff` 與 `StartUpCurrentLevel` 屬性，這些屬性會在裝置加入網路時
從 `startupdb` 還原。

### 4.5 透過 BLE 連線 { #45-connecting-over-ble }

裝置以 **`LIGHTING_TRSP`** 為名稱廣播，廣播間隔為 100 ms；完整的 local
name 位於 scan response 中。使用任何 BLE client 連線後，您應該會看到主控台回報
連線與協商後的 MTU：

```
BLE advertising
BLE connected, ID=0
BLE MTU=247
BLE conn updated, ID=0
```

GATT 資料庫提供 GAP、GATT、Device Information、TRSP（§3.1）與 FOTA。斷線時，
裝置會記錄原因並自動重新開始廣播。

### 4.6 透明資料傳輸 { #46-transparent-data-transfer }

**BLE 到 UART：** 將 payload 寫入 `UDATRW01` characteristic
（`505152535455565758595A5B5C5D5E5F`），可使用 write 或 write-without-response。除非
符合某個頻內 command，否則這些 byte 會出現在 TRSP UART（UART1，115200 8N1）上。

**UART 到 BLE：** 在 `UDATNI01`（`303132333435363738393A3B3C3D3E3F`）上啟用 notification，
然後在 TRSP UART 終端機中輸入一行。當您按下 Enter 時，該行會以
notification 傳送，若達到 `MTU - 3` bytes 則會更早傳送。若未針對 notification 或 indication 啟用
CCCD，則不會傳送任何資料。

### 4.7 透過 BLE 恢復原廠設定 { #47-factory-reset-over-ble }

將字串 `Leave` 寫入 `UDATRW01`，會把 Zigbee 端 reset 為全新出廠狀態：

```
TRSP command: Leave -> factory reset
Device do factory reset
```

其順序為 `zigbee_do_factory_reset()` → `zb_bdb_reset_via_local_action()` →
`ZB_ZDO_SIGNAL_LEAVE`（`leave_type == ZB_NWK_LEAVE_TYPE_RESET`），這會將持久性
資料集 reset 為預設值、抹除 FOTA bank-information sector、等待 300 ms，然後呼叫
`sys_software_reset()`。由於裝置會重新開機，BLE 連線也會中斷；重新開機之後，
它會再次廣播，並從頭開始 network steering。

不使用 BLE client 也可以達成相同的恢復原廠設定，方法是在短時間內連續對裝置開關電源五次
（§2.11）。

---

## 5. 韌體更新（OTA） { #5-firmware-update-ota }

### 5.1 概觀 { #51-overview }

此範例包含兩條獨立的韌體更新路徑：

| | BLE FOTA | Zigbee OTA Upgrade |
|---|---|---|
| 傳輸方式 | BLE 連線，FOTA GATT service | Zigbee 網路，OTA Upgrade cluster |
| 對端 | 手機 App／PC 工具 | Zigbee OTA server（coordinator 或 gateway） |
| 應用程式端 | `ble_trsp_app.c`（`ble_fota_*`） | Endpoint 10 OTA client，`zcl_construction.c` |
| 前置條件 | 已建立 BLE 連線 | 裝置已加入 Zigbee 網路 |
| 文件 | [RT58x BLE SDK OTA Guide](../BLE/RT58x_BLE_SDK_OTA_Guide.md) | 見下方 §5.3 |

兩者都會將新映像檔寫入相同的雙 bank flash 配置，並在下一次 reset 時由 bootloader 套用，因此**同一時間只能進行一個更新**。

### 5.2 透過 BLE 更新韌體（FOTA） { #52-firmware-update-over-ble-fota }

完整的 BLE FOTA 程序 — 雙 bank flash 配置、建置含系統
資訊的 BLE `.bin`、使用 PC 工具產生 FOTA bin 檔案、從行動 App 執行更新，
以及 FOTA command／資料協定 — 皆記載於
**[RT58x BLE SDK OTA Guide](../BLE/RT58x_BLE_SDK_OTA_Guide.md)**。該程序可原封不動地套用於本
範例；本節僅說明範例如何串接 FOTA service。

**Service。** `ATT_FOTAS_SERVICE` 是屬性資料庫的一部分（§3.2），並在
`server_profile_init()` 的最後進行初始化：

```c
return ble_svcs_fotas_init(host_id, BLE_GATT_ROLE_SERVER,
                           &p_profile_info->svcs_info_fotas,
                           ble_svcs_fotas_evt_handler);
```

**初始化。** `ble_init()` 以 `ble_fota_fw_buffer_flash_check()` 作結 — 它會在任何傳輸開始之前驗證
更新 bank — 隨後是 `ble_fota_init()`。

**Command 與資料處理。** Service handler 會將兩個 characteristic 都轉送至 FOTA 狀態
機，並（重新）啟動驅動它的 timer：

```c
static void ble_svcs_fotas_evt_handler(ble_evt_att_param_t *p_param) {
    if (p_param->gatt_role != BLE_GATT_ROLE_SERVER) {
        return;
    }

    switch (p_param->event) {
    case BLESERVICE_FOTAS_DATA_WRITE_WITHOUT_RSP_EVENT:
        ble_fota_data(p_param->host_id, p_param->length, p_param->data);
        (void)fota_sw_timer_start();
        break;

    case BLESERVICE_FOTAS_COMMAND_WRITE_EVENT:
        ble_fota_cmd(p_param->host_id, p_param->length, p_param->data);
        (void)fota_sw_timer_start();
        break;
    }
}
```

**Timer。** `g_fota_timer` 是在 `ble_trsp_app_init()` 中建立、每 1 秒自動重新載入的 FreeRTOS timer。
其 callback 只在連線期間執行；當 `ble_fota_timertick()` 回傳 `EXPIRED` 時，它會
投遞 `APP_REQUEST_FOTA_TIMER_EXPIRY`，讓 `ble_fota_timerexpiry_handler()` 在 task context
中執行，而不是在 timer service task 中執行。

**斷線。** 斷線 handler 會呼叫 `ble_fota_disconnect()`，使被中斷的
傳輸能乾淨地放棄，下一次連線可以重新開始。

**結果回報。** 在 bootloader 套用映像檔之後，`zb_app_ota_status_chk()`（於啟動時由
`zigbee_app_init()` 呼叫）會讀取 bank 資訊，當
`fotabank_ready == FOTA_IMAGE_READY` 且 `fota_result == FOTA_RESULT_SUCCESS` 時記錄 `OTA success`，並抹除該 sector，
使結果只會回報一次。

### 5.3 透過 Zigbee 更新韌體（OTA Upgrade Cluster） { #53-firmware-update-over-zigbee-ota-upgrade-cluster }

Endpoint 10 帶有一個 OTA Upgrade **client**，因此裝置也可由 Zigbee OTA
server 更新。此 client 並非在開機時啟動，而是在裝置加入網路後兩秒，由
`zboss_signal_handler()` 啟動：

```c
ZB_SCHEDULE_APP_ALARM(zb_zcl_ota_upgrade_init_client, param,
                      ZB_MILLISECONDS_TO_BEACON_INTERVAL(2 * 1000));
```

client 屬性在 `zcl_construction.c` 中宣告，應用程式可透過 `zigbee_api.h` 讀取或更新：

| 存取函式 | 屬性 |
|---|---|
| `z_get_upgrade_server_addr()` | `UpgradeServerID` |
| `z_get_file_version()` / `z_set_file_version()` | `CurrentFileVersion`（預設 `0x01010101`） |
| `z_set_OTA_status()` | `ImageUpgradeStatus` |
| `z_set_OTA_downloaded_file_version()` | `DownloadedFileVersion` |
| `z_set_OTA_downloaded_file_offset()` | `FileOffset` |

目前的檔案版本會由 `zb_app_ota_status_chk()` 在啟動時記錄，該函式同時也執行
§5.2 所述的 bank 資訊檢查 — 兩條更新路徑使用的是同一套機制。

### 5.4 注意事項與限制 { #54-notes-and-limitations }

* **一次只能進行一個更新。** 兩條路徑都以同一個更新 bank 為目標。請勿在 BLE FOTA 傳輸進行中
  啟動 Zigbee OTA 下載，反之亦然。
* **避免在配置（commissioning）期間更新。** 當 Zigbee 堆疊正在進行 network steering 或
  重新加入網路時，無線電忙於掃描，BLE 可用的共用無線電工作週期會
  大幅下降。請只在裝置已加入網路（或已停止重試）之後，再開始 BLE FOTA 傳輸，
  若在更新中途開始配置，傳輸速度也會變慢。
* **Watchdog 餘裕。** WDT 逾時必須大於映像檔處理最長的單次突發時間 —
  在堆疊運作期間將區塊寫入 flash。若您縮短 `WDT_TIMEOUT_MS` 或在
  FOTA 路徑中增加工作，請重新檢查這一點（§2.11）。
* **重新開機計數器並不感知更新。** 連續五次 reset 會觸發 Zigbee 恢復原廠設定，
  這會抹除網路憑證，但不會抹除韌體。若新映像檔反覆
  reset，裝置最後會以全新出廠狀態回復。
* **Bank 位址依晶片而異。** `FOTA_UPDATE_BANK_INFO_ADDRESS`、
  `FOTA_UPDATE_BUFFER_FW_ADDRESS`、`SIZE_OF_FOTA_BANK` 與 `APP_START_ADDRESS` 依晶片分別定義
  於
  [`components/common/fota/Include/fota_define.h`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/components/common/fota/Include/fota_define.h)；
  另請參閱 [Flash 配置總覽](../SDK_Overview/Flash_Layout_Overview.md)。

---

## 參考資料 { #references }

* [RT58x BLE SDK OTA Guide](../BLE/RT58x_BLE_SDK_OTA_Guide.md) — 完整的 BLE FOTA 程序
* [RT58x BLE SDK Service & Profile Guide](../BLE/RT58x_BLE_SDK_Service_Profile_Guide.md) — 建立與組合 GATT service
* [RT58x BLE SDK Application Guide](../BLE/RT58x_BLE_SDK_Application_Guide.md) — 單一協定的 BLE 範例，包含 `periph-trsp-fota`
* [Zigbee Application Note](../Zigbee/zigbee_application_note.md) — 單一協定的 Zigbee 範例與軟體流程
* [設定指南](../SDK_Setup/sdk_setup.md)：toolchain、編譯、燒錄、UART 與 JLink 除錯
* [編譯範例](../SDK_Setup/sdk_build_examples.md) — 從 VS Code Rafael extension 進行編譯
* [Flash 配置總覽](../SDK_Overview/Flash_Layout_Overview.md) — flash 區域與 FOTA bank
* [`examples/zigbee-ble/zb-ble-lighting-app`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/zigbee-ble/zb-ble-lighting-app) — 本指南所說明的範例
