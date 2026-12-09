# RT58x BLE Mesh SDK 應用指南 { #rt58x-ble-mesh-sdk-application-guide }

## 簡介 { #introduction }

RT58x 系列以 ARM Cortex-M CPU 為核心，可同時執行多種無線協定，包括 Bluetooth LE、Bluetooth Mesh、Zigbee、
802.15.4 以及 2.4GHz 專有連結（proprietary links）。

本文件涵蓋
[`examples/bluetooth-le/mesh/`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/bluetooth-le/mesh) 底下的 BLE Mesh 範例：`lightness-trsp` server
範例（具備 lightness element 與 vendor 透通資料 model 的 mesh 節點），以及
`gateway` 範例（provisioner／網路管理者，可由除錯主控台 CLI 或二進位 UART command set 驅動）。gateway 的 UART 線路協定另於
[`RT58x_BLE_Mesh_Gateway_Command_Manual.md`](RT58x_BLE_Mesh_Gateway_Command_Manual.md) 中說明。

## 1. lightness-trsp — Mesh Server 範例 { #1-lightness-trsp-mesh-server-demo }

路徑：[`examples/bluetooth-le/mesh/lightness-trsp/`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/bluetooth-le/mesh/lightness-trsp)。
廣播的裝置名稱：`BLE_MESH`（`lightness-trsp/src/main.c`，`DEVICE_NAME`）。

此範例節點對外提供**兩個 element**——已透過
`ble-mesh-element/src/ble_mesh_element_def.c` 確認：

- **Element 0**——8 個 model：
  - Light Lightness Server
  - Light Lightness Setup Server
  - Generic Level Server（`is_extended = TRUE`，擴充 Light Lightness model，透過 `mmdl_light_lightness_ex_cb`
    共用狀態）
  - Generic OnOff Server（`is_extended = TRUE`，使用相同的擴充機制）
  - Scene Server
  - Scene Setup Server
  - Vendor "Rafael TRSP" Server
  - Vendor "Rafael TRSP" Client
- **Element 1**——3 個 model：一個獨立的 Generic OnOff Server（未擴充）、Scene Server 與
  Scene Setup Server，用來控制第二個獨立的開／關輸出。

### 1.1 Lightness Model { #11-lightness-model }

Element 0 的 Light Lightness server 由 Generic OnOff 與 Generic Level server 擴充——
設定任一擴充 model 的狀態時，都會呼叫 lightness model 的擴充回呼函式
（`mmdl_light_lightness_ex_cb`，`ble_mesh_element_def.c:75,96`），使這三個 model 共用同一份
底層狀態。

### 1.2 Vendor Model（"Rafael TRSP"） { #12-vendor-model-rafael-trsp }

定義於 `components/network/bluetooth/ble-mesh/model/vendor/include/mmdl_trsp_common.h`。
Company ID 為 `0x0864`。Model ID 巨集將 model 編號放在高 16 位元，
Company ID 放在低 16 位元：

```c
#define BLE_COMPANY_ID                      0x0864
#define MMDL_RAFAEL_TRSP_MDL_ID_DEF(id_2B)   ((id_2B)*0x00010000 | (BLE_COMPANY_ID))

#define MMDL_RAFAEL_TRSP_SR_MDL_ID   MMDL_RAFAEL_TRSP_MDL_ID_DEF(0x0831)   // 0x08310864
#define MMDL_RAFAEL_TRSP_CL_MDL_ID   MMDL_RAFAEL_TRSP_MDL_ID_DEF(0x0832)   // 0x08320864
```

- "Rafael TRSP Server" model ID：**`0x08310864`**
- "Rafael TRSP Client" model ID：**`0x08320864`**

三個 vendor opcode，在線路上以 3 個位元組傳送（opcode 位元組，接著是 company ID 低位元組，再來是
company ID 高位元組——標準 SIG vendor opcode 編碼方式）：

| 訊息 | 線路 opcode | 備註 |
|---|---|---|
| Rafael TRSP Status | `C0 64 08` | 由 server 在回應 Set 時自動傳送 |
| Rafael TRSP Set | `C1 64 08` | 需確認（Acknowledged）——會觸發自動的 Status 回送 |
| Rafael TRSP Set Unacknowledged | `C2 64 08` | 不會自動回覆 |

已於 `model/vendor/src/mmdl_trsp_sr_main.c:52,56,89-92` 確認：server 只會針對需確認的 Set opcode 傳送自動回送的
Status，Set Unacknowledged 則不會。

**最大 payload 與時序。** 此範例在一次呼叫中最多可傳送的 vendor-model payload 為
`MAX_TRSP_DATA_LEN = 377` 位元組（`lightness-trsp/src/main.c:54`）。較大的 payload 會被切成 Lower Transport
segment，並重傳直到收到確認；實際的延遲公式已於 `lib-ble-mesh/profile/transport/src/transport.c`
（`tx_retry_timer_delay_get()`）確認，如下：

