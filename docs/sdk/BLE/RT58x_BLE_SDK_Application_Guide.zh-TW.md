# RT58x BLE SDK 應用指南 { #rt58x-ble-sdk-application-guide }

## 簡介 { #introduction }

RT58x 系列（RT581、RT582、RT583、RT584L、RT584H、RF1301）以 ARM
Cortex-M CPU 為核心，能夠同時執行多種無線協定，包括 Bluetooth
LE、Bluetooth Mesh、Zigbee、802.15.4，以及 2.4GHz 專有連線。

本文件涵蓋 [`examples/bluetooth-le/`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/bluetooth-le) 下的 Bluetooth LE 範例應用程式：peripheral 角色的示範、central 角色的
示範、central+peripheral 合併示範、iBeacon 廣播器，以及 AT command 主控台
示範。關於這些示範所建置依據的 BLE stack 架構、應用程式流程與 command API 參考，請參閱 `RT58x_BLE_SDK_User_Guide.md`。

---

## 目錄 { #table-of-contents }

1. [建置與執行示範](#1-building-and-running-a-demo)
2. [BLE Peripheral 示範應用程式](#2-ble-peripheral-demo-applications)
   1. [periph-hrs — Heart Rate Service](#21-periph-hrs--heart-rate-service)
   2. [periph-trsp — Transparent Service](#22-periph-trsp--transparent-service)
   3. [periph-hogp — HID over GATT](#23-periph-hogp--hid-over-gatt)
   4. [periph-data-rate — 傳輸量測試（Peripheral）](#24-periph-data-rate--throughput-test-peripheral)
   5. [periph-esl — Electronic Shelf Label](#25-periph-esl--electronic-shelf-label)
3. [BLE Central 示範應用程式](#3-ble-central-demo-applications)
   1. [central-trsp — Transparent Service](#31-central-trsp--transparent-service)
   2. [central-data-rate — 傳輸量測試（Central）](#32-central-data-rate--throughput-test-central)
   3. [central-esl-ap — ESL Access Point](#33-central-esl-ap--esl-access-point)
4. [BLE Central + Peripheral 示範應用程式](#4-ble-central--peripheral-demo-application)
   1. [multi-1c1p](#41-multi-1c1p)
5. [其他示範應用程式](#5-other-demo-applications)
   1. [ibeacon](#51-ibeacon)
   2. [at-command](#52-at-command)

---

## 1. 建置與執行示範 { #1-building-and-running-a-demo }

`examples/bluetooth-le/` 下的每個示範都共用相同的專案骨架：

```
<demo-name>/
├── CMakeLists.txt, Kconfig
├── default-<CHIP>-EVB.config     # one per supported chip/EVB (RT581/RT582/RT583/RT584H/RT584HA4/RT584L/RF1301)
├── ble-app-profile/
│   ├── include/ble_profile.h
│   └── src/ble_profile_app.c, ble_profile_def.c
├── <demo-name>/
│   ├── include/ble_app.h
│   └── src/main.c
└── rtos/                          # FreeRTOS config/CMakeLists for this project
```

部分示範會在此基礎上增加額外的資料夾（`control-cmd/` UART command 主控台、`cli/`
互動式 command line 模組等）——將在下方各示範中個別說明。並非每個晶片型號都
受到每個示範支援；請檢查您想使用的示範實際存在哪些 `default-<CHIP>-EVB.config` 檔案
（例如以 PAwR 為基礎的示範只提供 RF1301/RT584H/RT584HA4/RT584L 的設定檔，因為
RT581/RT582/RT583 不支援 Periodic Advertising with Responses）。

若要編譯並燒錄示範，請使用 Rafael VS Code extension：選擇範例專案、挑選
相符的晶片／開發板類型、編譯，然後透過 SWD（CMSIS-DAP 或
J-Link）將映像檔下載至開發板。完整步驟請見
[`docs/SDK_Setup/sdk_build_examples.md`](../SDK_Setup/sdk_build_examples.md)。

**省電注意事項：**大多數示範都保持啟用 `CONFIG_HOSAL_SOC_IDLE_SLEEP`，因此開發板在閒置時會進入睡眠。
若示範對 UART command 沒有回應，請先送出短暫的 "Break" 訊號（約 2ms）將其喚醒，
再送出 command——
[`tools/Uart_Break_Tool/Uart_Break_Tool.7z`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/tools/Uart_Break_Tool/Uart_Break_Tool.7z)
內含 `UART_BREAK_TOOL.exe`，它會在每次透過
UART0 送出 command 之前自動執行此動作（COM 連接埠與鮑率於其 `config.ini` 中設定）。`periph-data-rate` 是例外——
它會明確停用閒置睡眠，使傳輸量量測不會受到喚醒延遲影響。

---

## 2. BLE Peripheral 示範應用程式 { #2-ble-peripheral-demo-applications }

路徑：[`examples/bluetooth-le/peripheral/`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/bluetooth-le/peripheral)。此處的每個示範
都是單一連線的 peripheral（`BLE_SUPPORT_NUM_CONN_MAX=1`，host id 0）。

### 2.1 periph-hrs — Heart Rate Service { #21-periph-hrs-heart-rate-service }

路徑：`examples/bluetooth-le/peripheral/periph-hrs/`。示範如何透過標準 BLE Heart Rate Service 傳送心率感測器
資料。

**BLE Services：**GAP、GATT、DIS（Device Information Service）、HRS（Heart Rate Service）——
`ble_profile_def.c` 中的 `att_service_comb00[]` = `ATT_GAPS_SERVICE, ATT_GATTS_SERVICE,
ATT_DIS_SERVICE, ATT_HRS_SERVICE`。`server_profile_init()` 依此順序初始化它們，最後以
`ble_svcs_hrs_init(host_id, BLE_GATT_ROLE_SERVER, &svcs_info_hrs, ble_svcs_hrs_evt_handler)` 結束。

**傳送心率通知：**`app_init()` 中會建立一個 1 秒自動重載的 FreeRTOS 計時器（`g_hrs_timer`）。當 client
寫入 Heart Rate Measurement CCCD 時，`ble_svcs_hrs_evt_handler()` 會啟動／停止此計時器。每個 tick，若連線已建立，`hrs_timer_handler()`
會送出 `APP_REQUEST_HRS_NTF`；處理常式會切換 "Sensor Contact Status" bit 並傳送
量測值：

```c
case APP_REQUEST_HRS_NTF:
{
    ble_gatt_data_param_t gatt_param;
    if ((data.heart_rate_measurement[0] & BIT1) == 0)
        data.heart_rate_measurement[0] |= BIT1;
    else
        data.heart_rate_measurement[0] &= ~BIT1;

    gatt_param.host_id = host_id;
    gatt_param.handle_num = handles.hdl_heart_rate_measurement;
    gatt_param.length = sizeof(data.heart_rate_measurement);
    gatt_param.p_data = data.heart_rate_measurement;

    status = ble_svcs_data_send(TYPE_BLE_GATT_NOTIFICATION, &gatt_param);
    if (status == BLE_ERR_OK) {
        data.heart_rate_measurement[1]++;  // simulated +1 bpm each tick
        data.heart_rate_measurement[2]++;  // simulated RR-interval
    }
}
break;
```

同時也實作了 Body Sensor Location 的 GATT 讀取。

**測試：**使用一般的 BLE 掃描 App（例如 "BLE Scanner"）連線；掃描並選擇以
**`HRS_DEMO`**（`main.c` 中的 `DEVICE_NAME`）廣播的裝置進行連線，然後開啟 Heart
Rate service，啟用量測 characteristic 的通知，並觀察數值
大約每秒遞增一次。

### 2.2 periph-trsp — Transparent Service { #22-periph-trsp-transparent-service }

路徑：`examples/bluetooth-le/peripheral/periph-trsp/`。使用專有的 Transparent Service（TRSPS）將 UART 序列連線橋接至
BLE 對端——可作為串流或
AT command 類型應用程式的參考起點。

**BLE Services：**GAP、GATT、DIS、TRSPS（`ATT_GAPS_SERVICE, ATT_GATTS_SERVICE, ATT_DIS_SERVICE,
ATT_TRSPS_SERVICE`）。

| TRSP Service / Characteristic | UUID | 說明 |
|---|---|---|
| Service | `0x00112233445566778899AABBCCDDEEFF` | 透過 BLE 傳輸的序列資料。 |
| Read (UDATR01) | `0x101112131415161718191A1B1C1D1E1F` | Client 從此 characteristic 讀取靜態資料。 |
| Notify (UDATNI01) | `0x303132333435363738393A3B3C3D3E3F` | 對端透過 notify/indicate 將資料傳送給 client。 |
| Read/Write (UDATRW01) | `0x505152535455565758595A5B5C5D5E5F` | 對端將資料傳送給 client，或從 client 接收資料。 |

（已對照 `components/network/bluetooth/ble-host/ble-service/trsps/src/ble_service_trsps.c` 驗證——未變更。）

**UART → BLE：**UART0 被重新設定為以行為單位緩衝的輸入。`uart_data_handler()` 會累積
位元組，直到達到 MTU 上限或遇到 `\n`/`\r`，然後 `trsp_data_send_from_isr()` 將
`APP_REQUEST_TRSPS_DATA_SEND` 放入佇列：

```c
static bool uart_data_handler(char ch)
{
    bool status = false;
    static uint8_t rx_buffer[DEFAULT_MTU];
    static uint8_t index = 0;

    rx_buffer[index++] = ch;

    if (index >= (g_trsp_mtu - 3)) // 3 bytes header
    {
        // send data via TRSP service
        trsp_data_send_from_isr(rx_buffer, index);

        // reset index
        index = 0;
    }
    else if ((ch == '\n') || (ch == '\r'))
    {
        // send data via TRSP service
        trsp_data_send_from_isr(rx_buffer, (index - 1)); // (-1) removed '\n' or '\r'

        // reset index
        index = 0;

        // set status to true indicates the system can enable sleep mode
        status = true;
    }
    return status;
}

static void trsp_data_send_from_isr(uint8_t *p_data, uint8_t length)
{
    // if there is data pending, still send old data and skip new data
    if (g_data_send_pending == false)
    {
        g_rx_buffer_length[g_uart_index] = length;
        memcpy(&g_rx_buffer[g_uart_index][0], p_data, length);

        g_uart_index++;
        if (g_uart_index == UART_BUFF_DEPTH)
        {
            g_uart_index = 0;
        }
        // send queue to task_bla_app
        if (ble_app_request_set(APP_TRSP_P_HOST_ID, APP_REQUEST_TRSPS_DATA_SEND, true) == false)
        {
            // No Application queue buffer. Error.
        }
    }
}
```

`trsp_data_send_from_isr()` 在 UART RX ISR 中執行（`from_isr = true`），僅將
資料放入緩衝區並送出請求；實際的傳送稍後在應用程式 task 中、於
`APP_REQUEST_TRSPS_DATA_SEND` 處理常式內進行，並依 client 啟用的是哪個 CCCD，
以 notification 或 indication 傳送：

```c
if (data.udatni01_cccd & BLEGATT_CCCD_NOTIFICATION)
    status = ble_svcs_trsps_server_send(host_id, BLEGATT_CCCD_NOTIFICATION, hdl_udatni01, buf, len);
else if (data.udatni01_cccd & BLEGATT_CCCD_INDICATION)
    status = ble_svcs_trsps_server_send(host_id, BLEGATT_CCCD_INDICATION, hdl_udatni01, buf, len);
```

若失敗（例如 host 忙碌），它會重新將 `APP_REQUEST_TRSPS_DATA_SEND` 放入佇列以重試。

**BLE → UART：**`ble_svcs_trsps_evt_handler()` 被註冊為 TRSPS
service callback，同時處理 client 對 `UDATRW01` 的寫入與讀取：

```c
static void ble_svcs_trsps_evt_handler(ble_evt_att_param_t *p_param)
{
    if (p_param->gatt_role == BLE_GATT_ROLE_SERVER)
    {
        /* ----------------- Handle event from client ----------------- */
        switch (p_param->event)
        {
        case BLESERVICE_TRSPS_UDATRW01_WRITE_EVENT:
        case BLESERVICE_TRSPS_UDATRW01_WRITE_WITHOUT_RSP_EVENT:
        {
            uint8_t *p_data;

            p_data = pvPortMalloc(p_param->length + 1);
            if (p_data != NULL)
            {
                memcpy(p_data, p_param->data, p_param->length);
                *(p_data + p_param->length) = '\0';
                printf("%s\n", p_data);
                vPortFree(p_data);
            }
        }
        break;

        case BLESERVICE_TRSPS_UDATRW01_READ_EVENT:
        {
            ble_err_t status;
            const uint8_t readData[] = "UDATRW01 data";
            ble_gatt_data_param_t gatt_data_param;

            gatt_data_param.host_id = p_param->host_id;
            gatt_data_param.handle_num = p_param->handle_num;
            gatt_data_param.length = SIZE_STRING(readData);
            gatt_data_param.p_data = (uint8_t *)readData;

            status = ble_svcs_data_send(TYPE_BLE_GATT_READ_RSP, &gatt_data_param);
            if (status != BLE_ERR_OK)
            {
                printf("ble_gatt_read_rsp status: %d\n", status);
            }
        }
        break;

        default:
            break;
        }
    }
}
```

寫入時會將 payload 複製到以 malloc 配置的緩衝區、加上 NUL 結尾，並印到主控台
（UART0 被應用程式改作他用，因此 `printf` 輸出會從同一條線路送出），然後釋放
緩衝區。讀取時一律以固定字串 `"UDATRW01 data"` 透過
`ble_svcs_data_send(TYPE_BLE_GATT_READ_RSP, ...)` 回應。

**測試：**使用 BLE 掃描 App 連線；掃描並選擇以
**`TRSP_DEMO`**（`main.c` 中的 `DEVICE_NAME`）廣播的裝置進行連線，在 TRSP service 上啟用 notify，然後
在開發板的 UART 輸入內容，並觀察資料出現在 App 中；反之，從 App 寫入，
並觀察其印在 UART 上。

若要從 PC 驅動開發板的 UART0，請使用 `UART_BREAK_TOOL.exe`（請見
[1](#1-building-and-running-a-demo)）；將其 `config.ini` 的 `[COM Port]` 指向開發板的序列
連接埠，並將 `[Baud Rate]` 設定為與 `CONFIG_UART_STDIO_BAUDRATE` 一致（預設為 115200）。

### 2.3 periph-hogp — HID over GATT { #23-periph-hogp-hid-over-gatt }

路徑：`examples/bluetooth-le/peripheral/periph-hogp/`。實作一個 HID-over-GATT peripheral，
示範滑鼠、鍵盤與 consumer-control（音量）輸入 report。

**BLE Services：**GAP、GATT、DIS、HIDS——`att_service_comb00[]` = `ATT_GAPS_SERVICE,
ATT_GATTS_SERVICE, ATT_DIS_SERVICE, ATT_HIDS_SERVICE`（此版本沒有另外的 Battery Service）。

**IO capability / 配對：**配對方式是在編譯時於
`periph-hogp/include/ble_app.h` 中選擇：

```c
#define IO_CAPABILITY_SETTING NOINPUT_NOOUTPUT
// options: DISPLAY_ONLY / DISPLAY_YESNO / KEYBOARD_ONLY / NOINPUT_NOOUTPUT / KEYBOARD_DISPLAY
```

並於 `ble_init()` 結尾透過 `ble_cmd_io_capability_set()` 套用。依設定不同，
`ble_evt_handler()` 會處理 `BLE_SM_EVT_STK_GENERATION_METHOD` / `BLE_SM_EVT_PASSKEY_CONFIRM` /
`BLE_SM_EVT_NUMERIC_COMPARISON` / `BLE_SM_EVT_AUTH_STATUS`。對於具顯示能力的設定，會印出固定的
示範 passkey（`DEMO_HID_DISPLAY_PASSKEY = 654321`），並以
`ble_cmd_passkey_set()` 提交；對於具鍵盤能力的設定，使用者須透過 UART 輸入對端上顯示的 passkey。驗證成功後，`ble_cmd_cccd_restore()` 會還原已綁定（bonded）的 CCCD 狀態。

> 變更配對方式需要編輯 `IO_CAPABILITY_SETTING` 並重新編譯——它不是
> Kconfig 選項。此示範沒有另外的 "privacy" 變體：LE Secure Connections
> 初始化（`ble_cmd_lesc_init()`）與 resolvable private address 初始化
> （`ble_cmd_resolvable_address_init()`）在 `ble_init()` 中是無條件呼叫的，因此該
> 行為始終存在，而不是另一個獨立的建置。

**傳送 HID report：**一旦 client
訂閱任一 HID input-report CCCD，就會啟動一個 50ms 自動重載計時器（`g_hids_timer`）。`APP_REQUEST_HIDS_NTF` 處理常式是一個由計數器驅動的
狀態機：大多數 tick 會讓滑鼠游標以方形路徑移動
（`hdl_mouse_input_report`），每個週期有一個 tick 會按下／放開示範用的鍵盤按鍵
（`hdl_keyboard_input_report`），另有一個 tick 會按下／放開 consumer-control 按鍵，例如
音量／靜音（`hdl_consumer_input_report`）。Boot-protocol 與 report-protocol 的 characteristic
皆已實作（protocol-mode 切換本身由 HIDS service 模組內部處理）。

```c
case APP_REQUEST_HIDS_NTF:
{
    ble_gatt_data_param_t gatt_param;

    if ((hid_report_count & 0x3F) != 0x3F)    // counter != 0x3F/0x7F/0xBF/0xFF -> move the mouse
    {
        if (hid_report_count < 0x80 && p_profile_info->svcs_info_hids.server_info.data.mouse_input_report_cccd != 0)
        {
            if (hid_report_count <= 0x1F)          // 0x00~0x1F: right-down
            {
                data.mouse_input_report[HDL_HIDS_REPORT_TAB_DIR_L_R_L] = 0x05;    // right
                data.mouse_input_report[HDL_HIDS_REPORT_TAB_DIR_U_D_L] = 0x05;    // down
            }
            // ... else if (hid_report_count <= 0x3F) left-down / <= 0x5F left-up / <= 0x7F right-up ...

            gatt_param.host_id = host_id;
            gatt_param.handle_num = handles.hdl_mouse_input_report;
            gatt_param.length = sizeof(data.mouse_input_report);
            gatt_param.p_data = data.mouse_input_report;

            status = ble_svcs_data_send(TYPE_BLE_GATT_NOTIFICATION, &gatt_param);
            if (status == BLE_ERR_OK) hid_report_count++;
        }
    }
    else    // counter == 0x3F/0x7F/0xBF/0xFF -> press or release keyboard/consumer key
    {
        if ((hid_report_count == 0x3F) || (hid_report_count == 0xBF))    // keyboard event
        {
            if ((hid_keyboard_report_state & STATE_HID_REPORT_KB_DATA_UPD) == 0)
            {
                data.keyboard_intput_report[HDL_HIDS_REPORT_TAB_KEY_DATA0] = hid_keyboard_report_count;    // 'a'..'z'..'1'..'9'
                // send notification (hdl_keyboard_input_report) -> on success, mark key "pressed"
            }
            else
            {
                data.keyboard_intput_report[HDL_HIDS_REPORT_TAB_KEY_DATA0] = 0x00;    // release key
                // send notification -> on success, mark key "released", hid_report_count++
            }
        }
        if ((hid_report_count == 0x7F) || (hid_report_count == 0xFF))    // consumer-control (volume) event
        {
            if ((hid_consumer_report_state & STATE_HID_REPORT_CS_DATA_UPD) == 0)
            {
                // hids_consumer_report_keycode_demo[0] = vol+, [2] = mute, alternating by hid_consumer_report_count
                // send notification (hdl_consumer_input_report) -> on success, mark key "pressed"
            }
            else
            {
                // release key (zero the report) -> send notification -> on success, hid_report_count++
            }
        }
    }
}
break;
```

每個成功送出 notification 的分支都會讓 `hid_report_count`（0x00-0xFF，
會回繞）遞增，這就是讓狀態機依序走完其週期的機制：先是許多 tick 的滑鼠移動，
然後一組鍵盤按下／放開，接著再是更多滑鼠移動，然後一組 consumer-control
按下／放開，之後重複。

**測試：**

1. 在手機的藍牙設定中，掃描並選擇以 **`HOGP_DEMO`** 廣播的裝置
   （`main.c` 中的 `DEVICE_NAME`）。

   <img src="picture/hogp_peripheral_testing/ble_scan_hogp_demo.png" width="260">

2. 配對提示依 `IO_CAPABILITY_SETTING` 而定：
   - **`DISPLAY_ONLY`** — 手機會顯示一組固定的 passkey 供確認（`654321`，
     `DEMO_HID_DISPLAY_PASSKEY`）。
   - **`KEYBOARD_ONLY`** — 手機會顯示隨機 passkey；在提示時（`Please enter passkey...`）將同一個數值輸入
     開發板的 UART 主控台以完成配對。

   <img src="picture/hogp_peripheral_testing/pairing_display_only.png" width="220"> <img src="picture/hogp_peripheral_testing/pairing_keyboard_only.png" width="220"> <img src="picture/hogp_peripheral_testing/uart_passkey_console.png" width="260">

   配對完成後，手機會在其已連線裝置下列出 `HOGP_DEMO`。

   <img src="picture/hogp_peripheral_testing/paired_devices_list.png" width="300">
3. 滑鼠游標應會以緩慢的菱形路徑移動，每次到達頂端時會啟動音量控制；開啟文字輸入欄位（例如搜尋框）時，會看到 `HOGP_keyboard`
   重複輸入按鍵 `a`–`z`、`1`–`9`。

   <img src="picture/hogp_peripheral_testing/mouse_pointer_diamond.png" width="220"> <img src="picture/hogp_peripheral_testing/keyboard_repeat_keys.png" width="260">

4. 將手機的藍牙關閉再開啟後會自動重新連線——已啟用綁定（bonding），因此
   安全金鑰儲存於 MCU 的 flash 中。

### 2.4 periph-data-rate — 傳輸量測試（Peripheral） { #24-periph-data-rate-throughput-test-peripheral }

路徑：`examples/bluetooth-le/peripheral/periph-data-rate/`。以 TRSP
service 作為傳輸通道量測 BLE 傳輸量，對象可為 `central-data-rate` 示範，或相容的行動
App。

**BLE Services：**GAP、GATT、DIS、TRSPS（與 `periph-trsp` 相同的組合）。

**Command 協定**——寫入 TRSPS `UDATRW01`
characteristic 的純文字識別字串可選擇測試模式：

| 識別字串 | 方向 | 意義 |
|---|---|---|
| `set_param=<phy>,<packet_len>,<conn_int_min>,<conn_int_max>` | central → device | 設定偏好的 PHY、封包資料長度與連線間隔（connection interval）範圍。 |
| `get_param` | central → device | 請求目前的參數；裝置以 CSV 字串（read response）回覆：`phy,packet_data_len,mtu_size,conn_interval,conn_latency,conn_supervision_timeout`。 |
| `pRxtest<total_length>` | central → device | 啟動 peripheral-RX 測試：裝置量測接收 `total_length` 位元組的速度。 |
| `pTxtest<total_length>` | central → device | 啟動 peripheral-TX 測試：裝置向 central 串流傳送 `total_length` 位元組。 |
| `canceltest` | central → device | 取消目前的測試。 |
| `connLatencytest0` | central → device | 在測試期間強制將連線 latency 設為 0。 |

每個識別字串都會寫入 `UDATRW01`，並由 `ble_svcs_trsps_evt_handler()` 轉送至
`trsps_write_cmd_handler()`，後者依該連線目前的測試狀態進行分派：

```c
static void trsps_write_cmd_handler(uint8_t host_id, uint8_t length, uint8_t *data)
{
    uint32_t dataLen;

    if (CHECK_STR(data, CANCEL_TEST_STR))
    {
        // cancel the test
        ble_app_link_info[host_id].state = STATE_TEST_STANDBY;
        hosal_timer_stop(APP_HW_TIMER_ID);
        printf("Cancel Test.\n");
    }

    if (ble_app_link_info[host_id].state == STATE_TEST_STANDBY)
    {
        if (CHECK_STR(data, PRX_TEST_STR))
        {
            hosal_timer_tick_config_t tick_cfg;

            // start device RX test
            ble_app_link_info[host_id].state = STATE_TEST_RXING;
            g_time_ms = 0;
            g_curr_rx_length = 0;

            tick_cfg.timeload_ticks = APP_TIMER_MS_TO_TICK(1);
            tick_cfg.timeout_ticks = 0;
            hosal_timer_start(APP_HW_TIMER_ID, tick_cfg);

            // total test length follows the test string, e.g. "pRxtest1024"
            data[length] = 0;
            sscanf((char *)(data + strlen(PRX_TEST_STR)), "%d", &dataLen);
            g_test_length = dataLen;
        }
        else if (CHECK_STR(data, PTX_TEST_STR))
        {
            // start device TX test
            ble_app_link_info[host_id].state = STATE_TEST_TXING;
            g_curr_tx_lenght = 0;

            data[length] = 0;
            sscanf((char *)(data + strlen(PTX_TEST_STR)), "%d", &dataLen);
            g_test_length = dataLen;

            ble_app_request_set(host_id, APP_REQUEST_TX_TEST, false);
        }
        else if (CHECK_STR(data, SET_PARAM_STR))
        {
            // "set_param=<phy>,<packet_len>,<conn_int_min>,<conn_int_max>"
            data[length] = 0;
            sscanf((char *)data, "set_param=%u,%u,%u,%u", &g_temp_test_param.phy,
                   &g_temp_test_param.packet_data_len,
                   &g_temp_test_param.conn_interval_min,
                   &g_temp_test_param.conn_interval_max);
            ble_app_request_set(host_id, APP_REQUEST_TEST_PARAM_SET, false);
        }
        else if (CHECK_STR(data, GET_PARAM_STR))
        {
            ble_app_request_set(host_id, APP_REQUEST_TEST_PARAM_GET, false);
        }
        else if (CHECK_STR(data, SET_LATENCY_STR))
        {
            if (g_curr_test_param.conn_latency != 0)
                ble_app_request_set(host_id, APP_REQUEST_LATENCY_0_SET, false);
        }
    }
    else if (ble_app_link_info[host_id].state == STATE_TEST_RXING)
    {
        g_curr_rx_length += length;    // every subsequent write while RXing is just test payload

        if (g_curr_rx_length >= g_test_length)    // RX test done
        {
            double throughput;

            hosal_timer_stop(APP_HW_TIMER_ID);
            ble_app_link_info[host_id].state = STATE_TEST_STANDBY;
            throughput = (double)(g_test_length << 3) / (double)g_time_ms;

            printf("Stop RX\n");
            printf("Total Rx Received Time: %d ms\n", g_time_ms);
            printf("Total Rx Received %d Bytes\n", g_test_length);
            printf("Rx Through: %.3f bps\n", throughput * 1000);
        }
    }
}
```

在 `STATE_TEST_STANDBY` 期間，收到的寫入會與上述識別字串比對。
一旦進入 RXing，之後的每次寫入都會被視為原始測試 payload 而只做計數——
一個 1ms 的硬體計時器（`APP_HW_TIMER_ID`）追蹤經過時間（`g_time_ms`），直到 `g_curr_rx_length`
達到 `g_test_length`，此時傳輸量以 `(bytes << 3) / ms`（每毫秒的位元數）計算，
並以 bps 印出。TX 端則從
`APP_REQUEST_TX_TEST` 處理常式持續傳送大小為 `packet_data_len` 的 notification，直到送出 `g_test_length` 位元組。

**測試：**裝置以 **`DATA_RATE`**（`main.c` 中的 `DEVICE_NAME`）廣播。可將此
示範與 `central-data-rate` 範例搭配使用（請見
[3.2](#32-central-data-rate--throughput-test-central)），並從其 UART command
主控台驅動測試，或使用 "Rafael BLE" 行動 App 的 Throughput 測試頁面：

1. 開啟 App，點選 **START SCANNING**，找到以 `DATA_RATE` 廣播的裝置並連線，然後
   進入其應用程式清單並選擇 **RAFAEL TRSPX**。

   <img src="picture/data_rate_peripheral_rafael_app/rafael_ble_scan.jpeg" width="260"> <img src="picture/data_rate_peripheral_rafael_app/rafael_ble_app_list.jpeg" width="260">

2. **一般設定**——點選 Throughput 頁面右上角的「⋮」選單，然後選 **Set
   initial preferred PHY**（TX PHY 必須等於 RX PHY）與 **Set connection interval**
   （`CONNECTION_BALANCED` 30–50ms、`CONNECTION_HIGH` 11.25–15ms、`CONNECTION_LOW_POWER`
   100–125ms，或 `Fastest` 7.5ms）。

   <img src="picture/data_rate_peripheral_rafael_app/rafael_ble_menu.jpeg" width="220"> <img src="picture/data_rate_peripheral_rafael_app/rafael_ble_select_phy.png" width="220"> <img src="picture/data_rate_peripheral_rafael_app/rafael_ble_select_conn_interval.png" width="220">

3. **示範設定**——設定 **Packet length**（測試期間要傳輸的總位元組數，預設
   1048712）與 **MTU Data length (Byte)**（每個封包的 payload，20–244，預設 244；ATT MTU 會
   設為此值再加上 3 位元組的 header），然後以 **pls sel** 選擇方向：`aT-dR`
   （App → Device）或 `aR-dT`（Device → App）。

   <img src="picture/data_rate_peripheral_rafael_app/rafael_ble_packet_length.jpeg" width="260"> <img src="picture/data_rate_peripheral_rafael_app/rafael_ble_pls_sel.png" width="260">

點選 **RUN** 開始測試並觀察傳輸量記錄。

### 2.5 periph-esl — Electronic Shelf Label { #25-periph-esl-electronic-shelf-label }

路徑：`examples/bluetooth-le/peripheral/periph-esl/`。可用的晶片型號：僅 RF1301、RT584H、
RT584HA4、RT584L（不含 RT581/RT582/RT583，它們缺少此示範所需的 PAwR／加密廣播
支援）。驅動黑／白／紅（BWR）電子紙顯示器；面板驅動程式位於
`periph-esl/periph-esl/src/epd_driver.c`。

**BLE Services：**GAP、GATT、DIS、ESLS（Electronic Shelf Label Service）、OTS（Object Transfer
Service，用於影像 blob 下載）、FOTAS（專有的韌體無線更新 service）——
`ATT_GAPS_SERVICE, ATT_GATTS_SERVICE, ATT_DIS_SERVICE, ATT_ESLS_SERVICE, ATT_OTS_SERVICE,
ATT_FOTAS_SERVICE`。

**ESL command 如何抵達——這不是單純的 GATT 寫入。**在由
ESL Access Point 完成初始 provisioning 之後（請見 [3.3](#33-central-esl-ap--esl-access-point)），標籤會透過連線接收其週期性
廣播（periodic advertising）同步資訊（`BLE_PADV_EVT_PADV_SYNC_TRANSFER_RECEIVED_V2`），選擇
其 subevent（`ble_cmd_periodic_sync_subevent_set()`），啟用 periodic-adv 接收
（`ble_cmd_periodic_adv_receive_enable()`），並**終止 GATT 連線**——此後它
只會監聽 periodic advertising 廣播。每個 `BLE_PADV_EVT_PADV_REPORT_V2` 都會被掃描
是否含有 `GAP_AD_TYPE_ENCRYPTED_ADVERTISING_DATA` AD 結構，以已 provisioning 的同步金鑰進行 AES-CCM 解密，
並傳給 `app_esl_cmd_parsing()`，後者依 command opcode 進行切換
（來自 `components/network/bluetooth/ble-host/ble-service/esls/include/ble_service_esls.h`）：

```c
ESL_CMD_PING, ESL_CMD_UNASSOCIATE_FROM_AP, ESL_CMD_SERVICE_RESET, ESL_CMD_FACTORY_RESET,
ESL_CMD_UPDATE_COMPLETE, ESL_CMD_READ_SENSOR_DATA, ESL_CMD_REFRESH_DISPLAY,
ESL_CMD_DISPLAY_IMAGE, ESL_CMD_DISPLAY_TIMED_IMAGE, ESL_CMD_LED_CONTROL, ESL_CMD_LED_TIMED_CONTROL
```

LED command 直接驅動 GPIO；顯示 command 會針對暫存於 flash 的影像資料（另外透過 OTS 接收）觸發 `esl_epd_image_process()`；
讀取感測器會回傳範例感測器
資料；factory reset 會觸發軟體 reset。任何回應都會重新以 AES-CCM 加密，並透過 `ble_cmd_periodic_adv_rsp_data_set()` 排入
下一個 periodic-adv 回應時槽——回應是透過
加密的 periodic advertising 送出，而不是 GATT notification。

韌體更新透過 FOTAS characteristic（`ble_fota_data()`/`ble_fota_cmd()`）進行，由
週期性的 FOTA 計時器驅動。

**測試：**此示範必須與 `central-esl-ap` 一起測試——完整的 provisioning／測試流程請見
[3.3](#33-central-esl-ap--esl-access-point)。在完成 provisioning 之前，標籤會以可連線方式廣播為 **`ESL_DEMO`**（`main.c` 中的 `DEVICE_NAME`），
這正是 `central-esl-ap` 在將未關聯的標籤設定加入網路時所掃描的對象。

---

## 3. BLE Central 示範應用程式 { #3-ble-central-demo-applications }

路徑：[`examples/bluetooth-le/central/`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/bluetooth-le/central)。

### 3.1 central-trsp — Transparent Service { #31-central-trsp-transparent-service }

路徑：`examples/bluetooth-le/central/central-trsp/`。這是 `periph-trsp` 的 central 角色對應版本，
透過 BLE 將 UART 連線橋接至 TRSP peripheral。

**GATT client services：**GAPS、GATTS、DIS、TRSPS（與 peripheral 端相同的組合）。
`link0_svcs_handles_get()` 會在 `BLE_ATT_GATT_EVT_DB_PARSE_COMPLETE` 時取得這四個 service 的 client handle。

**掃描與連線：**掃描時會過濾廣播報告中的本地名稱 `"TRSP_DEMO"`；符合時
會停止掃描並呼叫 `ble_cmd_conn_create()`。GATT 資料庫解析完成後，
`svcs_trspc_multi_cmd_handler()` 會執行固定的連線後序列：MTU 交換 → data-length
更新 → 啟用 TRSPS notify CCCD → 啟用 GATT "service changed" indicate CCCD → 讀取 DIS
製造商名稱 → 讀取 DIS 韌體版本。

**UART → BLE：**UART RX 由 `uart_data_handler()` 緩衝，與 `periph-trsp` 完全相同——位元組
會累積到 MTU 上限或 `\n`/`\r`，然後 `trsp_data_send_from_isr()` 將
`APP_REQUEST_TRSPC_DATA_SEND` 放入佇列：

```c
static bool uart_data_handler(char ch)
{
    bool status = false;
    static uint8_t rx_buffer[DEFAULT_MTU];
    static uint8_t index = 0;

    rx_buffer[index++] = ch;

    if (index >= (g_trsp_mtu - 3)) // 3 bytes header
    {
        trsp_data_send_from_isr(rx_buffer, index);
        index = 0;
    }
    else if ((ch == '\n') || (ch == '\r'))
    {
        trsp_data_send_from_isr(rx_buffer, (index - 1)); // (-1) removed '\n' or '\r'
        index = 0;
        status = true;    // indicates the system can enable sleep mode
    }

    return status;
}

static void trsp_data_send_from_isr(uint8_t *p_data, uint8_t length)
{
    // if there is data pending, still send old data and skip new data
    if (g_data_send_pending == false)
    {
        g_rx_buffer_length[g_uart_index] = length;
        memcpy(&g_rx_buffer[g_uart_index][0], p_data, length);

        g_uart_index++;
        if (g_uart_index == UART_BUFF_DEPTH)
        {
            g_uart_index = 0;
        }
        // send queue to task_bla_app
        if (app_request_set(APP_TRSP_C_HOST_ID, APP_REQUEST_TRSPC_DATA_SEND, true) == false)
        {
            // No application queue buffer. Error.
        }
    }
}
```

實際的 GATT 寫入稍後在應用程式 task 中、於 `APP_REQUEST_TRSPC_DATA_SEND`
處理常式內進行：

```c
case APP_REQUEST_TRSPC_DATA_SEND:
    status = ble_svcs_trsps_client_send(host_id,
                                        BLE_TRSP_WRITE_TYPE,    // BLEGATT_WRITE_WITHOUT_RSP by default
                                        handles.hdl_udatrw01,
                                        &g_rx_buffer[g_uart_transmit_index][0],
                                        g_rx_buffer_length[g_uart_transmit_index]);

    if (status == BLE_ERR_OK)
    {
        g_data_send_pending = false;
        g_uart_transmit_index = (g_uart_transmit_index + 1) % UART_BUFF_DEPTH;
    }
    else
    {
        g_data_send_pending = true;
        app_request_set(host_id, APP_REQUEST_TRSPC_DATA_SEND, false);    // re-send
    }
    break;
```

**BLE → UART：**`ble_svcs_trsps_evt_handler()` 處理來自
server 的 TRSPS notify/indicate 事件，並將 payload 直接印到主控台：

```c
static void ble_svcs_trsps_evt_handler(ble_evt_att_param_t *p_param)
{
    if (p_param->gatt_role == BLE_GATT_ROLE_CLIENT)
    {
        switch (p_param->event)
        {
        case BLESERVICE_TRSPS_UDATNI01_NOTIFY_EVENT:
        case BLESERVICE_TRSPS_UDATNI01_INDICATE_EVENT:
        {
            uint8_t *p_data;

            p_data = pvPortMalloc(p_param->length + 1);
            if (p_data != NULL)
            {
                memcpy(p_data, p_param->data, p_param->length);
                *(p_data + p_param->length) = '\0';
                printf("%s\n", p_data);
                vPortFree(p_data);
            }
        }
        break;

        default:
            break;
        }
    }
}
```

**測試：**此示範沒有可供選擇的廣播——它是 central，因此會掃描並
自動連線至以 `"TRSP_DEMO"` 廣播的對端（例如 `periph-trsp` 開發板）。燒錄一塊
`periph-trsp` 開發板與一塊 `central-trsp` 開發板並將兩者上電；central 一看到
peripheral 的廣播就會連線。在兩塊開發板的 UART0（115200 鮑率）上使用 `UART_BREAK_TOOL.exe`（請見
[1](#1-building-and-running-a-demo)）——在任一塊開發板上輸入內容，
並觀察資料出現在另一塊上。

### 3.2 central-data-rate — 傳輸量測試（Central） { #32-central-data-rate-throughput-test-central }

路徑：`examples/bluetooth-le/central/central-data-rate/`。在共用骨架之上增加 `control-cmd/` UART 文字主控台
模組。

**GATT client services：**與 `central-trsp` 相同的 GAPS/GATTS/DIS/TRSPS 組合，且連線後序列
`svcs_trspc_multi_cmd_handler()` 也相同。連線目標位址預設為
固定值，可透過下方的 `tAddr` command 覆寫。

**UART command 主控台**（以資料表驅動，位於 `control-cmd/include/ctrl_cmd.h`）：

| Command | 說明 |
|---|---|
| `help` | 列出所有支援的 command。 |
| `param` | 取得目前的 data-rate 測試參數（MAC 位址、目的 MAC 位址、連線間隔、PHY、封包大小、測試長度、測試模式）。 |
| `lAddr` | 列出裝置本身的 MAC 位址。 |
| `tAddr` | 列出／設定目標 MAC 位址。 |
| `createCon` | 嘗試與 data-rate peripheral 建立連線。 |
| `cancelCon` | 取消進行中的建立連線。 |
| `disconnect` | 中斷目前的連線。 |
| `conEnc` | 為測試連線啟用 BLE 加密。 |
| `conInt` | 設定連線間隔。 |
| `phy` | 設定 PHY。 |
| `dataLen` | 設定測試的最大封包資料長度。 |
| `testTxLen` | 設定測試要傳輸的資料總量。 |
| `testMode` | 設定測試模式：傳送或接收。 |
| `testStart` | 開始 data-rate 測試。 |
| `testStop` | 停止 data-rate 測試。 |
| `channelmapSet` | 設定 BLE channel 分類。 |
| `channelmapRead` | 讀取 BLE channel 對應表（channel map）。 |

**測試協定：**在 TX 模式下，central 會先向對端送出 `pRxtest<len>` 識別字串，等待
對端的 write-response ack，然後以 write-without-response 串流傳送固定大小的區塊，直到
送出 `len` 位元組，並每 5% 印出進度。在 RX 模式下，central 會送出 `pTxtest<len>` 加上
`set_param=...` 字串以同步 PHY/data-length/interval，然後以硬體計時器為基礎的時鐘
計算收到的 notification；一旦收到目標長度，就會印出經過時間、總
位元組數，以及計算出的傳輸量（bps）。

**測試：**將一塊 `periph-data-rate` 開發板與一塊 `central-data-rate` 開發板上電，並使用 `UART_BREAK_TOOL.exe`
（請見 [1](#1-building-and-running-a-demo)）連接 central 的 UART0（115200 鮑率）。開機時，central 會印出其角色、本機／目標位址，
以及上表的完整 command 清單：

<img src="picture/data_rate_central_testing/boot_log_command_list.png" width="500">

1. **建立連線：**確認目標的 MAC 位址（可用 `tAddr` 變更），然後執行
   `createCon`。central 會執行 MTU 交換、CCCD 設定，並讀取 DIS
   製造商名稱／韌體版本：

   <img src="picture/data_rate_central_testing/connect_log.png" width="420">

2. **設定測試條件：**使用參數 command（`conInt`、`phy`、`dataLen`、`testTxLen`、
   `testMode` 等）設定測試。
3. **開始測試：**`testStart`。完成後，傳輸速率會印在 RX
   端：

   <img src="picture/data_rate_central_testing/test_result_log.png" width="420">

### 3.3 central-esl-ap — ESL Access Point { #33-central-esl-ap-esl-access-point }

路徑：`examples/bluetooth-le/central/central-esl-ap/`。晶片型號：僅 RF1301、RT584H、RT584HA4、
RT584L。作為 ESL 網路的 Access Point：provisioning ESL 標籤、傳輸顯示影像，
並透過 Periodic Advertising with Responses（PAwR）發出 LED／感測器 command。

**GATT client services：**GAPS、GATTS、DIS、ESLS、OTS、FOTAS。

**兩種控制介面**，兩者都驅動 `main.c` 中相同的底層輔助函式：
1. 二進位 UART "gateway" 協定（`ble_esl_ap_cmd_handle.c` + `uart_handler.c`），封包格式為
   `Header(FF FC FC FF) | Length(2) | CommandID(1) | Parameters(N) | Checksum(1)`——供
   外部主機／閘道器工具使用。
2. 互動式文字 CLI（`cli/src/cli_cmd_ap.c`），在建置時定義
   `SUPPORT_DEBUG_CONSOLE_CLI=1` 時啟用。

**Provisioning 新標籤：**未 provisioning 的標籤會以 ESL service UUID 進行可連線廣播。
AP 掃描後以一般方式連線（CLI `connect`），並在 GATT discovery 之後執行 15 個步驟的序列：
MTU 交換、data-length 更新、ESLS/OTS/FOTAS CCCD 訂閱、讀取顯示／影像／
感測器／LED 能力 handle，然後開啟一個 **L2CAP connection-oriented channel**
（`ble_cmd_l2cap_chan_connect()`，SPSM `0x0025`），之後用於大量影像傳輸。接著 CLI
`config [address]` command（或 UART command `0x21`）會寫入標籤的 ESL 位址、AP
同步金鑰 + nonce、ESL 回應金鑰 + nonce，以及目前的絕對時間——之後
標籤即為「已同步」，開始在其指派的 PAwR subevent 上監聽，並且通常會停止
可連線廣播（請見 [2.5](#25-periph-esl--electronic-shelf-label)）。

**影像儲存指派：**CLI `updatei [idx] [bw/red]` command（或 UART `0x22`/`0x23`）
透過 **OTS** 選擇目標影像物件（`OLCP_OPCODE_GO_TO`，然後以 `OACP_OPCODE_WRITE` 保留物件長度），
再透過 provisioning 期間開啟的 L2CAP channel 串流傳送實際的影像位元組，
並採用 credit-based 流量控制。

**Enhanced create connection：**標籤一旦同步（通常不再可連線），
AP 就會透過*第二種*連線機制連到它——CLI `padvconnect [addr] [esl_addr]`（或
UART `0x03`）會以標籤被指派的 PAwR `adv_handle` 與
`subevent`（設為標籤的 group id）呼叫 `ble_cmd_extend_conn_create_v2()`。這會讓 AP 透過標籤的 PAwR subevent
而非一般可掃描廣播連線到標籤；以此方式連線後，會重複使用 provisioning 時相同的 GATT/OTS/L2CAP
機制進行後續的影像更新或 FOTA。

**PAwR — LED 控制與感測器讀取：**啟動 PAwR train（CLI `sync 1`）會依序串接
`ble_cmd_extended_adv_parameter_set()` → `ble_cmd_adv_set_random_addr_set()` →
`ble_cmd_periodic_adv_parameter_set()`（間隔、subevent 數量／間隔、回應時槽時序）
→ `ble_cmd_periodic_adv_enable_set()` → `ble_cmd_extended_adv_enable_set()`。LED 控制
（CLI `led [esl_addr] [on/off]`）與感測器資料讀取會建立 ESL Control Point command、以 AES-CCM
加密，並透過
`ble_cmd_periodic_adv_subevent_data_set()` 排入正確的 subevent。回應以 PAwR 回應時槽報告
（`BLE_PADV_EVT_PADV_RESPONSE_REPORT`）形式抵達，經解密後，由與以連線為基礎的回應相同的
`app_esl_rsp_data_parsing()` opcode switch 分派（`ESL_RSP_ERROR`、
`ESL_RSP_LED_STATE`、`ESL_RSP_BASIC_STATE`、`ESL_RSP_DISPLAY_STATE`、`ESL_RSP_SENSOR_VALUE` 等）。
CLI 的 group 表可讓您以單一 LED 或感測器讀取 command 指定一個或多個標籤。

**FOTA：**僅透過 UART gateway 協定提供（沒有 CLI command）。OTA 控制
subcommand（query/start/erase/apply/...）會寫入 FOTAS command characteristic；影像
資料則串流寫入 FOTAS 資料 characteristic。由於已同步的標籤通常只能
透過 PAwR-subevent 連線到達，FOTA 實際上是透過 enhanced connection 執行。

**測試：**將 `periph-esl` 燒錄到一個或多個標籤，並將 `central-esl-ap` 燒錄到 AP 開發板。下方的
截圖使用 "ESL Tool"（一個 Windows GUI，驅動 AP 的 UART 二進位 gateway
協定，連接至 AP 的 UART1），而不是 CLI，但兩種方式的流程相同。

**準備：**將 ESL Tool 連接至 AP 的 UART1，然後按下 **Start Ap** 以啟用 PAwR。

<img src="picture/esl_ap_central_testing/esl_tool_connect.png" width="480">

PAwR 成功啟動後，AP 的 UART0 除錯記錄（115200 鮑率）會顯示 periodic-adv
subevent 正在送出：

<img src="picture/esl_ap_central_testing/pawr_start_uart_log.png" width="360">

1. **設定裝置：**掃描以找出未同步的標籤，並連線將其設定加入
   網路。加入後，標籤會移至已加入清單，並被指派 Group/ESL ID：

   <img src="picture/esl_ap_central_testing/configure_device_joined.png" width="480">

2. **透過 enhanced create connection 變更影像儲存：**選擇一個已加入的裝置並按下
   **Enhance Crate Connect**；連線後按鈕會變綠，接著即可
   傳輸所選影像。傳輸完成後，ESL Tool 會自動送出 "update complete" 以中斷連線。

   <img src="picture/esl_ap_central_testing/enhance_create_connect.png" width="480">
   <img src="picture/esl_ap_central_testing/image_transfer_progress.png" width="480">

   在 Group 表下，選擇一個或多個裝置，並使用 **Display Image** 搭配
   **Image Index** 變更標籤所顯示的已儲存影像：

   <img src="picture/esl_ap_central_testing/display_image_by_index.jpeg" width="480">

3. **透過 PAwR 進行 LED 控制：**在 Group 表下，選擇一個或多個標籤，並使用 **ON**／
   **OFF** 控制其 LED。

   <img src="picture/esl_ap_central_testing/led_control.jpeg" width="480">

4. **透過 PAwR 讀取感測器資料：**選定感測器索引後，**Read** 會在 **Received Sensor Data** 欄位
   傳回每個已勾選標籤的值。

   <img src="picture/esl_ap_central_testing/read_sensor_data.jpeg" width="480">

5. **韌體 OTA：**必須再次建立 enhanced connection（如步驟 2），之後
   OTA 面板的 5 步驟序列——Select Bin File、Check Version、Check Bank1 State、Download
   FW、CRC Check And Reboot——才能執行。

   <img src="picture/esl_ap_central_testing/ota_panel.png" width="480">

---

## 4. BLE Central + Peripheral 示範應用程式 { #4-ble-central-peripheral-demo-application }

### 4.1 multi-1c1p { #41-multi-1c1p }

路徑：`examples/bluetooth-le/multi-link/multi-1c1p/`。在單一裝置上同時執行 central 角色與 peripheral
角色，兩者都使用 TRSP——它可以連出至 TRSP peripheral，
同時也接受來自其他 TRSP central 的連線：

```
[periph-trsp]  <-- host id 0 -->  [multi-1c1p]  <-- host id 1 -->  [central-trsp]
                TRSPS(server) <-> TRSPS-C(client)      TRSPS-P(server) <-> TRSPS(client)
```

**Service 與連線角色：**兩條連線重複使用同一組 TRSP+GAPS+GATTS+DIS service 組合。
`ble_profile_def.c` 將 Link 0 定義為僅 client，Link 1 定義為僅 server；
`ble_profile_app.c` 的 `ble_app_link_info[]` 將 host id 0 設為 `.gap_role = BLE_GAP_ROLE_CENTRAL`，
host id 1 設為 `.gap_role = BLE_GAP_ROLE_PERIPHERAL`。它自己的 peripheral 連線以
`"TRSP1C1P"` 廣播；其 central 連線則尋找以 `"TRSP_DEMO"` 廣播的對端（即
`periph-trsp` 類型的 peripheral）。

**UART command 主控台**（`control-cmd/`，以資料表驅動）：

| Command | 說明 |
|---|---|
| `Help` | 列出所有支援的 command。 |
| `Send=<host_id>,<len>,<data>` | 在指定連線上傳送資料，例如 `Send=0,5,12345`。 |
| `EnAdv` | 啟用廣播（針對 peripheral 連線，host id 1）。 |
| `DisAdv` | 停用廣播。 |
| `EnScan` | 啟用掃描（針對 central 連線，host id 0）。 |
| `DisScan` | 停用掃描。 |
| `Disconnect=<host_id>` | 中斷指定的連線。 |

沒有明確的 "connect" command：`EnScan` 會開始掃描，且裝置一看到
本地名稱符合 `"TRSP_DEMO"` 的廣播者就會自動連線。

**測試：**將 `multi-1c1p` 與一塊 `periph-trsp` 開發板（用於 central 連線）一起燒錄，並為了
測試 peripheral 連線，連接一支手機或一塊 `central-trsp` 開發板。
1. **掃描與連線：**`EnScan` 會找到並自動連線至 `periph-trsp` 對端；client 會執行
   與 `central-trsp` 相同的 MTU/CCCD/DIS 交握。
2. **Central 連線的資料傳輸：**使用 `Send=0,...` 傳送；來自
   對端的 notification 會印到 UART。
3. **Peripheral 連線的資料傳輸：**使用 `EnAdv` 以 `"TRSP1C1P"` 廣播，從手機的
   BLE 掃描 App 連線，在 TRSP service 上啟用 notify，然後使用 `Send=1,...` 將資料傳送給
   手機，並從手機寫入以觀察其印在 UART 上。

---

## 5. 其他示範應用程式 { #5-other-demo-applications }

路徑：[`examples/bluetooth-le/others/`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/bluetooth-le/others)。

### 5.1 ibeacon { #51-ibeacon }

路徑：`examples/bluetooth-le/others/ibeacon/`。一個最精簡的不可連線 beacon 發射器，
遵循 Apple 的 iBeacon 廣播格式。沒有 UART command 介面，也沒有用於 beacon 內容的 Kconfig
選項——所有內容都是 `adv_init()`
（`ibeacon/src/main.c`）中寫死的位元組陣列：

```c
uint8_t adv_data[] =
{
    0x02, GAP_AD_TYPE_FLAGS, 0x06,                  // LE General Discoverable Mode
    0x1A, GAP_AD_TYPE_MANUFACTURER_SPECIFIC_DATA,   // Manufacturer data length, Type
    0x4C, 0x00,                                     // 0x004C: Apple, Inc.
    0x02,                                           // iBeacon advertisement indicator
    0x15,                                           // Data length
    0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08, // Proximity UUID part 1
    0x09, 0x10, 0x11, 0x12, 0x13, 0x14, 0x15, 0x16, // Proximity UUID part 2
    0x00, 0x11,                                     // Major ID
    0x00, 0x22,                                     // Minor ID
    0xD8,                                           // Measured TX Power (-40dBm: 256-40=0xD8)
};
```

廣播類型為 `ADV_TYPE_ADV_NONCONN_IND`（不可連線），間隔 100ms——沒有任何裝置能
連線至此裝置；它在開機後會持續廣播。若要自訂 UUID／major／minor／TX
power，請直接編輯此陣列並重新編譯。

**測試：**燒錄開發板，並使用任何支援 iBeacon 的掃描 App（例如一般的 BLE 掃描器或
專用的 beacon 定位 App）觀察所廣播的 UUID／major／minor 以及估算距離。

### 5.2 at-command { #52-at-command }

路徑：`examples/bluetooth-le/others/at-command/`。將大部分 BLE command API 以 UART
AT command 主控台的形式提供，既可作為互動式測試工具，也可作為如何呼叫
底層 `ble_cmd_*` API 的參考。

> 另一個相關的示範 `examples/bluetooth-le/others/script-test/` 包含一個類似但
> **不完全相同**的 AT command 引擎（有更多偏測試／診斷的 command，在共用 command 如 `+CRCON` 上，部分
> 參數數量也不同）。它是獨立的 command 介面，本文不予涵蓋。

**傳輸方式：**UART，115200 鮑率，TX/RX 為 GPIO17/GPIO16，透過以前綴 `"AT+"` 註冊的共用 CLI shell
以行為單位處理。可在同一行中以 `;` 分隔串接多個 command。

**語法：**
- `AT+CMD` — 執行／不帶參數的設定
- `AT+CMD?` — 讀取目前的值
- `AT+CMD=<params>` — 帶參數的設定（以逗號分隔）
- `AT+CMD=?` — 印出該 command 的用法／說明文字

**回應：**成功時回應 `OK`；失敗時回應 `ERROR <REASON>`（例如 `ERROR BUSY`、`ERROR
INVALID_PARAM`、`ERROR INVALID_STATE`、`ERROR INVALID_HOST_ID`、`ERROR INVALID_HANDLE`、`ERROR
CMD_NOT_SUPPORTED`）。非同步的 BLE stack 事件（連線、中斷連線、廣播報告、RSSI、MTU
交換、PHY 更新等）會由應用程式的
事件處理常式以自由格式、人類可讀的行印出——沒有正式的 `+EVENT:` 前綴機制。

`AT+HELP` 會印出每個支援的 command 及其單行說明，內容是即時從
command 表（`ble-atcmd/src/atcmd_command_list.c`）讀取——它永遠與實際
韌體同步，是在真實硬體上最適合先執行的 command。

Command 表分為 9 個群組，與原始碼的資料夾配置相符：

下方每個 command 的確切參數範圍，皆複製自該 command 自身內建的說明
文字（其原始檔案位於 `ble-atcmd/src/command/` 下的 `test_cmd()`）——可在
真實硬體上執行 `AT+<CMD>=?` 即時查看相同的文字。

**Other**

| Command | 說明 | 參數 |
|---|---|---|
| `+RFRST` | RF/SoC reset。 | — |
| `+HELP` | 印出完整 command 清單。 | — |
| `+ROLE?` | 依 host id 讀取角色（central/peripheral）。 | — |
| `+ALLPARAM?` | 傾印所有快取的 BLE 參數（位址、廣播／掃描參數、廣播資料、scan response、連線參數、MTU）。 | — |
| `+SLEEP` | 允許裝置在閒置時睡眠。 | — |
| `+WAKEUP` | 讓裝置保持清醒。 | — |
| `+READFALS` | 讀取 filter accept list 大小。 | — |
| `+ADDFAL=<num>,<addr>` | 將裝置加入 filter accept list。 | `num`：位址類型；`addr`：`XX:XX:XX:XX:XX:XX` |
| `+CLEARFAL` | 清除 filter accept list。 | — |
| `+REMOVEFAL=<num>,<addr>` | 從 filter accept list 移除裝置。 | 與 `+ADDFAL` 相同 |

**Advertising**

| Command | 說明 | 參數 |
|---|---|---|
| `+ENADV` | 啟用廣播。一律針對 host id 1（peripheral 角色）。 | — |
| `+DISADV` | 停用廣播。 | — |
| `+ADVINT?` / `+ADVINT=<min>,<max>` | 取得／設定廣播間隔。 | `min`,`max`：**32–16384**（各 × 0.625ms）；`min` < `max` |
| `+ADVCHMAP?` / `+ADVCHMAP=<num>` | 取得／設定廣播 channel 對應表。 | `num`：**0–7** bitmap（bit0=ch37、bit1=ch38、bit2=ch39） |
| `+ADVTYPE?` / `+ADVTYPE=<num>[,<addr_type>,<addr>]` | 取得／設定廣播類型；directed 形式（`<num>`=1）還需帶入目標位址。 | `num`：**0–3**（0=可連線且可掃描的 undirected、1=可連線的 directed、2=可掃描的 undirected、3=不可連線的 undirected）；`addr_type`：0=public/1=random；`addr`：`XX:XX:XX:XX:XX:XX` |
| `+ADVDATA?` / `+ADVDATA=<hex>` | 取得／設定廣播資料。 | `hex`：以冒號分隔的 AD 結構位元組；每個 AD 結構的第一個位元組為其長度，**0x00–0x1F** |
| `+SCANRSP?` / `+SCANRSP=<hex>` | 取得／設定 scan response 資料。 | 與 `+ADVDATA` 相同的 hex 格式 |

**Connect**

| Command | 說明 | 參數 |
|---|---|---|
| `+DISCON=<host_id>` | 中斷指定的連線。 | `host_id`：**0–1** |
| `+CONINT?` / `+CONINT=<host_id>,<min>,<max>` | 取得／設定連線間隔。 | `host_id`：0–1；`min`,`max`：**6–3200**（× 1.25ms）；`min` < `max` |
| `+CONLAT?` / `+CONLAT=<host_id>,<latency>` | 取得／設定連線 latency。 | `host_id`：0–1；`latency`：**0–499** |
| `+CONSUPTMO?` / `+CONSUPTMO=<host_id>,<timeout>` | 取得／設定 supervision timeout。 | `host_id`：0–1；`timeout`：**10–3200**（× 10ms） |
| `+CONPARAM?` / `+CONPARAM=<host_id>,<min>,<max>,<latency>,<timeout>` | 一次取得／設定所有連線參數。 | `host_id`：0–1；`min`,`max`：6–3200；`latency`：0–499；`timeout`：10–3200 |

這四個間隔／latency／timeout command 在其說明文字中共用一項限制：
`supervision_timeout × 4 > conn_interval_max × (1 + latency)`。

**Scanning**

| Command | 說明 | 參數 |
|---|---|---|
| `+ENSCAN` | 啟用掃描。 | — |
| `+DISSCAN` | 停用掃描。 | — |
| `+SCANTYPE?` / `+SCANTYPE=<num>` | 取得／設定掃描類型。 | `num`：0=passive、1=active |
| `+SCANINT?` / `+SCANINT=<num>` | 取得／設定掃描間隔。 | `num`：**4–16384**（× 0.625ms） |
| `+SCANWIN?` / `+SCANWIN=<num>` | 取得／設定掃描視窗。 | `num`：**4–16384**（× 0.625ms） |

**Address**

| Command | 說明 | 參數 |
|---|---|---|
| `+DEVADDR?` / `+DEVADDR=<addr>` | 取得／設定裝置本身的位址。 | `addr`：`XX:XX:XX:XX:XX:XX`（random 位址需要 `addr[5] >= 0xC0`） |
| `+DEVADDRTYPE?` / `+DEVADDRTYPE=<num>` | 取得／設定裝置本身的位址類型。 | `num`：0=public、1=random |
| `+DADDR?` / `+DADDR=<addr>` / `+DADDR=<num>,<addr>` | 取得／設定 `+CRCON` 使用的預設目標位址。 | `num`：位址類型；`addr`：`XX:XX:XX:XX:XX:XX` |

**Connect_Other**

| Command | 說明 | 參數 |
|---|---|---|
| `+SBOND` / `+SBOND=<num>` | 設定 BLE 綁定旗標。 | `num`：旗標（command 自身的說明文字中未公布範圍） |
| `+PLDATALEN=<host_id>,<octets>` | 設定某條連線的最大 TX payload 位元組數。 | `host_id`：0–1；`octets`：**27–251** |
| `+IBOND` | 初始化 BLE 綁定資訊／儲存區。 | — |
| `+PHY?` / `+PHY=<host_id>,<tx_phy>,<rx_phy>,<coded_option>` | 取得／設定 PHY。 | `host_id`：0–1；`tx_phy`,`rx_phy`：1=1M、2=2M、4=Coded；`coded_option`（僅在 TX/RX=4 時使用）：0=no-preference、1=S2、2=S8 |
| `+PREPLDATALEN?` / `+PREPLDATALEN=<octets>` | 取得／設定偏好的 TX payload 長度。 | `octets`：**27–251** |
| `+PFMTUS=<host_id>,<mtu>` | 設定偏好的 MTU 大小。 | `host_id`：0–1；`mtu`：**23–247** |
| `+RMTUS=<host_id>` | 讀取 MTU 大小。 | `host_id`：0–1 |
| `+READPHY=<host_id>` | 讀取目前的 PHY。 | `host_id`：0–1 |
| `+RSCCCD=<host_id>` | 重新連線後還原上次綁定的 CCCD 狀態。 | `host_id`：0–1 |
| `+READRSSI=<host_id>` | 讀取 RSSI。 | `host_id`：0–1 |
| `+SEC` / `+SEC=<host_id>` | 送出 security request。 | `host_id`：0–1 |

**Master**（GATT client 操作）

| Command | 說明 | 參數 |
|---|---|---|
| `+EXMTUS=<host_id>,<mtu>` | 與 server 交換 MTU。 | `host_id`：0–1；`mtu`：**23–247** |
| `+READ=<host_id>,<handle>` | 讀取 characteristic 值。 | `host_id`：0–1；`handle`：**0–65535** |
| `+WRITE=<host_id>,<handle>,<len>,<data>` | 寫入值（有回應）。 | `host_id`：0–1；`handle`：0–65535；`len`：**0–244**（必須 ≤ MTU 大小 − 3） |
| `+WRITENRSP=<host_id>,<handle>,<len>,<data>` | 寫入值（無回應）。 | 與 `+WRITE` 相同 |
| `+READCCCD=<host_id>,<handle>` | 讀取 CCCD。 | `host_id`：0–1；`handle`：0–65535 |
| `+WRITECCCD=<host_id>,<handle>,<value>` | 寫入 CCCD。 | `host_id`：依此 command 自身的說明文字為 **0–0**（此群組中其他每個 command 皆允許 0–1——可能是原始碼中的文件筆誤，而非刻意的限制）；`handle`：0–65535；`value`：0=同時停用、1=僅 notify、2=僅 indicate、3=notify+indicate |

**Create_Connect**

| Command | 說明 | 參數 |
|---|---|---|
| `+CRCON=<addr_type>,<addr>` | 建立連線，例如 `AT+CRCON=1,11:12:13:BB:BB:C4`。 | `addr_type`：位址類型（0=public/1=random，未明確公布範圍）；`addr`：`XX:XX:XX:XX:XX:XX` |
| `+CCCON` | 取消進行中的建立連線。 | — |
| `+CCONINT?` / `+CCONINT=<min>,<max>` | 取得／設定建立連線的間隔。 | `min`,`max`：**6–3200**（× 1.25ms）；`min` < `max` |
| `+CCONLAT?` / `+CCONLAT=<latency>` | 取得／設定建立連線的 latency。 | `latency`：**0–499** |
| `+CCONSUPTMO?` / `+CCONSUPTMO=<timeout>` | 取得／設定建立連線的 supervision timeout。 | `timeout`：**10–3200**（× 10ms） |

**Slave**（GATT server 操作）

| Command | 說明 | 參數 |
|---|---|---|
| `+DEVAP=<num>` | 設定 GAP appearance。 | `num`：**0–65535** |
| `+DEVNAME=<string>` | 設定 GAP 裝置名稱。 | `string`：長度 **1–30** |
| `+PCONPAR=<min>,<max>,<latency>,<timeout>` | 設定 GAP 偏好連線參數。 | `min`,`max`：6–3200；`latency`：0–499；`timeout`：10–3200 |
| `+NFY=<host_id>,<handle>,<len>,<data>` | 送出 notification。 | `host_id`：0–1；`handle`：0–65535；`len`：**0–244**（必須 ≤ MTU 大小 − 3） |
| `+IND=<host_id>,<handle>,<len>,<data>` | 送出 indication。 | 與 `+NFY` 相同 |
| `+READRSP=<host_id>,<handle>,<len>,<data>` | 為待處理的 characteristic 讀取送出 read response。 | 與 `+NFY` 相同 |

**已知限制：**較新的 Extended/Periodic Advertising 與 L2CAP command 群組
（`ble_extended_advertising.h`、`ble_l2cap.h`——請見 User Guide 的 API 參考）在此示範中並未以
AT command 提供；它們仍只能直接透過 C API 使用。
