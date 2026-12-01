# RT58x BLE SDK Service 與 Profile 指南 { #rt58x-ble-sdk-service-profile-guide }

## 簡介 { #introduction }

本文件是使用 Rafael RT58x BLE SDK 建立自訂 BLE GATT service，並將多個 service 組合成 BLE
profile 的參考資料。內容涵蓋 SDK 如何在程式碼中表示 ATT/GATT 屬性（`ble_att_param_t`）、如何建立 service 表格，
以及如何將 service 組合成範例實際註冊的每條連線（per-link）profile。

以下的實作範例使用真實、現行的
[`trsps`（Transparent Service）](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/components/network/bluetooth/ble-host/ble-service/trsps)
service，以及
[`periph-trsp`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/bluetooth-le/peripheral/periph-trsp) 範例的 profile 組態——
與原始指南中作為參考範例的是同一個 service。

## 1. ATT 與 GATT 簡介 { #1-att-and-gatt-introduction }

Generic Attribute Profile（GATT）定義了一個建構在 Attribute Protocol（ATT）之上的 service 框架。GATT 定義了探索、
讀取、寫入、notify 與 indicate characteristic，以及設定 characteristic 廣播的程序與格式。

### 1.1 Generic Attribute Profile (GATT) { #11-generic-attribute-profile-gatt }

**Profile** 由完成某個使用情境所需的一或多個 **service** 組成。**Service**
由 **characteristic** 或對其他 service 的參照組成。每個 characteristic
包含一個值與選用的 descriptor。Service、characteristic 及其組成部分在 GATT server 上
全都以 **Attribute** 表示（Bluetooth Core Specification，Vol 3，Part
G）。

### 1.2 Attribute Protocol (ATT) { #12-attribute-protocol-att }

一個 Attribute 有四個部分：

- **Attribute Handle**——用來識別特定 attribute 的索引。
- **Attribute Type**——描述 attribute 意義的 UUID。
- **Attribute Value**——由 Attribute Type 所描述的資料。
- **Attribute Permissions**——是否允許讀取／寫入存取。

**Service 定義**——一個 service declaration，加上選用的 Include 與 Characteristic
定義。

**Characteristic 定義**——一個 characteristic declaration（本身即帶有該 characteristic 的 properties）、一個 Characteristic Value declaration，
以及選用的 descriptor
declaration（例如用於 notify/indicate 的 Client Characteristic Configuration）。

本文未涵蓋的其他 declaration 類型（Include、Server Characteristic Configuration、
Characteristic Presentation Format 等）請參閱 Bluetooth Core Specification，Vol 3，Part G。

## 2. 建立自訂 Service { #2-create-a-customized-service }

Profile 由一或多個 service 組成，因此要先建立 service。

### 2.1 設計 Service 階層 { #21-design-the-service-hierarchy }

針對每個 characteristic，決定其 **Properties**——它們決定了 characteristic
的值可以如何使用：

| Property | 位元值（`ble_att_gatt.h`） |
|---|---|
| `GATT_DECLARATIONS_PROPERTIES_BROADCAST` | `0x01` |
| `GATT_DECLARATIONS_PROPERTIES_READ` | `0x02` |
| `GATT_DECLARATIONS_PROPERTIES_WRITE_WITHOUT_RESPONSE` | `0x04` |
| `GATT_DECLARATIONS_PROPERTIES_WRITE` | `0x08` |
| `GATT_DECLARATIONS_PROPERTIES_NOTIFY` | `0x10` |
| `GATT_DECLARATIONS_PROPERTIES_INDICATE` | `0x20` |
| `GATT_DECLARATIONS_PROPERTIES_AUTHENTICATED_SIGNED_WRITES` | `0x40` |
| `GATT_DECLARATIONS_PROPERTIES_EXTENDED_PROPERTIES` | `0x80` |

具有 `NOTIFY` 或 `INDICATE` 的 characteristic 需要一個 Client Characteristic Configuration
Descriptor（CCCD），讓 client 能啟用／停用它。