```
delay = base_timeout + (per_hop_addition × TTL × segment_count × network_transmit_count)
```

其中 `base_timeout = 200ms`、`per_hop_addition = 50ms`
（`lib-ble-mesh/profile/transport/include/transport.h`）。base timeout 是固定加上去的數值，**不會**
乘以傳送次數。

TRSP client/server 對自己的流量寫死 `TTL = 4`
（`model/vendor/src/mmdl_trsp_cl_main.c:36`、`mmdl_trsp_sr_main.c:35`）。`network_transmit_count`
則是 mesh stack 的全域預設值，目前為 `5`
（`lib-ble-mesh/profile/config-model/src/cfg_mdl_mib.c:171`——此行的原始碼註解為
`//Nat need to check`，因此請將 `5` 視為此版本的暫定預設值，而非固定的規格值）。

在 `TTL = 4` 且 `network_transmit_count = 5` 的情況下：

- 1 個 segment 的訊息：`200 + (50 × 4 × 1 × 5)` = **1200 ms**
- 32 個 segment 的訊息（377 位元組 payload 所需的最大值）：`200 + (50 × 4 × 32 × 5)` =
  **32200 ms**

### 1.3 處理透過 BLE Mesh 接收的 Lightness/OnOff 資料 { #13-handling-lightnessonoff-data-received-over-ble-mesh }

回呼函式的註冊位於
[`ble-mesh-element/src/ble_mesh_element_def.c`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/bluetooth-le/mesh/lightness-trsp/ble-mesh-element/src/ble_mesh_element_def.c)；
回呼函式本身則定義於
[`lightness-trsp/src/mesh_mdl_handler.c`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/bluetooth-le/mesh/lightness-trsp/lightness-trsp/src/mesh_mdl_handler.c)。

Element 0 的 lightness 狀態（由 Lightness/Level/OnOff 擴充群組驅動）由下列函式處理：

```c
void app_process_element_lightness_model_state(uint16_t element_address, uint16_t state)
{
    uint8_t element_idx, duty;

    element_idx = element_address - pib_primary_address_get();

    printf("Set element[%d] act level %d\n", element_idx, state);
    if (element_idx == 0)
    {
        duty = 100-((state+1)/655);
        if ((state > 0) && (duty == 0))
        {
            duty = 1;
            duty = 1;
        }
        hosal_pwm_fmt0_duty(ELEMENT0_PWN_ID, duty);
    }
}
```

Element 1 的獨立 Generic OnOff 狀態則由另一個回呼函式處理：

```c
void app_process_element_onoff_model_state(uint16_t element_address, uint16_t state)
{
    uint8_t element_idx;

    element_idx = element_address - pib_primary_address_get();

    if (element_idx == 1)
    {
        if(state == 1)
        {
            hosal_pwm_fmt0_duty(ELEMENT1_PWN_ID, 0);
            printf("Set element[%d] on\n", element_idx);
        }
        else
        {
            hosal_pwm_fmt0_duty(ELEMENT1_PWN_ID, 100);
            printf("Set element[%d] off\n", element_idx);
        }
    }
}
```

串接這些回呼函式的 element/model 表格（`ble_mesh_element_def.c`）：

```c
/* Declare the model list for element 0 */
ble_mesh_model_param_t *el0_light_lightness_element_model_list[] =
{
    &el0_light_lightness_model,
    &el0_light_lightness_setup_model,
    &el0_gen_level_model,
    &el0_gen_on_off_model,
    &el0_scene_model,
    &el0_scene_setup_model,
    &el0_raf_trsp_sr_model,
    &el0_raf_trsp_cl_model,
};

/* Declare the model list for element 1 */
ble_mesh_model_param_t *el1_gen_on_off_element_model_list[] =
{
    &el1_gen_on_off_model,
    &el1_scene_model,
    &el1_scene_setup_model,
};

const uint8_t el0_models_count = (sizeof(el0_light_lightness_element_model_list) / sizeof(el0_light_lightness_element_model_list[0]));
const uint8_t el1_models_count = (sizeof(el1_gen_on_off_element_model_list) / sizeof(el1_gen_on_off_element_model_list[0]));

ble_mesh_element_param_t g_element_info[] =
{
    // element 0, lightness element
    { el0_light_lightness_element_model_list, el0_models_count, 0xFFFF, 0 },
    // element 1, onoff element
    { el1_gen_on_off_element_model_list, el1_models_count, 0xFFFF, 0 },
};
```

每個 element 的 model 數量都是在編譯時以 `sizeof(list)/sizeof(list[0])` 計算，因此一定與其 model list 的長度一致——
它不是手動維護的常數，不會與上方的陣列脫節。

