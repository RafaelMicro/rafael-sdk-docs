# RT58x BLE SDK 使用者指南 { #rt58x-ble-sdk-user-guide }

## 簡介 { #introduction }

本文件是使用 Rafael RT58x BLE SDK 開發 BLE 應用程式的參考資料。

---

## 目錄 { #table-of-contents }

1. [BLE SDK 架構](#1-ble-sdk-architecture)
   1. [BLE SDK 資料夾階層](#11-ble-sdk-folder-hierarchy)
      1. [BLE 原始碼](#111-ble-sources)
      2. [BLE 範例專案](#112-ble-demo-projects)
   2. [BLE 系統架構](#12-ble-system-architecture)
      1. [BLE Task 定義與優先權](#121-ble-task-definition-and-priority)
      2. [BLE Task 架構](#122-ble-task-architecture)
      3. [BLE 事件處理流程](#123-ble-event-handling-flow)
2. [BLE 應用程式開發](#2-ble-application-development)
   1. [BLE 應用程式流程](#21-ble-application-flow)
   2. [BLE 初始化](#22-ble-initialization)
   3. [BLE 主迴圈](#23-ble-main-loop)
   4. [BLE 事件處理函式](#24-ble-event-handler)
   5. [BLE Service 事件處理（選用）](#25-ble-service-event-handle-optional)
3. [BLE Profile 實作](#3-ble-profile-implementation)
   1. [步驟 1 與 2：實作 Service 與 Profile](#31-step-1--2-implement-services-and-profiles)
   2. [步驟 3：實作 BLE Profile 的使用者資料](#32-step-3-implement-user-data-for-ble-profiles)
4. [BLE SDK API](#4-ble-sdk-apis)
   1. [BLE Common API](#41-ble-common-apis)
   2. [BLE Advertising API](#42-ble-advertising-apis)
   3. [BLE Scan API](#43-ble-scan-apis)
   4. [BLE GAP API](#44-ble-gap-apis)
   5. [BLE ATT 與 GATT API](#45-ble-att-and-gatt-apis)
   6. [BLE Security API](#46-ble-security-apis)
   7. [BLE Privacy API](#47-ble-privacy-apis)
   8. [BLE Connect CTE API](#48-ble-connect-cte-apis)
   9. [BLE Extended 與 Periodic Advertising API](#49-ble-extended--periodic-advertising-apis)
   10. [BLE L2CAP API](#410-ble-l2cap-apis)

---

## 1. BLE SDK 架構 { #1-ble-sdk-architecture }

BLE 上層——BLE application 與 BLE Host——透過 HCI 層中的 HCI command 與 BLE Controller 通訊：

```
 ┌─────────────────────────────┐
 │      BLE Application        │   examples/bluetooth-le/**
 ├─────────────────────────────┤
 │  GAP / L2CAP / ATT / GATT   │   BLE Host core (prebuilt library)
 │  / SMP (BLE Host)           │   components/network/bluetooth/ble-host/ble-cmd-api
 ├─────────────────────────────┤
 │       HCI (cmd / event)     │   components/network/bluetooth/ble-host/hci
 ├─────────────────────────────┤
 │       BLE Controller        │   RF/Link-Layer, platform HAL (hosal_rf.c)
 └─────────────────────────────┘
```

GAP、L2CAP、ATT、GATT 與 SMP 會依各晶片家族編譯成靜態函式庫
（例如 RT584H/RT584HA4/RT584L/RF1301 使用 `libCM33_ble_host.a`，RT581/RT582/RT583 使用 `libCM3_ble_host.a`）。
BLE Host core 以此預先編譯的函式庫形式提供——其原始碼不包含在發佈的 SDK 目錄樹中，因此本文後續提到的任何 host-core 內部細節
（task 名稱、優先權等），請視為預先編譯函式庫的行為背景說明，而不是可供瀏覽的資料夾。

BLE command API 層（`ble-cmd-api`）與各 profile 的 service（`ble-service`）則編譯成
獨立的靜態函式庫（`libble_cmd_api.a`、`libble_service.a`），並連結至應用程式中。
這些資料夾是應用程式實際應該針對其開發的 API 介面（`ble_cmd_*` /
`ble_svcs_*`，於本文件中說明）。

本節介紹 Rafael RT58x BLE SDK 的資料夾階層，以及 BLE 應用程式所使用的 FreeRTOS task 階層。

### 1.1 BLE SDK 資料夾階層 { #11-ble-sdk-folder-hierarchy }

#### 1.1.1 BLE 原始碼 { #111-ble-sources }

BLE stack 原始碼位於
[`components/network/bluetooth/ble-host/`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/components/network/bluetooth/ble-host) 底下：

```
components/network/bluetooth/
├── ble-host/
│   ├── ble-cmd-api/            BLE Command API & Definitions
│   │   ├── include/            one header per API group:
│   │   │   ble_common.h, ble_advertising.h, ble_scan.h, ble_gap.h, ble_att_gatt.h,
│   │   │   ble_security_manager.h, ble_privacy.h, ble_connect_cte.h,
│   │   │   ble_extended_advertising.h, ble_l2cap.h, ble_event.h, ble_api.h,
│   │   │   ble_host_ref.h, ble_host_cmd.h, ble_hci_error.h, ble_uuid.h
│   │   └── src/
│   │       ble_cmd_common.c, ble_cmd_advertising.c, ble_cmd_scan.c, ble_cmd_gap.c,
│   │       ble_cmd_att_gatt.c, ble_cmd_security_manager.c, ble_cmd_privacy.c,
│   │       ble_cmd_connect_cte.c, ble_cmd_extended_advertising.c, ble_cmd_l2cap.c,
│   │       ble_host_ref.c
│   ├── hci/                    HCI command/event layer
│   │   ├── include/  ble_hci.h, ble_hci_event.h, hci_cmd*.h
│   │   └── src/       hci_cmd_*.c, hci_event.c
│   ├── ble-service/             one subfolder per profile
│   │   ├── common/, gaps/, gatts/, dis/, trsps/, bas/, bls/, hrs/, hids/, ots/,
│   │   └── esls/, fota/, matter/, mesh_prov/, mesh_proxy/
│   │       each profile: include/ble_service_<name>.h + src/ble_service_<name>.c
│   ├── fota/                    BLE FOTA (firmware-over-the-air) support
│   └── uecc/                    micro-ecc crypto library (used by LE Secure Connections)
├── ble-mesh/                    BLE Mesh stack — separate component, not covered by this guide
└── hci_bridge/                  HCI-over-transport bridge (AT-command / dongle style demos)
```

預先編譯的函式庫是透過
[`components/network/bluetooth/ble-host/CMakeLists.txt`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/components/network/bluetooth/ble-host/CMakeLists.txt)
中的 `sdk_generate_library(...)` 依各晶片家族產生的。

#### 1.1.2 BLE 範例專案 { #112-ble-demo-projects }

BLE 範例／範例專案位於
[`examples/bluetooth-le/`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/bluetooth-le) 底下，分為 5 個類別：

```
examples/bluetooth-le/
├── central/
│   ├── central-trsp/            TRSP central demo
│   ├── central-data-rate/       Throughput/data-rate test central
│   └── central-esl-ap/          Electronic Shelf Label Access Point
├── peripheral/
│   ├── periph-trsp/              TRSP peripheral demo
│   ├── periph-trsp-fota/         TRSP + FOTA combined demo
│   ├── periph-data-rate/         Throughput/data-rate test peripheral
│   ├── periph-hrs/               Heart Rate Service
│   ├── periph-hogp/              HID over GATT
│   ├── periph-esl/               Electronic Shelf Label peripheral
│   └── periph-iot-test/
├── multi-link/
│   ├── multi-1c1p/               1 Central + 1 Peripheral
│   └── power-management/         Low-power multi-link demo
├── mesh/
│   ├── gateway/                  BLE Mesh ↔ gateway bridge
│   └── lightness-trsp/           BLE Mesh lightness model + TRSP
└── others/
    ├── at-command/               AT-command / HCI-bridge style control
    └── ibeacon/
```

每個範例專案都遵循下列內部結構（以 `periph-trsp` 作為標準範例）：

```
periph-trsp/
├── CMakeLists.txt, Kconfig
├── default-RT581-EVB.config, default-RT582-EVB.config, ... (one per supported chip/EVB)
├── ble-app-profile/
│   ├── include/ble_profile.h
│   └── src/ble_profile_app.c, ble_profile_def.c
├── periph-trsp/                  (app-specific folder, named after the project itself)
│   ├── include/ble_app.h
│   └── src/main.c
├── rtos/                         FreeRTOS config/CMakeLists for this project
└── build/                        ninja/cmake output (.elf/.bin/.hex/.map)
```

編譯時期的選項（例如 `BLE_SUPPORT_NUM_CONN_MAX`）是 Kconfig 選項
（`default-<CHIP>-EVB.config` 中的 `CONFIG_BLE_SUPPORT_NUM_CONN_MAX=1`），透過專案 `CMakeLists.txt` 中的
`sdk_add_compile_options(...)` 傳遞給編譯器。

關於如何編譯與執行各個範例的更多細節，請參閱
`RT58x_BLE_SDK_Application_Guide.md`（見 `docs/BLE/RT58x_BLE_SDK_Application_Guide.md`）。

### 1.2 BLE 系統架構 { #12-ble-system-architecture }

BLE SDK 會建立數個 FreeRTOS task，用來處理 RF/HCI 處理、BLE host 處理、
command 傳輸，以及應用程式本身。

#### 1.2.1 BLE Task 定義與優先權 { #121-ble-task-definition-and-priority }

| Task | 建立位置 | 備註 |
|---|---|---|
| `"hoasl-rf"`（RF/controller 由 ISR 驅動的處理 task） | `components/platform/hosal/<chip>_hosal/Src/hosal_rf.c`（`hosal_rf_init()` → `xTaskCreate(__rf_proc, "hoasl-rf", ..., E_TASK_PRIORITY_HOSAL, ...)`） | 位於平台 HAL 層。處理 RF/Link-Layer 中斷，並將 HCI 事件往上傳遞給 host。 |
| `"HOST_SUBSYSTEM"` | BLE Host core 內部，位於 `ble_host_subsystem_init()` 中（預先編譯的函式庫） | 優先權由 `p_priority->ble_host_level` 傳入。 |
| `"Host_TX"` | BLE Host core 內部，位於 `task_host_tx_init()` 中（由 `ble_host_subsystem_init()` 呼叫；預先編譯的函式庫） | 優先權由 `p_priority->hci_tx_level` 傳入。負責將 command／ACL 資料從 host 傳送至 HCI。 |
| 名為 `"main"` 的 task，執行 `app_main_task()` | 範例自己的 `main.c`，例如 `examples/bluetooth-le/peripheral/periph-trsp/periph-trsp/src/main.c:1401`（`xTaskCreate(app_main_entry, "main", ..., E_TASK_PRIORITY_APP, NULL)`） | 每個範例的 `main()` 都會建立一個名為 `"main"` 的 task；BLE 專用的迴圈為 `app_main_task()`，由 `app_main_entry()` 呼叫。它同時處理應用程式請求與 BLE general/service/L2CAP 事件，透過同一個訊息佇列分派——`ble_app_event_cb()` / `ble_service_data_cb()` / `ble_l2cap_data_cb()` 是 host 回呼函式，會將 TLV 訊息推入應用程式 task 所讀取的同一個佇列（`g_app_msg_q`）。 |

兩個 BLE 內部 task 的優先權，是由應用程式以 `ble_task_priority_t`（`ble_host_level`、`hci_tx_level`）的形式
傳入 `ble_host_stack_init()` 來提供：

```c
// examples/bluetooth-le/peripheral/periph-trsp/periph-trsp/src/main.c
ble_task_priority_t ble_task_level;
ble_task_level.ble_host_level = configMAX_PRIORITIES - 7;
ble_task_level.hci_tx_level   = configMAX_PRIORITIES - 6;
ble_host_stack_init(&ble_task_level);
```

（`ble_task_priority_t` 定義於
[`ble-host/ble-cmd-api/include/ble_api.h`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/components/network/bluetooth/ble-host/ble-cmd-api/include/ble_api.h)。）

##### 1.2.1.1 RF / HCI 處理（`hoasl-rf`） { #1211-rf-hci-processing-hoasl-rf }

在平台 HAL 層級處理 RF/Link-Layer 中斷、HCI command、ACL 資料與事件。

##### 1.2.1.2 BLE Host Task（`HOST_SUBSYSTEM`） { #1212-ble-host-task-host_subsystem }

BLE Host 子系統：GAP/L2CAP/ATT/GATT/SMP 處理（`ble_host_subsystem_handle`）。

##### 1.2.1.3 BLE cmd transport Task（`Host_TX`） { #1213-ble-cmd-transport-task-host_tx }

將應用程式的 command／ACL 資料從 host 傳送至 HCI 層（`task_tx_handle`）。

##### 1.2.1.4 BLE Application Task（執行 `app_main_task()` 的 `"main"`） { #1214-ble-application-task-main-running-app_main_task }

同時處理應用程式請求（`APP_REQUEST_*`）與 BLE general/service/L2CAP 事件，透過
同一個訊息佇列分派——請參閱 [2.3](#23-ble-main-loop)。

#### 1.2.2 BLE Task 架構 { #122-ble-task-architecture }

接收路徑——RF/HCI 事件向上傳遞至應用程式：

```
 hosal_rf.c ("hoasl-rf")
     │  RF/Link-Layer ISR → HCI events
     ▼
 "HOST_SUBSYSTEM" task
 (BLE Host core, prebuilt)
     │  GAP/L2CAP/ATT/GATT/SMP processing
     ▼
 ble_host_callback_set() callbacks
 (ble_app_event_cb / ble_service_data_cb / ble_l2cap_data_cb)
     │  push ble_tlv_t onto g_app_msg_q
     ▼
 app_main_task()  (task "main")
     • QUEUE_TYPE_APP_REQ    → ble_app_main() → app_<role>_handler()
     • QUEUE_TYPE_OTHERS/APP_GENERAL_EVENT → ble_evt_handler()
     • QUEUE_TYPE_OTHERS/APP_SERVICE_EVENT → per-service att_handler() via att_db_link[]
     • QUEUE_TYPE_OTHERS/APP_L2CAP_DATA_EVENT
```

傳送路徑——應用程式發出 command，並向下流向 RF controller：

```
 app_main_task()  (task "main")
     │  app_<role>_handler() calls a command API, e.g. ble_cmd_adv_enable()
     ▼
 ble-cmd-api  (ble_cmd_*.c, e.g. ble_cmd_advertising.c)
     │  builds the HCI command and calls an hci_cmd_*() function, e.g. hci_le_set_adv_enable_cmd()
     ▼
 HCI layer (ble-host/hci, e.g. hci_cmd_advertising.c)
     │  host_send_cmd_to_hci() posts onto the HCI common queue (g_hci_common_handle)
     ▼
 "Host_TX" task
 (BLE Host core, prebuilt)
     │  drains the queue, hands the command/ACL data to the controller
     ▼
 hosal_rf.c ("hoasl-rf")  →  RF/Link-Layer  →  over the air
```

#### 1.2.3 BLE 事件處理流程 { #123-ble-event-handling-flow }

RF/HCI 處理 task 負責處理來自 BLE controller 的 BLE 事件（由 ISR 驅動，註冊於
平台 HAL 中）。`HOST_SUBSYSTEM` task 處理該事件、執行相關的 host 端
設定，並且——若該事件需要傳遞給應用程式——會呼叫已註冊的回呼函式
（`ble_host_callback_set(APP_GENERAL_EVENT / APP_SERVICE_EVENT / APP_L2CAP_DATA_EVENT, ...)`）。
這些回呼函式會將以 TLV 包裝的事件複本放入應用程式自己的佇列
（`g_app_msg_q`），再由 `app_main_task()` 在其 `for (;;) { xQueueReceive(...); }` 迴圈中取出處理。

應用程式層級的事件 opcode 定義於 `ble_event.h`
（`components/network/bluetooth/ble-host/ble-cmd-api/include/ble_event.h`），而分派至
特定 service 的處理函式，則是透過 `ble_profile_def.c` 中產生的 `att_db_link[]` 表格完成
（請參閱 [3.2](#32-step-3-implement-user-data-for-ble-profiles)）。

---

## 2. BLE 應用程式開發 { #2-ble-application-development }

本節以 `periph-trsp`（BLE TRSP Peripheral）範例
[`examples/bluetooth-le/peripheral/periph-trsp/periph-trsp/src/main.c`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/bluetooth-le/peripheral/periph-trsp/periph-trsp/src/main.c)
作為具體範例，介紹 Rafael RT58x BLE SDK 中實作的 BLE 應用程式流程。

### 2.1 BLE 應用程式流程 { #21-ble-application-flow }

```
main()
 └─ xTaskCreate(app_main_entry, "main", ..., E_TASK_PRIORITY_APP, NULL)
      └─ app_main_entry()
           ├─ hosal_lpm_init() / hosal_rf_init(HOSAL_RF_MODE_BLE_CONTROLLER)
           ├─ app_init()                      // queues/semaphores + ble_host_stack_init()
           └─ app_main_task()
                ├─ ble_init()                 // once: callbacks, controller, address, profile init
                ├─ ble_app_request_set(ADV_START)
                └─ for (;;) xQueueReceive(g_app_msg_q, ...)
                       ├─ QUEUE_TYPE_APP_REQ    → ble_app_main() → app_peripheral_handler()
                       └─ QUEUE_TYPE_OTHERS     → ble_evt_handler() / service att_handler()
```

BLE controller 與 BLE 應用程式的初始化實作於 `ble_init()` 中，由 `app_main_task()` 發出一次。

應用程式的行為實作於 `ble_app_main()` 中，每當 `app_main_task()`
從佇列收到 `APP_REQUEST` 時就會被呼叫；請使用 `ble_app_request_set()` 將應用程式
請求傳送給 BLE 應用程式 task。

若應用程式 task 收到 `QUEUE_TYPE_APP_REQ` 訊息，就會呼叫 `ble_app_main()`；標記為 `APP_GENERAL_EVENT` 的
`QUEUE_TYPE_OTHERS` 訊息會交給 `ble_evt_handler()`，標記為
`APP_SERVICE_EVENT` 的訊息則會透過 `att_db_link[]` 路由至已註冊的各 service 處理函式。第三種標記
`APP_L2CAP_DATA_EVENT` 保留給 L2CAP 資料使用，但 `periph-trsp` 範例中尚未處理。

### 2.2 BLE 初始化 { #22-ble-initialization }

RT58x BLE 一般初始化，實作於 `ble_init()`（`main.c:1210`）：

1. 使用 `ble_host_callback_set(APP_GENERAL_EVENT | APP_SERVICE_EVENT | APP_L2CAP_DATA_EVENT, ...)`
   註冊應用程式的 event/service/L2CAP 資料回呼函式。
2. 透過 `ble_cmd_phy_controller_init()` 初始化 BLE controller（PHY 與 Link Layer）。
3. 設定裝置位址——若有 OTP unique code 則使用之（`ble_cmd_read_unique_code()` +
   `ble_cmd_write_identity_resolving_key()`），否則使用固定的 `DEVICE_ADDR`。
4. 初始化 resolvable address 與偏好的 data length。
5. 透過 `server_profile_init()` 初始化 BLE service/profile。（選用）

```c
static ble_err_t ble_init(void)
{
    ble_err_t status;
    ble_unique_code_format_t unique_code_param;
    ble_gap_addr_t device_addr_param;

    status = BLE_ERR_OK;
    do
    {
        status = ble_host_callback_set(APP_GENERAL_EVENT, ble_app_event_cb);
        if (status != BLE_ERR_OK) break;

        status = ble_host_callback_set(APP_SERVICE_EVENT, ble_service_data_cb);
        if (status != BLE_ERR_OK) break;

        status = ble_host_callback_set(APP_L2CAP_DATA_EVENT, ble_l2cap_data_cb);
        if (status != BLE_ERR_OK) break;

        status = ble_cmd_phy_controller_init();
        if (status != BLE_ERR_OK) break;

        status = ble_cmd_read_unique_code(&unique_code_param);
        if (status == BLE_ERR_OK)
        {
            device_addr_param.addr_type = unique_code_param.addr_type;
            memcpy(&device_addr_param.addr, &unique_code_param.ble_addr, 6);
            status = ble_cmd_device_addr_set((ble_gap_addr_t *)&device_addr_param);
            if (status != BLE_ERR_OK) break;
            status = ble_cmd_write_identity_resolving_key((ble_sm_irk_param_t *)&unique_code_param.ble_irk[0]);
            if (status != BLE_ERR_OK) break;
        }
        else
        {
            status = ble_cmd_device_addr_set((ble_gap_addr_t *)&DEVICE_ADDR);
            if (status != BLE_ERR_OK) break;
        }

        status = ble_cmd_resolvable_address_init();
        if (status != BLE_ERR_OK) break;

        status = ble_cmd_suggest_data_len_set(BLE_GATT_DATA_LENGTH_MAX);
        if (status != BLE_ERR_OK) break;

        // BLE profile init --> only 1 link (host id = 0)
        status = server_profile_init(APP_TRSP_P_HOST_ID);
        if (status != BLE_ERR_OK) break;
    } while (0);

    return status;
}
```

### 2.3 BLE 主迴圈 { #23-ble-main-loop }

`app_main_task()`（位於 `main.c`）執行應用程式的主迴圈，並透過
`ble_app_request_set()` 對自己傳送應用程式請求，供稍後處理。

應用程式請求的定義（可依各應用程式自訂），位於 `main.c`：

```c
typedef enum
{
    APP_REQUEST_IDLE = 0x00,
    APP_REQUEST_ADV_START,
    APP_REQUEST_TRSPS_DATA_SEND,
} app_request_t;
```

`ble_app_request_set()`——以 `request` 呼叫即可控制應用程式流程。若從 ISR 中呼叫，
請將 `from_isr` 設為 `true`；否則設為 `false`。它使用計數型 semaphore（`semaphore_app` /
`semaphore_isr`）來限制可排入佇列的待處理請求數量：

```c
static bool ble_app_request_set(uint8_t host_id, app_request_t request, bool from_isr)
{
    app_queue_t p_app_q;

    p_app_q.event = 0; // from BLE
    p_app_q.param_type = QUEUE_TYPE_APP_REQ;
    p_app_q.param.app_req.host_id = host_id;
    p_app_q.param.app_req.app_req = request;

    if (from_isr == false)
    {
        if (xSemaphoreTake(semaphore_app, 0) == pdTRUE)
        {
            p_app_q.from_isr = false;
            if (xQueueSendToBack(g_app_msg_q, &p_app_q, 0) != pdTRUE)
            {
                xSemaphoreGive(semaphore_app);
                return false;
            }
        }
        else
        {
            return false;
        }
    }
    else
    {
        BaseType_t context_switch = pdFALSE;
        if (xSemaphoreTakeFromISR(semaphore_isr, &context_switch) == pdTRUE)
        {
            p_app_q.from_isr = true;
            if (xQueueSendToBackFromISR(g_app_msg_q, &p_app_q, &context_switch) != pdTRUE)
            {
                xSemaphoreGiveFromISR(semaphore_isr, &context_switch);
                return false;
            }
        }
        else
        {
            return false;
        }
    }
    return true;
}
```

`ble_app_main()` 會分派至各角色專用的處理函式——此應用程式流程可針對 peripheral 與 central 角色實作，
連線數為 0 到 *n* 條，其中 *n* 小於或等於 `BLE_SUPPORT_NUM_CONN_MAX`（Kconfig `CONFIG_BLE_SUPPORT_NUM_CONN_MAX`）。連線
資訊定義於 `ble_profile_def.c`、`ble_profile_app.c` 與 `ble_profile.h`（請參閱
[第 3 章](#3-ble-profile-implementation)）：

```c
static void app_peripheral_handler(app_req_param_t *p_param)
{
    ble_err_t status;
    uint8_t host_id;
    ble_info_link0_t *p_profile_info;

    host_id = p_param->host_id;
    p_profile_info = (ble_info_link0_t *)ble_app_link_info[host_id].profile_info;

    switch (p_param->app_req)
    {
    case APP_REQUEST_ADV_START:
        // ... service data init, set MTU, adv_init(), adv_enable()
        break;
    case APP_REQUEST_TRSPS_DATA_SEND:
        // ... ble_svcs_trsps_server_send()
        break;
    default:
        break;
    }
}

static void ble_app_main(app_req_param_t *p_param)
{
    // Link - Peripheral
    app_peripheral_handler(p_param);
}
```

### 2.4 BLE 事件處理函式 { #24-ble-event-handler }

`ble_evt_handler()` 依事件類型分派；每個 case 都被拆成一個小型的具名處理
函式，以保持分派函式本身簡短：

```c
static void ble_evt_handler(ble_evt_param_t *p_param)
{
    switch (p_param->event)
    {
    case BLE_ADV_EVT_SET_ENABLE:
        handle_adv_set_enable(&p_param->event_param.ble_evt_adv.param.evt_set_adv_enable);
        break;
    case BLE_GAP_EVT_CONN_COMPLETE:
        handle_conn_complete(&p_param->event_param.ble_evt_gap.param.evt_conn_complete);
        break;
    case BLE_GAP_EVT_CONN_PARAM_UPDATE:
        handle_conn_param_update(&p_param->event_param.ble_evt_gap.param.evt_conn_param_update);
        break;
    case BLE_GAP_EVT_PHY_READ:
    case BLE_GAP_EVT_PHY_UPDATE:
        handle_phy_update(&p_param->event_param.ble_evt_gap.param.evt_phy);
        break;
    case BLE_ATT_GATT_EVT_MTU_EXCHANGE:
        handle_mtu_exchange(&p_param->event_param.ble_evt_att_gatt.param.ble_evt_mtu);
        break;
    case BLE_ATT_GATT_EVT_WRITE_SUGGESTED_DEFAULT_DATA_LENGTH:
        handle_write_suggested_default_data_length(&p_param->event_param.ble_evt_att_gatt.param.ble_evt_suggest_data_length_set);
        break;
    case BLE_ATT_GATT_EVT_DATA_LENGTH_CHANGE:
        handle_data_length_change(&p_param->event_param.ble_evt_att_gatt.param.ble_evt_data_length_change);
        break;
    case BLE_GAP_EVT_DISCONN_COMPLETE:
        handle_disconn_complete(&p_param->event_param.ble_evt_gap.param.evt_disconn_complete);
        break;
    default:
        break;
    }
}
```

事件定義位於 `ble_event.h`
（`components/network/bluetooth/ble-host/ble-cmd-api/include/ble_event.h`）。

### 2.5 BLE Service 事件處理（選用） { #25-ble-service-event-handle-optional }

若應用程式支援需要處理 service 事件的 BLE service，請實作 BLE service 處理函式。
請透過該 service 自己的 `_init()` 呼叫來註冊處理函式，例如
`ble_svcs_trsps_init(host_id, role, &info, ble_svcs_trsps_evt_handler)`。在處理函式中，可透過 `p_param` 取得
事件的 GAP 角色、handle 編號與資料：

```c
static void ble_svcs_trsps_evt_handler(ble_evt_att_param_t *p_param)
{
    if (p_param->gatt_role == BLE_GATT_ROLE_SERVER)
    {
        switch (p_param->event)
        {
        case BLESERVICE_TRSPS_UDATRW01_WRITE_EVENT:
        case BLESERVICE_TRSPS_UDATRW01_WRITE_WITHOUT_RSP_EVENT:
            // handle client write
            break;
        case BLESERVICE_TRSPS_UDATRW01_READ_EVENT:
            // handle client read, respond with ble_svcs_data_send(TYPE_BLE_GATT_READ_RSP, ...)
            break;
        default:
            break;
        }
    }
}

static ble_err_t server_profile_init(uint8_t host_id)
{
    ble_err_t status = BLE_ERR_OK;
    ble_info_link0_t *p_profile_info = (ble_info_link0_t *)ble_app_link_info[host_id].profile_info;

    ble_app_link_info[host_id].state = STATE_STANDBY;
    do
    {
        status = ble_svcs_gaps_init(host_id, BLE_GATT_ROLE_SERVER, &(p_profile_info->svcs_info_gaps), NULL);
        if (status != BLE_ERR_OK) break;
        status = ble_svcs_gaps_device_name_set((uint8_t *)DEVICE_NAME_STR, strlen(DEVICE_NAME_STR));
        if (status != BLE_ERR_OK) break;
        status = ble_svcs_gatts_init(host_id, BLE_GATT_ROLE_SERVER, &(p_profile_info->svcs_info_gatts), NULL);
        if (status != BLE_ERR_OK) break;
        status = ble_svcs_dis_init(host_id, BLE_GATT_ROLE_SERVER, &(p_profile_info->svcs_info_dis), NULL);
        if (status != BLE_ERR_OK) break;
        status = ble_svcs_trsps_init(host_id, BLE_GATT_ROLE_SERVER, &(p_profile_info->svcs_info_trsps), ble_svcs_trsps_evt_handler);
        if (status != BLE_ERR_OK) break;
    } while (0);

    return status;
}
```

---

## 3. BLE Profile 實作 { #3-ble-profile-implementation }

在應用程式中實作 BLE profile 有三個步驟：

- **步驟 1**：實作 BLE service（`ble_service_xxx.c` / `ble_service_xxx.h`）。
- **步驟 2**：實作 BLE profile 定義（`ble_profile_def.c`）。
- **步驟 3**：實作 BLE profile 的使用者資料（`ble_profile_app.c` / `ble_profile.h`）。

### 3.1 步驟 1 與 2：實作 Service 與 Profile { #31-step-1-2-implement-services-and-profiles }

[`components/network/bluetooth/ble-host/ble-service/`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/components/network/bluetooth/ble-host/ble-service) 底下可用的 BLE service：

| Service 資料夾 | 說明 |
|---|---|
| `common/` | 共用的 service 基礎架構／型別 |
| `gaps/` | Generic Access Profile Service |
| `gatts/` | Generic Attribute Profile Service |
| `dis/` | Device Information Service |
| `trsps/` | Transparent Service Profile |
| `bas/` | Battery Service |
| `bls/` | Blood Pressure/Body composition 類型的 Service（確切的 profile 請參閱標頭檔） |
| `hrs/` | Heart Rate Service |
| `hids/` | HID over GATT Service |
| `ots/` | Object Transfer Service |
| `esls/` | Electronic Shelf Label Service |
| `fota/` | BLE FOTA service（`ble_service_fotas.*`） |
| `matter/` | Matter-over-BLE commissioning 支援 |
| `mesh_prov/`, `mesh_proxy/` | BLE Mesh Provisioning / Proxy service |

關於建立自訂 BLE service 與 profile 的說明，請參閱
`RT58x_BLE_SDK_Service_Profile_Guide.md`
（`docs/BLE/RT58x_BLE_SDK_Service_Profile_Guide.md`）。

### 3.2 步驟 3：實作 BLE Profile 的使用者資料 { #32-step-3-implement-user-data-for-ble-profiles }

在 `ble_profile_app.c` / `ble_profile.h` 中實作應用程式相關的 profile 定義
（位於各範例自己的 `ble-app-profile/` 資料夾底下，例如
`examples/bluetooth-le/peripheral/periph-trsp/ble-app-profile/`）。請為每個 service 定義最少的
連線數量、為每條連線定義資料結構，若 BLE GATT 角色為 `BLE_GATT_ROLE_CLIENT`，
還需實作 `link0_svcs_handles_get()`。

#### 3.2.1 步驟 3.1：每個 Service 的最大連線數 { #321-step-31-max-number-of-connection-links-per-service }

`periph-trsp` 範例（TRSP Peripheral）支援一條連線（host id 0），GAP/GATT/DIS/TRSPS 全部在其上啟用，
定義於 `ble_profile.h`：

```c
/** Define the maximum number of BLE GAPS link. */
#define MAX_NUM_CONN_GAPS      1
/** Define the maximum number of BLE GATTS link. */
#define MAX_NUM_CONN_GATTS     1
/** Define the maximum number of BLE DIS link. */
#define MAX_NUM_CONN_DIS       1
/** Define the maximum number of BLE TRSPS link. */
#define MAX_NUM_CONN_TRSPS     1
```

（多角色／多連線範例——例如 `multi-1c1p`——會依角色分別定義這些值。）

#### 3.2.2 步驟 3.2：為每條連線定義使用者資料與資料結構 { #322-step-32-define-user-data-and-data-structures-for-each-link }

`ble_profile.h`：

```c
/** BLE Application Link 0 Profile Attribute Information Structure.*/
typedef struct ble_info_link0_s
{
    ble_svcs_gaps_info_t      svcs_info_gaps;      /**< GAPS information (server). */
    ble_svcs_gatts_info_t     svcs_info_gatts;     /**< GATTS information (server). */
    ble_svcs_dis_info_t       svcs_info_dis;       /**< DIS information (server). */
    ble_svcs_trsps_info_t     svcs_info_trsps;     /**< TRSPS information (server). */
} ble_info_link0_t;

typedef struct ble_app_link_info_s
{
    ble_gap_role_t     gap_role;          /**< GAP role. */
    uint8_t            state;             /**< Current state. */
    void               *profile_info;     /**< Link profile information. */
} ble_app_link_info_t;

/** Extern maximum Number of Host Connection Link Definition. */
extern const uint8_t                              max_num_conn_host;
/** Extern BLE Connection Links Definition. */
extern const ble_att_role_by_id_t                 att_db_link[];
/** Extern BLE Connection Link Parameter Table Definition. */
extern const ble_att_db_mapping_by_id_t           att_db_mapping[];
/** Extern BLE Connection Link Mapping Size Definition. */
extern const ble_att_db_mapping_by_id_size_t      att_db_mapping_size[];
/** Extern BLE application links information which is ordered by host id. */
extern ble_app_link_info_t                        ble_app_link_info[];
```

`ble_profile_def.c`：

```c
const ble_att_param_t *const att_service_comb00[] =
{
    &ATT_NULL_INVALID,       //mandatory, don't remove it.
    ATT_GAPS_SERVICE,
    ATT_GATTS_SERVICE,
    ATT_DIS_SERVICE,
    ATT_TRSPS_SERVICE
};

const ble_att_role_by_id_t att_db_link[] =
{
    // Link 0
    { ((const ble_att_param_t **)0), att_service_comb00 },  // Client Profile, Server Profile
};

ble_att_handle_param_t att_hdl_para_links00[SIZE_ARRAY_ROW(att_service_comb00)]; // Link 0 Server

const ble_att_db_mapping_by_id_t att_db_mapping[] =
{
    // Link 0
    { ((ble_att_handle_param_t *)0), att_hdl_para_links00 },  // Client, Server Link Parameter
};

const ble_att_db_mapping_by_id_size_t att_db_mapping_size[] =
{
    // Link 0
    { 0, SIZE_ARRAY_ROW(att_service_comb00) },  // Client, Server Link Mapping Size
};

const uint8_t max_num_conn_host = (SIZE_ARRAY_ROW(att_db_mapping_size));
```

`ble_profile_app.c`：

```c
/* link0 information */
ble_info_link0_t   ble_info_link0;

/* BLE application links information which is ordered by host id. */
ble_app_link_info_t ble_app_link_info[BLE_SUPPORT_NUM_CONN_MAX] =
{
    // Link 0, host id = 0
    {
        .gap_role = BLE_GAP_ROLE_PERIPHERAL,
        .state = 0x00,
        .profile_info = (void *) &ble_info_link0,
    },
};
```

#### 3.2.3 步驟 3.3：實作 Profile 相關函式 { #323-step-33-implement-profile-related-functions }

在 `ble_profile_app.c` 中為 BLE profile 實作自訂函式。對於 **central**
角色，當 GATT 角色為 `BLE_GATT_ROLE_CLIENT` 時，請在收到 `BLE_ATT_GATT_EVT_DB_PARSE_COMPLETE`
事件後實作 `link0_svcs_handles_get()`（請參閱 `central-trsp` 範例）。其目的是
讓應用程式在開始使用這些 handle 進行讀取／寫入之前，先確認 central 專案 profile 中定義的每個 service
的 attribute handle，都確實已從所連線的對端取得（GATT 資料庫探索）。

```c
/** Get BLE link0 Service All Handles */
ble_err_t link0_svcs_handles_get(uint8_t host_id)
{
    ble_err_t status;
    ble_info_link0_t *p_profile_info = (ble_info_link0_t *)ble_app_link_info[host_id].profile_info;

    status = BLE_ERR_OK;
    do
    {
        // Get GAPS handles
        status = ble_svcs_gaps_handles_get(host_id, BLE_GATT_ROLE_CLIENT, (void *)&p_profile_info->svcs_info_gaps);
        if (status != BLE_ERR_OK) break;

        // Get GATTS handles
        status = ble_svcs_gatts_handles_get(host_id, BLE_GATT_ROLE_CLIENT, (void *)&p_profile_info->svcs_info_gatts);
        if (status != BLE_ERR_OK) break;

        // Get DIS handles
        status = ble_svcs_dis_handles_get(host_id, BLE_GATT_ROLE_CLIENT, (void *)&p_profile_info->svcs_info_dis);
        if (status != BLE_ERR_OK) break;

        // Get TRSPS handles
        status = ble_svcs_trsps_handles_get(host_id, BLE_GATT_ROLE_CLIENT, (void *)&p_profile_info->svcs_info_trsps);
        if (status != BLE_ERR_OK) break;
    } while (0);

    return status;
}
```

每個 `ble_svcs_<name>_handles_get()` 呼叫都會從 `p_profile_info` 為一個 service 填入 handle 表；
若任何一個呼叫失敗，表示在對端的 GATT 資料庫中找不到對應 service 的 handle，
而 `status` 會回報是哪一個呼叫跳出了 `do { } while (0)` 這條串接流程。

---

## 4. BLE SDK API { #4-ble-sdk-apis }

Rafael RT58x BLE SDK 的 command API 宣告於
[`components/network/bluetooth/ble-host/ble-cmd-api/include/`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/components/network/bluetooth/ble-host/ble-cmd-api/include)
中的各個標頭檔內，分為 10 個群組：Common、Advertising、Scan、GAP、ATT/GATT、Security、Privacy、Connect
CTE、Extended & Periodic Advertising，以及 L2CAP。

### 4.1 BLE Common API { #41-ble-common-apis }

標頭檔：`ble_common.h`。

| 函式 | 說明 | BLE 事件 |
|---|---|---|
| `ble_err_t ble_cmd_phy_controller_init(void)` | 設定 PHY controller 初始化。 | — |
| `ble_err_t ble_cmd_read_unique_code(ble_unique_code_format_t *p_param)` | 讀取透過 MP Tool 燒錄至 OTP 的 BLE unique code。 | — |
| `ble_err_t ble_cmd_read_filter_accept_list_size(void)` | 讀取 filter accept list 的大小。 | `BLE_COMMON_EVT_READ_FILTER_ACCEPT_LIST_SIZE` |
| `ble_err_t ble_cmd_clear_filter_accept_list(void)` | 清除 filter accept list。 | `BLE_COMMON_EVT_CLEAR_FILTER_ACCEPT_LIST` |
| `ble_err_t ble_cmd_add_device_to_accept_list(ble_filter_accept_list_t *p_accept_list)` | 將裝置加入 filter accept list。 | `BLE_COMMON_EVT_ADD_FILTER_ACCEPT_LIST` |
| `ble_err_t ble_cmd_remove_device_from_accept_list(ble_filter_accept_list_t *p_accept_list)` | 從 filter accept list 移除裝置。 | `BLE_COMMON_EVT_REMOVE_FILTER_ACCEPT_LIST` |
| `ble_err_t ble_cmd_antenna_info_read(void)` | 讀取天線資訊。 | `BLE_COMMON_EVT_READ_ANTENNA_INFO` |

### 4.2 BLE Advertising API { #42-ble-advertising-apis }

標頭檔：`ble_advertising.h`。

| 函式 | 說明 | BLE 事件 |
|---|---|---|
| `ble_err_t ble_cmd_adv_data_set(ble_adv_data_param_t *p_param)` | 設定 BLE advertising 資料。 | — |
| `ble_err_t ble_cmd_adv_scan_rsp_set(ble_adv_data_param_t *p_param)` | 設定 BLE scan response 資料。 | — |
| `ble_err_t ble_cmd_adv_param_set(ble_adv_param_t *p_param)` | 設定 BLE advertising 參數。最小間隔 ≤ 最大間隔，且需在 `ADV_INTERVAL_MIN`/`ADV_INTERVAL_MAX` 範圍內。 | — |
| `ble_err_t ble_cmd_adv_enable(uint8_t host_id)` | 開始 advertising。`host_id` 為連線的 host ID；若為不可連線／可掃描的 advertising，請使用 `BLE_HOSTID_RESERVED`。 | `BLE_ADV_EVT_SET_ENABLE` |
| `ble_err_t ble_cmd_adv_disable(void)` | 停止 advertising。 | `BLE_ADV_EVT_SET_ENABLE` |

### 4.3 BLE Scan API { #43-ble-scan-apis }

標頭檔：`ble_scan.h`。

| 函式 | 說明 | BLE 事件 |
|---|---|---|
| `ble_err_t ble_cmd_scan_param_set(ble_scan_param_t *p_param)` | 設定 scan 參數。Scan window ≤ scan interval。 | — |
| `ble_err_t ble_cmd_scan_enable(void)` | 開始 scan。注意：進行多連線 scan 時，請讓目前的 connection interval > 10ms × 連線數。 | `BLE_SCAN_EVT_SET_ENABLE`, `BLE_SCAN_EVT_ADV_REPORT` |
| `ble_err_t ble_cmd_scan_disable(void)` | 停止 scan。 | `BLE_SCAN_EVT_SET_ENABLE` |
| `ble_err_t ble_cmd_scan_report_adv_data_parsing(ble_evt_scan_adv_report_t *p_rpt_data, ble_gap_ad_type_t ad_type, uint8_t *p_data, uint8_t *p_data_length)` | 依 AD type 解析 scan 到的 advertising 資料。 | — |

### 4.4 BLE GAP API { #44-ble-gap-apis }

標頭檔：`ble_gap.h`。

| 函式 | 說明 | BLE 事件 |
|---|---|---|
| `ble_err_t ble_cmd_device_addr_get(ble_gap_addr_t *p_addr)` | 取得本機裝置的 BLE 位址與類型。位址為 little-endian，長度為 `BLE_ADDR_LEN`。 | — |
| `ble_err_t ble_cmd_device_addr_set(ble_gap_addr_t *p_addr)` | 設定本機裝置的 BLE 位址與類型。 | — |
| `ble_err_t ble_cmd_conn_create(ble_gap_create_conn_param_t *p_param)` | 建立連線。 | `BLE_GAP_EVT_CONN_COMPLETE` |
| `ble_err_t ble_cmd_extend_conn_create_v2(ble_gap_extend_create_conn_v2_param_t *p_param)` | 使用 extended／多 PHY（1M/2M/Coded）參數建立連線。 | `BLE_GAP_EVT_CONN_COMPLETE` |
| `ble_err_t ble_cmd_conn_create_cancel(void)` | 取消進行中的連線建立。 | `BLE_GAP_EVT_CONN_CANCEL` |
| `ble_err_t ble_cmd_conn_param_update(ble_gap_conn_param_update_param_t *p_param)` | 更新連線參數。注意：多連線時，請讓 interval > 10ms × 連線數。 | `BLE_GAP_EVT_CONN_PARAM_UPDATE` |
| `ble_err_t ble_cmd_conn_terminate(uint8_t host_id)` | 終止一條連線。 | `BLE_GAP_EVT_DISCONN_COMPLETE` |
| `ble_err_t ble_cmd_phy_update(ble_gap_phy_update_param_t *p_param)` | 設定 PHY 更新。 | `BLE_GAP_EVT_PHY_UPDATE` |
| `ble_err_t ble_cmd_phy_read(uint8_t host_id)` | 讀取 RF PHY。 | `BLE_GAP_EVT_PHY_READ` |
| `ble_err_t ble_cmd_default_phy_set(ble_gap_default_phy_set_param_t *p_param)` | 設定日後連線所使用的預設偏好 PHY。 | — |
| `ble_err_t ble_cmd_rssi_read(uint8_t host_id)` | 讀取 RSSI。 | `BLE_GAP_EVT_RSSI_READ` |
| `ble_err_t ble_cmd_host_ch_classif_set(ble_gap_host_ch_classif_t *p_param)` | 設定 host channel classification。 | — |
| `ble_err_t ble_cmd_channel_map_read(uint8_t host_id)` | 讀取 channel map。 | `BLE_GAP_EVT_READ_CHANNEL_MAP` |
| `ble_err_t ble_cmd_resolvable_address_init(void)` | 初始化 resolvable address。 | — |
| `ble_err_t ble_cmd_regenerate_resolvable_address(uint8_t host_id, uint8_t en_new_irk)` | 重新產生 resolvable address；可選擇是否產生新的 IRK。 | — |

### 4.5 BLE ATT 與 GATT API { #45-ble-att-and-gatt-apis }

標頭檔：`ble_att_gatt.h`。

| 函式 | 說明 | 角色 | BLE 事件 |
|---|---|---|---|
| `ble_err_t ble_cmd_suggest_data_len_set(uint16_t tx_octets)` | 設定偏好的 data length（`BLE_GATT_DATA_LENGTH_MIN`..`_MAX`）。 | 任一 | — |
| `ble_err_t ble_cmd_default_mtu_size_set(uint8_t host_id, uint16_t mtu)` | 設定偏好的 MTU 大小（`BLE_GATT_ATT_MTU_MIN`..`_MAX`）。 | 任一 | — |
| `ble_err_t ble_cmd_mtu_size_update(uint8_t host_id, uint16_t mtu)` | ATT_MTU exchange 請求。 | 僅 Client | `BLE_ATT_GATT_EVT_MTU_EXCHANGE` |
| `ble_err_t ble_cmd_data_len_update(uint8_t host_id, uint16_t tx_octets)` | 更新 data length。 | 任一 | `BLE_ATT_GATT_EVT_DATA_LENGTH_CHANGE` |
| `ble_err_t ble_cmd_mtu_size_get(uint8_t host_id, uint16_t *mtu)` | 取得 GATT MTU 大小。 | 任一 | — |
| `ble_err_t ble_cmd_gatt_read_rsp(ble_gatt_data_param_t *p_param)` | GATT Read Response。 | 僅 Server | — |
| `ble_err_t ble_cmd_gatt_read_by_type_rsp(ble_gatt_data_param_t *p_param)` | GATT Read By Type Response。 | 僅 Server | — |
| `ble_err_t ble_cmd_gatt_read_blob_rsp(ble_gatt_data_param_t *p_param)` | GATT Read Blob Response。 | 僅 Server | — |
| `ble_err_t ble_cmd_gatt_error_rsp(ble_gatt_err_rsp_param_t *p_param)` | GATT Error Response。 | 僅 Server | — |
| `ble_err_t ble_cmd_gatt_notification(ble_gatt_data_param_t *p_param)` | 以 notify 傳送 Characteristic Value（不需 ack）。 | 僅 Server | — |
| `ble_err_t ble_cmd_gatt_indication(ble_gatt_data_param_t *p_param)` | 以 indicate 傳送 Characteristic Value（需 ack）。 | 僅 Server | — |
| `ble_err_t ble_cmd_gatt_write_req(ble_gatt_data_param_t *p_param)` | GATT Write Request（需 ack）。 | 僅 Client | — |
| `ble_err_t ble_cmd_gatt_write_cmd(ble_gatt_data_param_t *p_param)` | GATT Write Command（不需 ack）。 | 僅 Client | — |
| `ble_err_t ble_cmd_gatt_read_req(ble_gatt_read_req_param_t *p_param)` | 以已知 handle 發出 GATT Read Request。 | 僅 Client | — |
| `ble_err_t ble_cmd_gatt_read_blob_req(ble_gatt_read_blob_req_param_t *p_param)` | 以已知 handle 發出 GATT Read Blob Request（offset 讀取）。 | 僅 Client | — |
| `ble_err_t ble_cmd_gatt_att_handle_mapping_get(ble_gatt_handle_table_param_t *p_param)` | 取得某條連線的 attribute handle 對應表。 | 任一 | — |

### 4.6 BLE Security API { #46-ble-security-apis }

標頭檔：`ble_security_manager.h`。

| 函式 | 說明 | BLE 事件 |
|---|---|---|
| `ble_err_t ble_cmd_security_request_set(uint8_t host_id)` | 傳送 security request。 | — |
| `ble_err_t ble_cmd_passkey_set(ble_sm_passkey_param_t *p_param)` | 設定配對 passkey 的值。 | — |
| `ble_err_t ble_cmd_numeric_comp_result_set(ble_sm_numeric_comp_result_param_t *p_param)` | 設定 Numeric Comparison 的結果（LESC "Just Works"/Numeric Comparison 配對）。 | — |
| `ble_err_t ble_cmd_io_capability_set(ble_sm_io_cap_param_t *p_param)` | 設定 IO capability。 | — |
| `ble_err_t ble_cmd_bonding_flag_set(ble_sm_bonding_flag_param_t *p_param)` | 設定 bonding flag。 | — |
| `ble_err_t ble_cmd_cccd_restore(uint8_t host_id)` | 為已 bond 的連線還原 CCCD。 | — |
| `ble_err_t ble_cmd_bonding_space_init(void)` | 初始化 bonding 儲存空間。 | — |
| `ble_err_t ble_cmd_write_identity_resolving_key(ble_sm_irk_param_t *p_param)` | 寫入 identity resolving key（IRK）。 | — |
| `ble_err_t ble_cmd_lesc_init(void)` | 初始化 LE Secure Connections。 | — |

### 4.7 BLE Privacy API { #47-ble-privacy-apis }

標頭檔：`ble_privacy.h`。

| 函式 | 說明 |
|---|---|
| `ble_err_t ble_cmd_privacy_enable(ble_set_privacy_cfg_t *p_param)` | 啟用 BLE privacy。 |
| `ble_err_t ble_cmd_privacy_disable(void)` | 停用 BLE privacy。 |

### 4.8 BLE Connect CTE API { #48-ble-connect-cte-apis }

標頭檔：`ble_connect_cte.h`。

| 函式 | 說明 | BLE 事件 |
|---|---|---|
| `ble_err_t ble_cmd_connection_cte_receive_parameters_set(ble_connection_cte_rx_param_t *p_param)` | 設定 connection CTE 接收端參數。 | `BLE_CTE_EVT_SET_CONN_CTE_RX_PARAM` |
| `ble_err_t ble_cmd_connection_cte_transmit_parameters_set(ble_connection_cte_tx_param_t *p_param)` | 設定 connection CTE 傳送端參數。 | `BLE_CTE_EVT_SET_CONN_CTE_TX_PARAM` |
| `ble_err_t ble_cmd_connection_cte_request_enable(ble_connection_cte_req_enable_t *p_param)` | 啟用 connection CTE request。 | `BLE_CTE_EVT_SET_CONN_CTE_REQ` |
| `ble_err_t ble_cmd_connection_cte_response_enable(ble_connection_cte_rsp_enable_t *p_param)` | 啟用 connection CTE response。 | `BLE_CTE_EVT_SET_CONN_CTE_RSP` |

同一條 connection-CTE 事件路徑也會傳遞 `BLE_CTE_EVT_IQ_REPORT` 與
`BLE_CTE_EVT_CTE_REQ_FAILED` 事件。

### 4.9 BLE Extended 與 Periodic Advertising API { #49-ble-extended-periodic-advertising-apis }

標頭檔：`ble_extended_advertising.h`（實作於 `ble_cmd_extended_advertising.c`）——SDK 的
Bluetooth 5 Extended/Periodic Advertising 介面。

| 函式 | 說明 | BLE 事件 |
|---|---|---|
| `ble_err_t ble_cmd_extended_adv_parameter_set(ble_extended_adv_param_set_t *p_param)` | 設定 extended advertising 參數（adv handle、event properties、primary/secondary PHY、SID 等）。 | `BLE_EADV_EVT_SET_EXTENDED_ADV_PARAM` |
| `ble_err_t ble_cmd_extended_adv_data_set(ble_extended_adv_data_set_t *p_param)` | 為某個 adv handle 設定 extended advertising 資料。 | `BLE_EADV_EVT_SET_EXTENDED_ADV_DATA` |
| `ble_err_t ble_cmd_extended_adv_enable_set(uint8_t host_id, ble_extended_adv_enable_set_t *p_param)` | 啟用／停用 extended advertising set。 | — |
| `ble_err_t ble_cmd_adv_set_random_addr_set(ble_adv_set_random_address_set_t *p_param)` | 設定 extended advertising set 所使用的 random address。 | `BLE_EADV_EVT_SET_ADV_SET_RANDOM_ADDR` |
| `ble_err_t ble_cmd_periodic_adv_parameter_set(ble_periodic_adv_param_set_param_t *p_param)` | 設定 periodic advertising 參數（interval、properties、PAwR 的 subevent 設定）。 | — |
| `ble_err_t ble_cmd_periodic_adv_data_set(ble_periodic_adv_data_set_param_t *p_param)` | 設定 periodic advertising 資料。 | — |
| `ble_err_t ble_cmd_periodic_adv_enable_set(ble_periodic_adv_enable_set_param_t *p_param)` | 啟用 periodic advertising。 | — |
| `ble_err_t ble_cmd_periodic_adv_disable_set(ble_periodic_adv_disable_set_param_t *p_param)` | 停用 periodic advertising。 | — |
| `ble_err_t ble_cmd_periodic_adv_rsp_data_set(ble_periodic_adv_rsp_data_set_param_t *p_param)` | 為 Periodic Advertising with Responses（PAwR）subevent 設定 response 資料。 | — |
| `ble_err_t ble_cmd_periodic_adv_subevent_data_set(ble_periodic_adv_subevent_data_set_param_t *p_param)` | 設定 PAwR subevent 資料。 | — |
| `ble_err_t ble_cmd_periodic_adv_set_info_transfer_set(ble_periodic_adv_set_info_transfer_set_param_t *p_param)` | 將 periodic-adv set 資訊傳送給已連線的對端。 | — |
| `ble_err_t ble_cmd_periodic_adv_receive_enable(uint16_t sync_handle)` | 啟用接收 periodic advertising train。 | — |
| `ble_err_t ble_cmd_periodic_adv_receive_disable(uint16_t sync_handle)` | 停用接收 periodic advertising train。 | — |
| `ble_err_t ble_cmd_periodic_advertising_sync_terminate(ble_periodic_advertising_sync_terminate_param_t *p_param)` | 終止 periodic advertising sync。 | — |
| `ble_err_t ble_cmd_periodic_sync_subevent_set(ble_periodic_sync_subevent_param_t *p_param)` | 選擇要同步的 PAwR subevent。 | — |
| `ble_err_t ble_cmd_periodic_adv_sync_transfer_param_set(ble_periodic_adv_sync_transfer_param_t *p_param)` | 為某條連線設定 periodic advertising sync transfer 參數。 | `BLE_PADV_EVT_SET_PADV_SYNC_TRANSFER_PARAM` |
| `ble_err_t ble_cmd_default_periodic_adv_sync_transfer_param_set(ble_default_periodic_adv_sync_transfer_param_t *p_param)` | 設定預設的 periodic advertising sync transfer 參數。 | `BLE_PADV_EVT_SET_DEFAULT_PADV_SYNC_TRANSFER_PARAM` |

> Isochronous Channels（CIS/BIS）目前僅以位元遮罩／事件碼的樁（stub）形式存在
> （`ble_common.h`、`ble_hci_event.h`）——尚無專屬的 `ble_cmd_iso*` command 群組，因此
> 在應用程式設計文件中不應宣稱已完整支援 ISO channel。

### 4.10 BLE L2CAP API { #410-ble-l2cap-apis }

標頭檔：`ble_l2cap.h`（實作於 `ble_cmd_l2cap.c`）——L2CAP connection-oriented channel 支援。資料
會透過 `ble_l2cap_data_cb()` / `APP_L2CAP_DATA_EVENT` 傳遞給應用程式，說明請見
[2.1](#21-ble-application-flow)。

| 函式 | 說明 |
|---|---|
| `ble_err_t ble_cmd_l2cap_chan_connect(ble_l2cap_chan_connect_t *p_param)` | 開啟 L2CAP connection-oriented channel。 |
| `ble_err_t ble_cmd_l2cap_data_send(ble_l2cap_data_send_t *p_param)` | 透過 L2CAP channel 傳送資料。 |