實作範例——一個具有三個 characteristic 的 service（唯讀、notify+indicate、read+write）：

```
Service
├── Characteristic 1 (Properties: Read)
│   └── Value
├── Characteristic 2 (Properties: Notify, Indicate)
│   ├── Value
│   └── Descriptor: Client Characteristic Configuration
└── Characteristic 3 (Properties: Read, Write)
    └── Value
```

這正是下文真實 `trsps` service 的結構：`UDATR01`（read）、`UDATNI01`
（notify/indicate + CCCD）、`UDATRW01`（read/write）。

將階層轉換成 declaration 表格：

| Declaration | 值 | 權限 |
|---|---|---|
| Service | service UUID | 唯讀 |
| Characteristic 1 | characteristic 1 UUID | 唯讀 |
| Characteristic 1 Value | Properties: Read + characteristic 1 的值 | (Properties) + 無需驗證 |
| Characteristic 2 | characteristic 2 UUID | 唯讀 |
| Characteristic 2 Value | Properties: Notify, Indicate | (Properties) + 無需驗證 |
| Characteristic 2 CCCD | client 設定位元 | Read, Write |
| Characteristic 3 | characteristic 3 UUID | 唯讀 |
| Characteristic 3 Value | Properties: Read, Write + characteristic 3 的值 | (Properties) + 無需驗證 |

Service 與 Characteristic declaration 永遠是唯讀（不需驗證／授權）。
只有在 Characteristic Value declaration 的 Properties 包含 Read **且**裝置為 Peripheral 時，其值才會被設為固定值——
此時收到 Read Request 時會直接回傳該固定值。否則（本 SDK 內附的所有 service 皆是如此）
該值保持為零，實際資料由 service 的回呼函式產生。

### 2.2 `ble_att_param_t` 結構 { #22-the-ble_att_param_t-structure }

SDK 將每個 Attribute——service declaration、characteristic declaration、
characteristic value 或 descriptor——都表示為一個 `ble_att_param_t`
（`components/network/bluetooth/ble-host/ble-cmd-api/include/ble_att_gatt.h`）：

```c
typedef struct ble_att_param_s
{
    void            *p_uuid_type;                                 /**< Attribute type which defined by a UUID, an UUID is used to identify every attribute type. */
    void            *p_uuid_value;                                /**< Attribute Value shall be the 16-bit Bluetooth UUID or 128-bit UUID for the service/ characteristic, known as the service/ characteristic UUID.*/
    uint16_t        att_len;                                      /**< The length of attribute value.*/
    uint8_t         property_value;                               /**< Characteristic properties.*/
    uint8_t         db_permission_format;                         /**< UUID format and characteristic permission.*/
    void            (*att_handler)(ble_evt_att_param_t *p_param); /**< Register callback function. */
} ble_att_param_t;
```

- **`p_uuid_type`**——Attribute Type。對於 Service/Characteristic/CCCD declaration，這是
  SDK 預先定義的 type-UUID 陣列之一（`attr_uuid_type_primary_service`、
  `attr_uuid_type_characteristic`、`attr_uuid_type_client_charc_configuration` 等，定義於
  `ble-service/common/src/ble_service_common.c`）。對於 Characteristic Value declaration，則是
  該 characteristic 自己的 UUID 陣列。
- **`p_uuid_value`**——Attribute Value。對於 Service/Characteristic declaration，這是
  service/characteristic UUID。對於 Characteristic Value declaration，它要嘛是固定值
  （僅在 Properties 包含 Read 且角色為 Peripheral 時有效），要嘛是 `0`——本 SDK 中每個
  Characteristic Value declaration 都使用 `0`，並由回呼函式產生其資料。
- **`att_len`**——attribute value 的長度。
- **`property_value`**——對於 Characteristic Value declaration，這是 Characteristic Properties
  位元遮罩（上方 §2.1 的表格）。對於其他所有 declaration，則是直接編碼該 attribute 的
  讀／寫權限，使用相同的 `GATT_DECLARATIONS_PROPERTIES_READ` /
  `_WRITE` 位元。