### 1.4 處理透過 BLE Mesh 接收的 Vendor 資料 { #14-handling-vendor-data-received-over-ble-mesh }

```c
void app_process_element_raf_trsp_sr_model_state(raf_trsp_cb_params_t *p_raf_trsp_cb_params)
{
    printf("Get Rafael TRSP data from address 0x%04x\n", p_raf_trsp_cb_params->src_addr);

    for (uint16_t i = 0; i < p_raf_trsp_cb_params->data_len; i++)
    {
        printf("%02x ", p_raf_trsp_cb_params->data[i]);
    }
    printf("\n");
}
```

`p_raf_trsp_cb_params` 的欄位：`src_addr`/`dst_addr`（所收到 TRSP 資料的來源／目的位址）、
`appkey_index`、`is_group`（群組或單播傳送）、`data_len`、`data`。

**在目前的原始碼中，vendor Client model 沒有狀態變更回呼函式**——
`el0_raf_trsp_cl_model` 的回呼欄位為 `NULL`（`ble_mesh_element_def.c:166`）；程式碼中任何地方都沒有
`app_process_element_raf_trsp_cl_model_state()` 函式。Client 角色只會發出 Set/Set-Unacknowledged 請求
（`model/vendor/src/mmdl_trsp_cl_main.c`）；它不需要應用程式回呼函式來接收 Server 自動回送的 Status。

### 1.5 執行 "lightness-trsp" 範例 { #15-running-the-lightness-trsp-demo }

1. 連接 EVK 板的 USB 連接埠，並以 115200 baud 啟動序列終端機（PuTTY 或 Tera Term）。
2. 透過板上按鈕（`app_button_handler()`，`lightness-trsp/src/main.c`）將裝置 reset 為出廠狀態（factory-new）並開始 provisioning：
   - **Button 1**——恢復原廠設定 + 開始 BLE Mesh provisioning（`APP_MESH_PROVISION_EVT`）。
   - **Button 2**——恢復原廠設定 + 開始 BLE GATT provisioning（`APP_GATT_PROVISION_EVT`）。

**使用智慧型手機測試。** 請參閱
`[Tool_05]Android_APP_BLE_Mesh_user_guide_V1.3` 第 5 節，了解如何透過 Android App 將裝置 provisioning 至
mesh 網路。完成 provisioning 後，App 即可驅動 lightness element 的
LED，並透過 vendor model 傳送資料。

**使用另一台裝置測試。** 多塊板子完成 provisioning 後，每塊板子的 log 都會印出其
primary address。可使用其中一塊板子的 UART 主控台，透過 `DstAddr0x<addr>` / `TxAckEnable<0|1>`
主控台 command（`lightness-trsp/src/main.c`，`g_user_cmd_list[]`）直接對另一塊板子的 vendor model 下達 command：

將目的位址設定為 `0x0003`：

```
sysinfo: sys ver 0001
Device provisioned ... primary address 0x0004

destination address invalid, uart data ignore
command example:
DstAddr0x001c
TxAckEnable0
DstAddr0x0003
destination address for uart data: 0x0003
```

之後任何 UART 輸入都會以 TRSP Set 的形式傳送至 `0x0003`：

```
TxAckEnable0
DstAddr0x0003
destination address for uart data: 0x0003
123456
Send Rafael TRSP set, dst addr 0x0003
31 32 33 34 35 36
... result 0
```

接收端的板子（primary address 為 `0x0003`）會記錄收到的 vendor 資料：

```
Device provisioned ... primary address 0x0003
Get Rafael TRSP set from address 0x0004
31 32 33 34 35 36
```

啟用 `TxAckEnable1` 可要求目的端將資料回送給傳送端——此時傳送端也會記錄回傳的
"Rafael TRSP status"：

```
TxAckEnable1
uart data tx with ack 1
12345
Send Rafael TRSP set, dst addr 0x0003
31 32 33 34 35
... result 0
Get Rafael TRSP status from address 0x0003
31 32 33 34 35
```

## 2. gateway — Mesh Provisioner/Network Manager 範例 { #2-gateway-mesh-provisionernetwork-manager-demo }

路徑：[`examples/bluetooth-le/mesh/gateway/`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/bluetooth-le/mesh/gateway)。
gateway 範例提供兩個獨立的控制介面：除錯主控台 CLI（UART0），以及供主機 MCU 使用的二進位
UART command set（UART1）——完整的 UART 線路協定請參閱
[`RT58x_BLE_Mesh_Gateway_Command_Manual.md`](RT58x_BLE_Mesh_Gateway_Command_Manual.md)。

### 2.1 使用 CLI command 執行範例 { #21-running-the-demo-with-cli-commands }