- **`db_permission_format`**——UUID 格式加上加密／驗證／授權
  需求：

  | 巨集 | 值 | 意義 |
  |---|---|---|
  | `ATT_TYPE_FORMAT_128UUID` | `0x00` | 128-bit UUID |
  | `ATT_TYPE_FORMAT_16UUID` | `0x01` | 16-bit UUID |
  | `ATT_VALUE_BOND_ENABLE` | `0x02` | 寫入時 bond 該值 |
  | `ATT_PERMISSION_ENC_READ` | `0x04` | 讀取需要加密 |
  | `ATT_PERMISSION_ENC_WRITE` | `0x08` | 寫入需要加密 |
  | `ATT_PERMISSION_AUTHE_READ` | `0x10` | 讀取需要驗證 |
  | `ATT_PERMISSION_AUTHE_WRITE` | `0x20` | 寫入需要驗證 |
  | `ATT_PERMISSION_AUTHO_READ` | `0x40` | 讀取需要授權 |
  | `ATT_PERMISSION_AUTHO_WRITE` | `0x80` | 寫入需要授權 |

- **`att_handler`**——針對 Characteristic Value declaration，在 read/write/notify/indicate 時被呼叫的回呼函式。
  其他所有 declaration 都將其設為 `attr_null_access`（定義於
  `ble_service_common.c` 的空操作函式），因為它們不需要回呼函式。

### 2.3 實作範例：TRSPS Service { #23-worked-example-the-trsps-service }

取自
[`ble_service_trsps.c`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/components/network/bluetooth/ble-host/ble-service/trsps/src/ble_service_trsps.c)
的真實 UUID 與 declaration：

```c
const uint16_t attr_uuid_trsps_primary_service[] =        // 128-bit UUID: 00112233445566778899AABBCCDDEEFF
{
    0xEEFF, 0xCCDD, 0xAABB, 0x8899, 0x6677, 0x4455, 0x2233, 0x0011,
};
const uint16_t attr_uuid_trsps_charc_udatr01[] =           // 101112131415161718191A1B1C1D1E1F
{
    0x1E1F, 0x1C1D, 0x1A1B, 0x1819, 0x1617, 0x1415, 0x1213, 0x1011,
};
const uint16_t attr_uuid_trsps_charc_udatni01[] =          // 303132333435363738393A3B3C3D3E3F
{
    0x3E3F, 0x3C3D, 0x3A3B, 0x3839, 0x3637, 0x3435, 0x3233, 0x3031,
};
const uint16_t attr_uuid_trsps_charc_udatrw01[] =          // 505152535455565758595A5B5C5D5E5F
{
    0x5E5F, 0x5C5D, 0x5A5B, 0x5859, 0x5657, 0x5455, 0x5253, 0x5051,
};
```

**Service declaration：**

```c
const ble_att_param_t att_trsps_primary_service =
{
    (void *)attr_uuid_type_primary_service,
    (void *)attr_uuid_trsps_primary_service,
    sizeof(attr_uuid_trsps_primary_service),
    ( GATT_DECLARATIONS_PROPERTIES_READ ),
    ( ATT_TYPE_FORMAT_16UUID ),
    attr_null_access,
};
```

**Characteristic 1（`UDATR01`，唯讀）——declaration + value：**

```c
const ble_att_param_t att_trsps_characteristic_udatr01 =
{
    (void *)attr_uuid_type_characteristic,
    (void *)attr_uuid_trsps_charc_udatr01,
    sizeof(attr_uuid_trsps_charc_udatr01),
    ( GATT_DECLARATIONS_PROPERTIES_READ ),
    ( ATT_TYPE_FORMAT_16UUID ),
    attr_null_access,
};

const ble_att_param_t att_trsps_udatr01 =
{
    (void *)attr_uuid_trsps_charc_udatr01,
    (void *)0,
    0,
    ( GATT_DECLARATIONS_PROPERTIES_READ ),
    ( 0x00 ),                              // 128-bit UUID, no extra permission bits
    ble_svcs_trsps_handler,                // registered callback function
};
```

**Characteristic 2（`UDATNI01`，notify + indicate）——declaration、value 與 CCCD：**

```c
const ble_att_param_t att_trsps_characteristic_udatni01 =
{
    (void *)attr_uuid_type_characteristic,
    (void *)attr_uuid_trsps_charc_udatni01,
    sizeof(attr_uuid_trsps_charc_udatni01),
    ( GATT_DECLARATIONS_PROPERTIES_READ ),
    ( ATT_TYPE_FORMAT_16UUID ),
    attr_null_access,
};

const ble_att_param_t att_trsps_udatni01 =
{
    (void *)attr_uuid_trsps_charc_udatni01,
    (void *)0,
    0,
    ( GATT_DECLARATIONS_PROPERTIES_NOTIFY | GATT_DECLARATIONS_PROPERTIES_INDICATE ),
    ( 0x00 ),
    ble_svcs_trsps_handler,
};

const ble_att_param_t att_trsps_udatni01_client_charc_configuration =
{
    (void *)attr_uuid_type_client_charc_configuration,
    (void *)0,
    0,
    ( GATT_DECLARATIONS_PROPERTIES_READ | GATT_DECLARATIONS_PROPERTIES_WRITE ),
    ( ATT_TYPE_FORMAT_16UUID ),
    ble_svcs_trsps_handler,
};
```

**Characteristic 3（`UDATRW01`，read + write）——declaration + value：**

```c
const ble_att_param_t att_trsps_characteristic_udatrw01 =
{
    (void *)attr_uuid_type_characteristic,
    (void *)attr_uuid_trsps_charc_udatrw01,
    sizeof(attr_uuid_trsps_charc_udatrw01),
    ( GATT_DECLARATIONS_PROPERTIES_READ ),
    ( ATT_TYPE_FORMAT_16UUID ),
    attr_null_access,
};

const ble_att_param_t att_trsps_udatrw01 =
{
    (void *)attr_uuid_trsps_charc_udatrw01,
    (void *)0,
    0,
    ( GATT_DECLARATIONS_PROPERTIES_READ | GATT_DECLARATIONS_PROPERTIES_WRITE_WITHOUT_RESPONSE
      | GATT_DECLARATIONS_PROPERTIES_WRITE ),
    ( 0x00 ),
    ble_svcs_trsps_handler,
};
```

### 2.4 組合成 Service 表格 { #24-combine-into-a-service-table }

上述 declaration 會依 ATT 資料庫的順序，組合成一個巨集
（`ble_service_trsps.h`）：

```c
#define ATT_TRSPS_SERVICE                                    \
    &att_trsps_primary_service,                              \
    &att_trsps_characteristic_udatr01,                       \
    &att_trsps_udatr01,                                      \
    &att_trsps_characteristic_udatni01,                      \
    &att_trsps_udatni01,                                     \
    &att_trsps_udatni01_client_charc_configuration,          \
    &att_trsps_characteristic_udatrw01,                      \
    &att_trsps_udatrw01
```

### 2.5 實作 Service 的定義與回呼函式 { #25-implement-the-services-definitions-and-callback }

Service 傳送給應用程式的**事件碼**（`ble_service_trsps.h`）：