1. 連接 EVK 板的 USB 連接埠。
2. 啟動序列終端機（PuTTY 或 Tera Term）。
3. 將 baud rate 設定為 115200、無同位檢查（no parity）、1 個停止位元（stop bit）。

CLI command，取自 `examples/bluetooth-le/mesh/gateway/cli/src/cli_cmd_gateway.c`：

| Command | 用法 | 範例 | 說明 |
|---|---|---|---|
| `help` | `help` | `help` | 列出 command |
| `provisionall` | `provisionall [start]` | `provisionall 1` | 開始／停止 provisioning 所有未 provisioning 的裝置 |
| `compget` | `compget [address] [page num]` | `compget 0x0123 0` | 取得裝置的 Composition Data |
| `appkeyadd` | `appkeyadd [address]` | `appkeyadd 0x0123` | 將 App key 加入裝置（index 0） |
| `modelappbind` | `modelappbind [address] [model id]` | `modelappbind 0x0123 0x1000` | 將 App key index 0 綁定至特定 model |
| `onoff` | `onoff [address] [onoffstatus]` | `onoff 0x0123 0` | 設定裝置的 Generic OnOff 狀態 |
| `level` | `level [address] [levelstatus]` | `level 0x0123 0x8000` | 設定裝置的 Generic Level 狀態 |
| `nodereset` | `nodereset [address]` | `nodereset 0x0123` | 將裝置 reset 為出廠狀態（factory-new） |
| `devkeyset` | `devkeyset [address] [key] [key] [key] [key]` | — | 手動將 device key 注入 gateway |
| `subadd` | `subadd [dst address] [element address] [address] [model ID]` | — | 新增 model 訂閱（subscription） |
| `subdel` | `subdel [dst address] [element address] [address] [model ID]` | — | 刪除 model 訂閱（subscription） |

已 provisioning 裝置的儲存說明：已 provisioning 裝置的 device key 保存在
`prov_device_list[MAX_PROV_DEVICE_NUM]` 中，`MAX_PROV_DEVICE_NUM = 50`
（`cli_cmd_gateway.c`）——這是存放於 RAM 的陣列，不會持久儲存至 flash，因此每次 gateway 重新開機後都會
清空（先前已 provisioning 的裝置之後需要重新設定，但它們在 mesh 網路本身中仍維持已 provisioning 的狀態）。

**Provisioning 新裝置。** 將 `lightness-trsp` 裝置 reset 為出廠狀態（此時它會開始廣播以供 provisioning）後，
執行 `provisionall 1` 即可掃描並 provisioning 範圍內每一台未 provisioning 的裝置：

```
~# RT58x SDK for BLE Mesh ...
BLE Mesh Client Stack initial ...
timer_low_running_handler(0)
MAC address: 0xce 0x00 0xfc 0xf3 0x44 0xa0
sysinfo: sys ver 0001
~# provisionall 1
auto provision device start
~# start provision device: 0x0309030303080300060f030e040e0403
Send link open to 03 09 03 03 03 08 03 00 06 0f 03 0e 04 0e 04 03
Send link open to 03 09 03 03 03 08 03 00 06 0f 03 0e 04 0e 04 03
Send Provisioning Invite PDU.
Send Provisioning PDU
Get MESH_PRV_PDU_CAPABILITIES
Send Start PDU.
```

**設定裝置。** Provisioning 完成後，使用 `appkeyadd` 與 `modelappbind` 加入 App key，
並將它綁定至目標 model：

```
Get MESH_PRV_PDU_COMPLETE
Provision success
device uuid: 0x0309030303080300060f030e040e0403
element address 0x0100
element count 1

~# appkeyadd 0x0100
add app key to node 0x0100
~# config appkey status [src address: 0x0100]
status 0x00, index: 0
modelappbind 0x0100 0x1000
bind device 0x0100's app key to model 0x1000
~# config model app status [src address: 0x0100]
status 0x00, element_address: 0x0100, appkey index: 0 sig model ID 0x1000
```

**控制裝置。** 綁定 App key 後，即可直接從 CLI 控制該 model：

```
~#
~# onoff 0x0100 0
set onoff status 0 to node 0x0100
~# generic onoff status [src address: 0x0100]
App key index: 0
present onoff: 0
onoff 0x0100 1
set onoff status 1 to node 0x0100
~# generic onoff status [src address: 0x0100]
App key index: 0
present onoff: 1
```

### 2.2 使用 UART command 執行範例 { #22-running-the-demo-with-uart-command }

將 UART 轉 USB 轉接器連接至 EVK 板的 UART1 連接埠，並從主機應用程式傳送二進位 command frame。
完整的 command／事件參考請參閱
[`RT58x_BLE_Mesh_Gateway_Command_Manual.md`](RT58x_BLE_Mesh_Gateway_Command_Manual.md)。