```c
#define BLESERVICE_TRSPS_UDATR01_READ_EVENT                   0x01
#define BLESERVICE_TRSPS_UDATR01_READ_RSP_EVENT               0x02
#define BLESERVICE_TRSPS_UDATNI01_NOTIFY_EVENT                0x03
#define BLESERVICE_TRSPS_UDATNI01_INDICATE_CONFIRM_EVENT      0x04
#define BLESERVICE_TRSPS_UDATNI01_INDICATE_EVENT              0x05
#define BLESERVICE_TRSPS_UDATNI01_CCCD_READ_EVENT             0x06
#define BLESERVICE_TRSPS_UDATNI01_CCCD_READ_RSP_EVENT         0x07
#define BLESERVICE_TRSPS_UDATNI01_CCCD_WRITE_EVENT            0x08
#define BLESERVICE_TRSPS_UDATNI01_CCCD_WRITE_RSP_EVENT        0x09
#define BLESERVICE_TRSPS_UDATRW01_READ_EVENT                  0x0a
#define BLESERVICE_TRSPS_UDATRW01_READ_RSP_EVENT              0x0b
#define BLESERVICE_TRSPS_UDATRW01_WRITE_EVENT                 0x0c
#define BLESERVICE_TRSPS_UDATRW01_WRITE_RSP_EVENT             0x0d
#define BLESERVICE_TRSPS_UDATRW01_WRITE_WITHOUT_RSP_EVENT     0x0e
```

上述每個 Characteristic Value/CCCD declaration 的 `att_handler` 都指向同一個共用的
回呼函式 `ble_svcs_trsps_handler()`。它在內部會查出該事件屬於哪條已註冊的連線，
接著依 GATT 角色分派：

```c
void ble_svcs_trsps_handler(ble_evt_att_param_t *p_param)
{
    uint8_t index;

    if (ble_svcs_common_info_index_query(p_param->host_id, p_param->gatt_role, MAX_NUM_CONN_TRSPS, trsps_basic_info, &index) != BLE_ERR_OK)
    {
        return;   // host id not registered -> nothing to do
    }

    if (p_param->gatt_role == BLE_GATT_ROLE_CLIENT)
    {
        handle_trsps_client(index, p_param);
    }

    if (p_param->gatt_role == BLE_GATT_ROLE_SERVER)
    {
        handle_trsps_server(index, p_param);
    }
}
```

`handle_trsps_server()` 會將收到的 ATT opcode 與 handle 編號比對 service 自己的
handle 表，然後要嘛自動回應（例如 `UDATR01` 的讀取會透過 `ble_svcs_auto_handle_read_req()` 直接從固定緩衝區回應，
CCCD 的讀取／寫入則由
`ble_svcs_auto_handle_cccd_read_req()`/`ble_svcs_handle_cccd_write_req()` 處理），要嘛發出面向應用程式的
事件——例如對 `UDATRW01` 的寫入會設定 `p_param->event = BLESERVICE_TRSPS_UDATRW01_WRITE_EVENT`，
並轉送給應用程式自己註冊的回呼函式。`handle_trsps_client()` 則針對 Client 角色做對應的處理
（read response、write response、notification、
indication）。

## 3. 建立自訂 Profile { #3-create-a-customized-profile }

Profile 將一或多個 service 組合成一條連線的 attribute 資料庫。以下表格取自
[`periph-trsp`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/bluetooth-le/peripheral/periph-trsp) 的
`ble-app-profile/src/ble_profile_def.c` 與 `include/ble_profile.h`。

### 3.1 將 Service 組合成 Profile 表格 { #31-combine-services-into-a-profile-table }

```c
/** Service Combination #00
 * @note included ATT_GAPS_SERVICE, ATT_GATTS_SERVICE, ATT_DIS_SERVICE, ATT_TRSPS_SERVICE
*/
const ble_att_param_t *const att_service_comb00[] =
{
    &ATT_NULL_INVALID,       //mandatory, don't remove it.
    ATT_GAPS_SERVICE,
    ATT_GATTS_SERVICE,
    ATT_DIS_SERVICE,
    ATT_TRSPS_SERVICE
};
```

`ATT_NULL_INVALID` 是位於 index 0 的必要佔位項目（依 ATT 規格，attribute handle 0 為保留／無效）；
其他每個項目都是某個 service 的 `ATT_..._SERVICE` 組合巨集（§2.4）。

### 3.2 BLE 連線定義表格 { #32-ble-link-definition-table }

每條連線都有一個 Client profile 指標與一個 Server profile 指標（若該連線未使用該角色，
則可為 `0`/NULL）：

```c
const ble_att_role_by_id_t att_db_link[] =
{
    // Link 0
    {
        ((const ble_att_param_t **)0),     // Client Profile
        att_service_comb00,                // Server Profile
    },
};
```

### 3.3 BLE 連線對應表格 { #33-ble-link-mapping-table }

執行時，`att_service_comb00[]` 中的每個 attribute 都會對應到一個執行時期的 handle/資料
槽位（`ble_att_handle_param_t`）——該陣列的大小與其所對應的 profile 表格一致：

```c
ble_att_handle_param_t att_hdl_para_links00[SIZE_ARRAY_ROW(att_service_comb00)]; // Link 0 Server

const ble_att_db_mapping_by_id_t att_db_mapping[] =
{
    // Link 0
    {
        ((ble_att_handle_param_t *)0),     // Client Link Parameter
        att_hdl_para_links00,              // Server Link Parameter
    },
};
```

### 3.4 BLE 連線對應大小表格 { #34-ble-link-mapping-size-table }

```c
const ble_att_db_mapping_by_id_size_t att_db_mapping_size[] =
{
    // Link 0
    {
        0,                                      // Client Link Mapping Size
        SIZE_ARRAY_ROW(att_service_comb00),     // Server Link Mapping Size
    },
};
```

### 3.5 最大連線數 { #35-maximum-number-of-connections }

```c
const uint8_t max_num_conn_host = (SIZE_ARRAY_ROW(att_db_mapping_size));
```

連線數量由 `att_db_mapping_size[]` 中的列數決定——每條連線一列，與
`att_db_link[]`/`att_db_mapping[]` 相符。`periph-trsp` 定義了一條連線
（`CONFIG_BLE_SUPPORT_NUM_CONN_MAX=1`，於編譯時對應到 `BLE_SUPPORT_NUM_CONN_MAX`）。

### 3.6 BLE Host 連線資訊 { #36-ble-host-connection-link-information }

```c
uint8_t *param_rsv_host[SIZE_ARRAY_ROW(att_db_mapping_size)][(REF_SIZE_LE_HOST_PARA >> 2)];
```

供 host 層使用的保留工作記憶體，依每條連線決定大小。應用程式自己的每條連線狀態與此分開——
請參閱下方的 `ble_info_link0_t`/`ble_app_link_info[]`。

### 3.7 定義每個 Service 的連線數量 { #37-define-the-number-of-connection-links-for-each-service }

每個支援多個同時實例的 service 都需要自己的連線數量定義，
供該 service 內部的每條連線管理陣列參照
（`ble_profile.h`）：

```c
#define MAX_NUM_CONN_GAPS      1
#define MAX_NUM_CONN_GATTS     1
#define MAX_NUM_CONN_DIS       1
#define MAX_NUM_CONN_TRSPS     1
```

### 3.8 實作 Profile 的應用程式資料與回呼函式 { #38-implement-the-profiles-application-data-and-callback }

應用程式自己的每條連線 attribute 資訊結構，會將該連線上每個 service 的資訊結構集合在一起：

```c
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
```

`ble_profile_app.c` 會為每條連線建立此結構的實例，並在初始化期間將每個 service 註冊到它之上：

```c
ble_info_link0_t   ble_info_link0;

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

範例自己的事件處理函式（`periph-trsp/src/main.c`）接著會呼叫每個 service 的 `_init()`
（例如 `ble_svcs_trsps_init(host_id, BLE_GATT_ROLE_SERVER, &p_profile_info->svcs_info_trsps,
ble_svcs_trsps_evt_handler)`），並實作 `ble_svcs_trsps_evt_handler()` 以回應
§2.5 中的事件碼——這就是新的 service/profile 在上述一切之上最終需要的「自訂函式」。
