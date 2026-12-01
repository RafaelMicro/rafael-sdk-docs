# RT58x RF Sub-G 使用指南 { #rt58x-rf-sub-g-user-guide }

## 目錄 { #table-of-contents }

- [1. 簡介](#1-introduction)
- [2. API](#2-apis)
  - [2.1 範例初始化](#21-sample-initialization)
  - [2.2 RF 控制 API](#22-rf-control-apis)
    - [2.2.1 註冊中斷事件初始化](#221-register-interrupt-event-initialization)
    - [2.2.2 MAC PIB 屬性初始化](#222-mac-pib-attributes-initialization)
    - [2.2.3 PHY PIB 屬性初始化](#223-phy-pib-attributes-initialization)
    - [2.2.4 自動傳送 Acknowledgment 初始化](#224-automatic-transmitting-of-acknowledgment-initialization)
    - [2.2.5 位址過濾器初始化](#225-address-filter-initialization)
    - [2.2.6 Frame Pending 旗標初始化](#226-frame-pending-flag-initialization)
    - [2.2.7 自動狀態轉換初始化](#227-automatic-transferring-of-state-initialization)
    - [2.2.8 頻率初始化](#228-frequency-initialization)
    - [2.2.9 RX 設定初始化](#229-rx-configuration-initialization)
    - [2.2.10 TX 設定初始化](#2210-tx-configuration-initialization)
    - [2.2.11 傳送 Frame 函式](#2211-send-frame-function)
  - [2.3 15p4 模式的資料產生](#23-data-generation-for-15p4-mode)
  - [2.4 MAC 模式的 Frame 產生](#24-frame-generation-for-mac-mode)
- [3. 設定程序](#3-setup-procedure)
  - [3.1 主要流程](#31-main-flow)
  - [3.2 rfb_sample_init 中的初始化流程](#32-initialization-flow-in-rfb_sample_init)
- [4. 範例程式碼](#4-example-code)
  - [4.1 共通設定](#41-common-setting)
  - [4.2 主函式](#42-main-function)
  - [4.3 rfb_sample_init](#43-rfb_sample_init)
  - [4.4 rfb_sample_entry](#44-rfb_sample_entry)
  - [4.5 Rfb_MacFrameGen](#45-rfb_macframegen)
- [修訂記錄](#revision-history)
- [附錄：對應至目前的 SDK](#appendix-mapping-to-the-current-sdk)

---

## 1. 簡介 { #1-introduction }

本文件說明如何使用 Rafael RF（含或不含 MAC 層）進行傳送與接收。使用者可透過所提供的 API 設定 RF 參數，並依照後續章節所定義的一系列基本操作（primitive）執行傳送或接收。

SubG_TRX 專案提供兩種模式：**15p4 模式**（純 802.15.4 RF）與
**MAC 模式**（802.15.4 MAC 層 + RF）。

---

## 2. API { #2-apis }

本節提供 API 的概覽。

### 2.1 範例初始化 { #21-sample-initialization }

範例初始化函式。

```c
void rfb_sample_init(uint8_t RfbPciTestCase);
```

**參數**

| 名稱 | 類型 | 說明 |
|---|---|---|
| `RfbPciTestCase` | 整數 | 1：TX 情境（`RFB_PCI_BURST_TX_TEST`）<br>2：Sleeping TX 情境（`RFB_PCI_SLEEP_TX_TEST`）<br>3：RX 情境（`RFB_PCI_RX_TEST`） |

### 2.2 RF 控制 API { #22-rf-control-apis }

對於 SubG 裝置，RF 控制 API 如下所示。為了便於簡單示範，下方僅詳細說明其中部分 API。若要了解更多，您也可以在標頭檔 `rfb.h` 中 `rfb_subg_ctrl_t` 的定義裡找到所有這些 API 的說明。

```c
rfb_subg_ctrl_t const rfb_ctrl =
{
    rfb_port_subg_init,
    rfb_port_modem_set,
    rfb_port_frequency_set,
    rfb_port_subg_is_channel_free,
    rfb_port_subg_rx_config_set,
    rfb_port_subg_tx_config_set,
    rfb_port_data_send,
    rfb_port_sleep_set,
    rfb_port_idle_set,
    rfb_port_rx_start,
    rfb_port_tx_continuous_wave_set,
    rfb_port_rssi_read,
    rfb_port_version_get,
    rfb_port_15p4_address_filter_set,
    rfb_port_15p4_mac_pib_set,
    rfb_port_15p4_phy_pib_set,
    rfb_port_15p4_auto_ack_set,
    rfb_port_15p4_pending_bit_set,
    rfb_port_auto_state_set,
    rfb_port_15p4_src_addr_match_ctrl,
    rfb_port_15p4_short_addr_ctrl,
    rfb_port_15p4_extend_addr_ctrl,
    rfb_port_key_set,
    rfb_port_csl_receiver_ctrl,
    rfb_port_csl_accuracy_get,
    rfb_port_csl_uncertainty_get,
    rfb_port_csl_sample_time_update,
    rfb_port_rtc_time_read,
    rfb_port_ack_packet_read,
    rfb_port_rx_rtc_time_get,
    rfb_port_current_channel_get,
    rfb_port_frame_counter_get,
};
```

> **注意：** 15p4 模式可略過 2.2.2 至 2.2.7 節。

#### 2.2.1 註冊中斷事件初始化 { #221-register-interrupt-event-initialization }

下列 API 用於初始化並註冊中斷事件。

```c
RFB_EVENT_STATUS rfb_port_subg_init(rfb_interrupt_event_t *_rfb_interrupt_event,
                                    rfb_keying_type_t      keying_mode,
                                    uint8_t                band_type);
```

`rfb_interrupt_event_t` 的定義：

```c
typedef struct rfb_interrupt_event_s
{
    void (*rx_done)(uint16_t packet_length, uint8_t *rx_data_address,
                    uint8_t crc_status, uint8_t rssi, uint8_t snr);
    void (*tx_done)(uint8_t tx_status);
    void (*rx_timeout)(void);
} rfb_interrupt_event_t;
```

**參數**

| 名稱 | 說明 |
|---|---|
| `rx_done` | RX 完成時的中斷事件 |
| `tx_done` | TX 完成時的中斷事件 |
| `rx_timeout` | 裝置未在預期時間內收到封包時的中斷事件 |

`rfb_keying_type_t` 的定義：

```c
typedef enum
{
    RFB_KEYING_FSK   = 1,   /* For SubG data rate = 50~300 kbps         */
    RFB_KEYING_OQPSK = 2,   /* For SubG data rate = 6.25, 12.5, 25 kbps */
} rfb_keying_type_t;
```

`keying_mode = RFB_KEYING_FSK` 時的 band type 定義：

```c
typedef enum
{
    BAND_SUBG_915M = 0,
    BAND_2P4G      = 1,
    BAND_SUBG_868M = 2,
    BAND_SUBG_433M = 3,
    BAND_SUBG_315M = 4
} band_type_t;
```

`keying_mode = RFB_KEYING_OQPSK` 時的 band type 定義：

```c
typedef enum
{
    BAND_OQPSK_SUBG_915M = 0,
    BAND_OQPSK_SUBG_868M = 1,
    BAND_OQPSK_SUBG_433M = 2,
    BAND_OQPSK_SUBG_315M = 3
} oqpsk_band_type_t;
```

#### 2.2.2 MAC PIB 屬性初始化 { #222-mac-pib-attributes-initialization }

下列 API 用於設定 MAC PIB 屬性。

```c
RFB_EVENT_STATUS rfb_port_15p4_mac_pib_set(uint32_t a_unit_backoff_period,
                                           uint32_t mac_ack_wait_duration,
                                           uint8_t  mac_max_BE,
                                           uint8_t  mac_max_CSMA_backoffs,
                                           uint32_t mac_max_frame_total_wait_time,
                                           uint8_t  mac_max_frame_retries,
                                           uint8_t  mac_min_BE);
```

**參數**

| 名稱 | 類型 | 說明 |
|---|---|---|
| `a_unit_backoff_period` | 整數 | 構成 CSMA-CA 演算法所使用之基本時間週期的時間，單位為 us。 |
| `mac_ack_wait_duration` | 整數 | 在傳送資料 frame 之後，等待 acknowledgment frame 到達的最長時間，單位為 us。 |
| `mac_max_BE` | 整數 | CSMA-CA 演算法中 back off exponent（BE）的最大值。 |
| `mac_max_CSMA_backoffs` | 整數 | CSMA-CA 演算法在宣告 channel 存取失敗之前，最多嘗試 back off 的次數。 |
| `mac_max_frame_total_wait_time` | 整數 | 等待作為 data request frame 之回應的 frame 的最長時間，單位為 us。 |
| `mac_max_frame_retries` | 整數 | 傳送失敗後允許的最大重試次數。 |
| `mac_min_BE` | 整數 | CSMA-CA 演算法中 back off exponent（BE）的最小值。 |

#### 2.2.3 PHY PIB 屬性初始化 { #223-phy-pib-attributes-initialization }

下列 API 用於設定 PHY PIB 屬性。

```c
RFB_EVENT_STATUS rfb_port_15p4_phy_pib_set(uint16_t a_turnaround_time,
                                           uint8_t  phy_cca_mode,
                                           uint8_t  phy_cca_threshold,
                                           uint16_t phy_cca_duration);
```

**參數**

| 名稱 | 類型 | 說明 |
|---|---|---|
| `a_turnaround_time` | 整數 | RX 轉 TX 或 TX 轉 RX 的切換時間，單位為 us。 |
| `phy_cca_mode` | 整數 | 0：能量高於門檻值<br>1：僅載波偵測（Carrier sense）<br>2：載波偵測與能量高於門檻值，邏輯運算子為 AND<br>3：載波偵測與能量高於門檻值，邏輯運算子為 OR |
| `phy_cca_threshold` | 整數 | CCA 的接收功率門檻值 |
| `phy_cca_duration` | 整數 | CCA 的持續時間，單位為 us。 |

#### 2.2.4 自動傳送 Acknowledgment 初始化 { #224-automatic-transmitting-of-acknowledgment-initialization }

下列 API 用於啟用／停用 acknowledgment frame 的自動傳送。

```c
RFB_EVENT_STATUS rfb_port_15p4_auto_ack_set(uint8_t auto_ack_enable);
```

**參數**

| 名稱 | 類型 | 說明 |
|---|---|---|
| `auto_ack_enable` | 整數 | True：啟用 ack frame 自動傳送<br>False：停用 ack frame 自動傳送 |

#### 2.2.5 位址過濾器初始化 { #225-address-filter-initialization }

下列 API 用於設定位址過濾器。

```c
RFB_EVENT_STATUS rfb_port_15p4_address_filter_set(uint8_t  mac_promiscuous_mode,
                                                  uint16_t short_source_address,
                                                  uint32_t long_source_address_0,
                                                  uint32_t long_source_address_1,
                                                  uint16_t pan_id,
                                                  uint8_t  is_coordinator);
```

**參數**

| 名稱 | 類型 | 說明 |
|---|---|---|
| `mac_promiscuous_mode` | 整數 | True：啟用 promiscuous 模式<br>False：停用 promiscuous 模式 |
| `short_source_address` | 整數 | 16 位元 short 位址 |
| `long_source_address_0` | 整數 | 64 位元 extended 位址的前 32 位元 |
| `long_source_address_1` | 整數 | 64 位元 extended 位址的後 32 位元 |
| `pan_id` | 整數 | 16 位元 PAN ID |
| `is_coordinator` | 整數 | 裝置是否為 coordinator [0: false, 1: true] |

#### 2.2.6 Frame Pending 旗標初始化 { #226-frame-pending-flag-initialization }

下列 API 用於設定 frame pending 位元。

```c
RFB_EVENT_STATUS rfb_port_15p4_pending_bit_set(uint8_t pending_bit_enable);
```

**參數**

| 名稱 | 類型 | 說明 |
|---|---|---|
| `pending_bit_enable` | 整數 | Frame pending 位元旗標 [0: false, 1: true] |

#### 2.2.7 自動狀態轉換初始化 { #227-automatic-transferring-of-state-initialization }

下列 API 用於啟用／停用 RFB 閒置時的自動狀態轉換。

```c
RFB_EVENT_STATUS rfb_port_auto_state_set(bool rxOnWhenIdle);
```

**參數**

| 名稱 | 類型 | 說明 |
|---|---|---|
| `rxOnWhenIdle` | bool | RFB 閒置時是否自動轉換至 RX 狀態 [0: false, 1: true] |

#### 2.2.8 頻率初始化 { #228-frequency-initialization }

下列 API 用於設定頻率。

```c
RFB_EVENT_STATUS rfb_port_frequency_set(uint32_t rf_frequency);
```

**參數**

| 名稱 | 類型 | 說明 |
|---|---|---|
| `rf_frequency` | 整數 | 無線電頻率，單位為 kHz。 |

#### 2.2.9 RX 設定初始化 { #229-rx-configuration-initialization }

下列 API 用於設定 RX 組態。

```c
RFB_EVENT_STATUS rfb_port_subg_rx_config_set(uint8_t         data_rate,
                                             uint16_t        preamble_len,
                                             fsk_mod_t       mod_idx,
                                             crc_type_t      crc_type,
                                             whiten_enable_t whiten_enable,
                                             uint32_t        rx_timeout,
                                             bool            rx_continuous,
                                             uint8_t         filter_type);
```

**參數**

| 名稱 | 類型 | 說明 |
|---|---|---|
| `data_rate` | 整數 | Data rate（單位：K = kbps）<br>FSK — 3: `FSK_200K`, 4: `FSK_100K`, 5: `FSK_50K`, 6: `FSK_300K`, 7: `FSK_150K`<br>OQPSK — 3: `OQPSK_25K`, 4: `OQPSK_12P5K`, 5: `OQPSK_6P25K` |
| `preamble_len` | 整數 | Preamble 長度，單位為位元組。 |
| `mod_idx` | 整數 | 調變指數 [0: 調變指數 = 0.5, 1: 調變指數 = 1] |
| `crc_type` | 整數 | CRC 類型 [0: 16 位元 CRC, 1: 32 位元 CRC] |
| `whiten_enable` | 整數 | Whitening 旗標 [0: 停用 whitening, 1: 啟用 whitening] |
| `rx_timeout` | 整數 | RX 逾時時間，單位為微秒。 |
| `rx_continuous` | 整數 | 1：連續模式<br>0：RX 在接收一次或逾時後關閉 |
| `filter_type` | 整數 | FSK 濾波器類型 [0: FSK, 1: GFSK] |

#### 2.2.10 TX 設定初始化 { #2210-tx-configuration-initialization }

下列 API 用於設定 TX 組態。

```c
RFB_EVENT_STATUS rfb_port_subg_tx_config_set(tx_power_level_t tx_power,
                                             uint8_t          data_rate,
                                             uint16_t         preamble_len,
                                             fsk_mod_t        mod_idx,
                                             crc_type_t       crc_type,
                                             whiten_enable_t  whiten_enable,
                                             uint8_t          filter_type);
```

**參數**

| 名稱 | 類型 | 說明 |
|---|---|---|
| `tx_power` | 整數 | TX 功率模式 [0: 20 dBm, 1: 14 dBm, 2: 0 dBm] |
| `data_rate` | 整數 | Data rate（單位：K = kbps）<br>FSK — 3: `FSK_200K`, 4: `FSK_100K`, 5: `FSK_50K`, 6: `FSK_300K`, 7: `FSK_150K`<br>OQPSK — 3: `OQPSK_25K`, 4: `OQPSK_12P5K`, 5: `OQPSK_6P25K` |
| `preamble_len` | 整數 | Preamble 長度，單位為位元組。 |
| `mod_idx` | 整數 | 調變指數 [0: 調變指數 = 0.5, 1: 調變指數 = 1] |
| `crc_type` | 整數 | CRC 類型 [0: 16 位元 CRC, 1: 32 位元 CRC] |
| `whiten_enable` | 整數 | Whitening 旗標 [0: 停用 whitening, 1: 啟用 whitening] |
| `filter_type` | 整數 | FSK 濾波器類型 [0: FSK, 1: GFSK] |

#### 2.2.11 傳送 Frame 函式 { #2211-send-frame-function }

下列 API 用於傳送資料 frame。

```c
RFB_WRITE_TXQ_STATUS rfb_port_data_send(uint8_t  *tx_data_address,
                                        uint16_t  packet_length,
                                        uint8_t   InitialCwAckRequest,
                                        uint8_t   Dsn);
```

**參數**

| 名稱 | 類型 | 說明 |
|---|---|---|
| `tx_data_address` | 指標 | 資料位址 |
| `packet_length` | 整數 | 封包長度 |
| `InitialCwAckRequest` | 整數 | TX 控制參數（15p4 模式請設為 0；MAC 模式則在 `mac_data_gen` 中產生） |
| `Dsn` | 整數 | Data sequence number（15p4 模式請設為 0） |

### 2.3 15p4 模式的資料產生 { #23-data-generation-for-15p4-mode }

以下為資料產生函式的範例。

```c
void data_gen(uint8_t *pbuf, uint16_t len);
```

**參數**

| 名稱 | 類型 | 說明 |
|---|---|---|
| `pbuf` | 指標 | 儲存資料的位址 |
| `len` | 整數 | 資料長度 |

### 2.4 MAC 模式的 Frame 產生 { #24-frame-generation-for-mac-mode }

以下為 frame 產生函式的範例。

```c
void Rfb_MacFrameGen(MacBuffer_t *pbuf,
                     uint8_t     *InitialCwAckRequest,
                     uint8_t      Dsn,
                     uint16_t     MacDataLength);
```

**參數**

| 名稱 | 類型 | 說明 |
|---|---|---|
| `pbuf` | 指標 | 儲存資料的位址 |
| `InitialCwAckRequest` | 指標 | TX 控制參數位址 |
| `Dsn` | 整數 | Data sequence number |
| `MacDataLength` | 整數 | MAC 層 payload 長度 |

> **注意：** 在此函式中，使用者需要設定 MAC header 之 frame control 欄位中的參數。
> 範例程式碼可參閱第 4 節。

---

## 3. 設定程序 { #3-setup-procedure }

### 3.1 主要流程 { #31-main-flow }

```mermaid
flowchart TD
    A[rfb_sample_init] --> B(( ))
    B --> C[rfb_sample_entry]
    C --> D(( ))
    D --> B
```

### 3.2 rfb_sample_init 中的初始化流程 { #32-initialization-flow-in-rfb_sample_init }

虛線群組內的步驟**僅在 MAC 模式下執行**。

```mermaid
flowchart TD
    A[rfb_port_subg_init] --> B
    subgraph MAC["only for MAC mode"]
        direction TB
        B[rfb_port_15p4_mac_pib_set] --> C[rfb_port_15p4_phy_pib_set]
        C --> D[rfb_port_15p4_auto_ack_set]
        D --> E[rfb_port_15p4_address_filter_set]
        E --> F[rfb_port_15p4_pending_bit_set]
    end
    F --> G["rfb_tx_init() / rfb_rx_init()"]
    G --> H{ }
    H -- "15p4 mode" --> I[rfb_port_rx_start]
    H -- "MAC mode" --> J["rfb_port_auto_state_set<br/>(only for MAC mode)"]
```

---

## 4. 範例程式碼 { #4-example-code }

本節的範例程式碼可在專案的下列路徑中找到：
`Project\Application\SubG_Demo\SubG_TRX`。

> 在本 SDK 中，對應的範例位於
> [`examples/sub-g/subg-trx/`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/sub-g/subg-trx) — API 的差異請參閱
> [附錄](#appendix-mapping-to-the-current-sdk)。

### 4.1 共通設定 { #41-common-setting }

以下是使用者通常需要修改的部分設定程式碼。這些部分在原始文件 4.2 至 4.5 節的範例程式碼中也以藍色標示。

#### 4.1.1 Case 設定 { #411-case-setting }

```c
/* Set RFB test case
   1. RFB_PCI_BURST_TX_TEST: Tester sends a certain number of packets
   2. RFB_PCI_SLEEP_TX_TEST: Tester sends a certain number of packets and
                             sleeps between each tx
   3. RFB_PCI_RX_TEST:       Tester receives and verifies packets
*/
rfb_pci_test_case = RFB_PCI_RX_TEST;
```

#### 4.1.2 模式設定 { #412-mode-setting }

使用者應將 `SUBG_MAC` 設為 true 以使用 MAC 模式，設為 false 則使用 15p4 模式。

```c
#define SUBG_MAC (false)
```

#### 4.1.3 位址過濾器設定 { #413-address-filter-setting }

本節的設定應與 4.1.4 節的目的端（destination）部分相同。

```c
/* Address Filter Set */
uint16_t short_addr  = 0x1234;
uint32_t long_addr_0 = 0x11223333;
uint32_t long_addr_1 = 0x55667788;
uint16_t pan_id      = 0x1AAA;
```

#### 4.1.4 定址欄位設定 { #414-addressing-field-setting }

本節僅對 `RFB_PCI_BURST_TX_TEST` 情境有效。

```c
MacHdr.destPanid            = 0x1AAA;
MacHdr.destAddr.mode        = SHORT_ADDR; //LONG_ADDR;
MacHdr.destAddr.shortAddr   = 0x1234;
MacHdr.destAddr.longAddr[0] = 0x11223333;
MacHdr.destAddr.longAddr[1] = 0x55667788;
.
.
.
MacHdr.srcPanid             = 0x1aaa;
MacHdr.srcAddr.mode         = SHORT_ADDR; //LONG_ADDR;
MacHdr.srcAddr.shortAddr    = 0x1111;
MacHdr.srcAddr.longAddr[0]  = 0x00000001;
MacHdr.srcAddr.longAddr[1]  = 0xacde4800;
```

#### 4.1.5 傳送組態 { #415-transmitting-configuration }

```c
g_rfb_ctrl->tx_config_set(TX_POWER_20dBm, FSK_100K, 8, MOD_1,
                          CRC_16, WHITEN_DISABLE, GFSK);
.
.
.
g_rfb_ctrl->frequency_set(g_100k_freq_support[0]);
```

#### 4.1.6 接收組態 { #416-receiving-configuration }

```c
g_rfb_ctrl->rx_config_set(FSK_100K, 8, MOD_1, CRC_16,
                          WHITEN_DISABLE, 0, rx_continuous, GFSK);
.
.
.
g_rfb_ctrl->frequency_set(g_100k_freq_support[0]);
```

### 4.2 主函式 { #42-main-function }

```c
int32_t main(void)
{
    RFB_PCI_TEST_CASE rfb_pci_test_case;

    /* RF system priority set */
    set_priotity();

    /* Init debug pin */
    init_default_pin_mux();

    dma_init();

    /* init debug uart port for printf */
#if (PRINTF_ENABLE == 1)
    util_uart_0_init();
#endif

#if (MODULE_ENABLE(SUPPORT_DEBUG_CONSOLE_CLI))
    extern int cli_console_init(void);
    extern int cli_console_proc(void);
    cli_console_init();

#if (SUBG_TEST_PLAN_BER)
    while (!g_start_flag)
    {
        cli_console_proc();
    }
#endif
#endif

    /* Set RFB test case
       1. RFB_PCI_BURST_TX_TEST: Tester sends a certain number of packets
       2. RFB_PCI_SLEEP_TX_TEST: Tester sends a certain number of packets and
                                 sleeps between each tx
       3. RFB_PCI_RX_TEST:       Tester receives and verifies packets
    */
    rfb_pci_test_case = RFB_PCI_RX_TEST;
    printf("Test Case:%X\n", rfb_pci_test_case);

    /* Init RFB */
    rfb_sample_init(rfb_pci_test_case);

    while (1)
    {
        rfb_sample_entry(rfb_pci_test_case);
#if (MODULE_ENABLE(SUPPORT_DEBUG_CONSOLE_CLI))
        cli_console_proc();
#endif
    }
}
```

### 4.3 rfb_sample_init { #43-rfb_sample_init }

```c
void rfb_sample_init(uint8_t RfbPciTestCase)
{
    uint32_t FwVer;
#if (SUBG_MAC)
    /* MAC PIB Parameters */
    uint32_t a_unit_backoff_period         = A_UNIT_BACKOFF_PERIOD;
    uint32_t mac_ack_wait_duration         = MAC_ACK_WAIT_DURATION;
    uint8_t  mac_max_BE                    = MAC_MAX_BE;
    uint8_t  mac_max_CSMA_backoffs         = MAC_MAX_CSMACA_BACKOFFS;
    uint32_t mac_max_frame_total_wait_time = MAC_MAX_FRAME_TOTAL_WAIT_TIME;
    uint8_t  mac_max_frame_retries         = MAC_MAX_FRAME_RETRIES;
    uint8_t  mac_min_BE                    = MAC_MIN_BE;

    /* PHY PIB Parameters */
    uint16_t a_turnaround_time = A_TURNAROUND_TIMR;
    uint8_t  phy_cca_mode      = ENERGY_DETECTION_OR_CHARRIER_SENSING;
    uint8_t  phy_cca_threshold = 80;
    uint16_t phy_cca_duration  = A_TURNAROUND_TIMR;

    /* AUTO ACK Enable Flag */
    uint8_t auto_ack_enable = true;

    /* Frame Pending Bit */
    uint8_t frame_pending_bit = true;

    /* Address Filter Set */
    uint16_t short_addr           = 0x1234;
    uint32_t long_addr_0          = 0x11223333;
    uint32_t long_addr_1          = 0x55667788;
    uint16_t pan_id               = 0x1AAA;
    uint8_t  is_coordinator       = true;
    uint8_t  mac_promiscuous_mode = false;
#endif

    /* Register rfb interrupt event */
    struct_rfb_interrupt_event.tx_done    = rfb_tx_done;
    struct_rfb_interrupt_event.rx_done    = rfb_rx_done;
    struct_rfb_interrupt_event.rx_timeout = rfb_rx_timeout;

    /* Init rfb */
    g_rfb_ctrl = rfb_subg_init();
#if (SUBG_TEST_PLAN_BER)
    if (g_data_rate >= 50000)
    {
        g_rfb_ctrl->init(&struct_rfb_interrupt_event, RFB_KEYING_FSK,
                         g_band_type);
    }
    else
    {
        g_rfb_ctrl->init(&struct_rfb_interrupt_event, RFB_KEYING_OQPSK,
                         g_band_type);
    }
#else
    g_rfb_ctrl->init(&struct_rfb_interrupt_event, RFB_KEYING_FSK,
                     BAND_SUBG_915M);
#endif

#if (SUBG_MAC)
    g_rfb_ctrl->mac_pib_set(a_unit_backoff_period, mac_ack_wait_duration,
                            mac_max_BE, mac_max_CSMA_backoffs,
                            mac_max_frame_total_wait_time,
                            mac_max_frame_retries, mac_min_BE);

    g_rfb_ctrl->phy_pib_set(a_turnaround_time, phy_cca_mode,
                            phy_cca_threshold, phy_cca_duration);

    g_rfb_ctrl->auto_ack_set(auto_ack_enable);

    g_rfb_ctrl->address_filter_set(mac_promiscuous_mode, short_addr,
                                   long_addr_0, long_addr_1, pan_id,
                                   is_coordinator);

    g_rfb_ctrl->frame_pending_set(frame_pending_bit);
#endif

    /* Init test counters */
    g_crc_success_count = 0;
    g_crc_fail_count    = 0;
    g_rx_total_count    = 0;
    g_tx_total_count    = 0;

#if (SUBG_TEST_PLAN_BER)
    g_tx_count_target = (g_pkt_number * 1000) + 1;
#else
    g_tx_count_target = 1000;
#endif

    data_gen(&g_prbs9_buf[0], FSK_RX_LENGTH);

    /* Set test parameters */
    switch (RfbPciTestCase)
    {
    case RFB_PCI_BURST_TX_TEST:
    case RFB_PCI_SLEEP_TX_TEST:
        rfb_tx_init();
        break;
    case RFB_PCI_RX_TEST:
        rfb_rx_init(0, true);
        /* Enable RF Rx */
#if (SUBG_MAC)
        g_rfb_ctrl->auto_state_set(true);
#else
        g_rfb_ctrl->rx_start();
#endif
        break;
    }
    FwVer = g_rfb_ctrl->fw_version_get();
    printf("RFB Firmware version: %d\n", FwVer);
}
```

#### 4.3.1 rfb_tx_init { #431-rfb_tx_init }

```c
void rfb_tx_init(void)
{
    /* Set RF State to Idle */
    g_rfb_ctrl->idle_set();

    /* Set TX config */
#if (SUBG_TEST_PLAN_BER)
    switch (g_data_rate)
    {
    case 6250:
        g_rfb_ctrl->tx_config_set(TX_POWER_20dBm, OQPSK_6P25K, 8, MOD_UNDEF,
                                  CRC_16, WHITEN_DISABLE, OQPSK);
        break;
    case 12500:
        g_rfb_ctrl->tx_config_set(TX_POWER_20dBm, OQPSK_12P5K, 8, MOD_UNDEF,
                                  CRC_16, WHITEN_DISABLE, OQPSK);
        break;
    case 25000:
        g_rfb_ctrl->tx_config_set(TX_POWER_20dBm, OQPSK_25K, 8, MOD_UNDEF,
                                  CRC_16, WHITEN_DISABLE, OQPSK);
        break;
    case 50000:
        g_rfb_ctrl->tx_config_set(TX_POWER_20dBm, FSK_50K, 8, MOD_1, CRC_16,
                                  WHITEN_DISABLE, GFSK);
        break;
    case 100000:
        g_rfb_ctrl->tx_config_set(TX_POWER_20dBm, FSK_100K, 8, MOD_1, CRC_16,
                                  WHITEN_DISABLE, GFSK);
        break;
    case 150000:
        g_rfb_ctrl->tx_config_set(TX_POWER_20dBm, FSK_150K, 8, MOD_1, CRC_16,
                                  WHITEN_DISABLE, GFSK);
        break;
    case 200000:
        g_rfb_ctrl->tx_config_set(TX_POWER_20dBm, FSK_200K, 8, MOD_1, CRC_16,
                                  WHITEN_DISABLE, GFSK);
        break;
    case 300000:
        g_rfb_ctrl->tx_config_set(TX_POWER_20dBm, FSK_300K, 8, MOD_1, CRC_16,
                                  WHITEN_DISABLE, GFSK);
        break;
    default:
        g_rfb_ctrl->tx_config_set(TX_POWER_20dBm, FSK_100K, 8, MOD_1, CRC_16,
                                  WHITEN_DISABLE, GFSK);
        break;
    }
#else
    g_rfb_ctrl->tx_config_set(TX_POWER_20dBm, FSK_100K, 8, MOD_1, CRC_16,
                              WHITEN_DISABLE, GFSK);
#endif

    /*
     * Set channel frequency:
     * For band is subg, unit is kHz
     * For band is 2.4g, unit is mHz
     */
#if (SUBG_TEST_PLAN_BER)
    g_rfb_ctrl->frequency_set(g_frequency);
#else
    g_rfb_ctrl->frequency_set(g_100k_freq_support[0]);
#endif

    g_tx_len = PHY_MIN_LENGTH;
}
```

#### 4.3.2 rfb_rx_init { #432-rfb_rx_init }

```c
void rfb_rx_init(uint32_t rx_timeout_timer, bool rx_continuous)
{
    /* Set RF State to Idle */
    g_rfb_ctrl->idle_set();

    /* Set RX config */
    if (rx_continuous == true)
    {
#if (SUBG_TEST_PLAN_BER)
        switch (g_data_rate)
        {
        case 6250:
            g_rfb_ctrl->rx_config_set(OQPSK_6P25K, 8, MOD_UNDEF, CRC_16,
                                      WHITEN_DISABLE, 0, rx_continuous,
                                      OQPSK);
            break;
        case 12500:
            g_rfb_ctrl->rx_config_set(OQPSK_12P5K, 8, MOD_UNDEF, CRC_16,
                                      WHITEN_DISABLE, 0, rx_continuous,
                                      OQPSK);
            break;
        case 25000:
            g_rfb_ctrl->rx_config_set(OQPSK_25K, 8, MOD_UNDEF, CRC_16,
                                      WHITEN_DISABLE, 0, rx_continuous,
                                      OQPSK);
            break;
        case 50000:
            g_rfb_ctrl->rx_config_set(FSK_50K, 8, MOD_1, CRC_16,
                                      WHITEN_DISABLE, 0, rx_continuous,
                                      GFSK);
            break;
        case 100000:
            g_rfb_ctrl->rx_config_set(FSK_100K, 8, MOD_1, CRC_16,
                                      WHITEN_DISABLE, 0, rx_continuous,
                                      GFSK);
            break;
        case 150000:
            g_rfb_ctrl->rx_config_set(FSK_150K, 8, MOD_1, CRC_16,
                                      WHITEN_DISABLE, 0, rx_continuous,
                                      GFSK);
            break;
        case 200000:
            g_rfb_ctrl->rx_config_set(FSK_200K, 8, MOD_1, CRC_16,
                                      WHITEN_DISABLE, 0, rx_continuous,
                                      GFSK);
            break;
        case 300000:
            g_rfb_ctrl->rx_config_set(FSK_300K, 8, MOD_1, CRC_16,
                                      WHITEN_DISABLE, 0, rx_continuous,
                                      GFSK);
            break;
        default:
            g_rfb_ctrl->tx_config_set(TX_POWER_20dBm, FSK_100K, 8, MOD_1,
                                      CRC_16, WHITEN_DISABLE, GFSK);
            break;
        }
#else
        g_rfb_ctrl->rx_config_set(FSK_100K, 8, MOD_1, CRC_16, WHITEN_DISABLE,
                                  0, rx_continuous, GFSK);
#endif
    }
    else
    {
        g_rfb_ctrl->rx_config_set(FSK_100K, 8, MOD_1, CRC_16, WHITEN_DISABLE,
                                  rx_timeout_timer, rx_continuous, GFSK);
    }

    /* Set channel frequency */
#if (SUBG_TEST_PLAN_BER)
    g_rfb_ctrl->frequency_set(g_frequency);
#else
    g_rfb_ctrl->frequency_set(g_100k_freq_support[0]);
#endif
}
```

### 4.4 rfb_sample_entry { #44-rfb_sample_entry }

```c
void rfb_sample_entry(uint8_t rfb_pci_test_case)
{
#if (SUBG_MAC)
    uint8_t tx_control = 0;
    uint8_t Dsn = 0;
    static MacBuffer_t MacBuf;
#else
    uint16_t max_length = ((g_rfb.modem_type == RFB_MODEM_FSK) ? 2047 : 127);
#endif

    switch (rfb_pci_test_case)
    {
    case RFB_PCI_BURST_TX_TEST:
        /* Abort test if TX count is reached in burst tx test */
        if (burst_tx_abort())
        {
            break;
        }

        g_tx_done = false;

#if (SUBG_MAC)
        /* Generate IEEE802.15.4 MAC Header and append data */
        mac_data_gen(&MacBuf, &tx_control, &Dsn);
        g_rfb_ctrl->data_send(MacBuf.dptr, MacBuf.len, tx_control, Dsn);
        g_tx_len = MacBuf.len;
#else
        /* Determine TX packet length */
#if (SUBG_TEST_PLAN_BER)
        g_tx_len = 0x40;
        if (g_tx_total_count == 0)
        {
            timer_config_mode_t cfg0;

            cfg0.int_en   = ENABLE;
            cfg0.mode     = TIMER_PERIODIC_MODE;
            cfg0.prescale = TIMER_PRESCALE_1;

            Timer_Open(3, cfg0, _timer_isr_handler_tx);

            uint32_t delay_tick = 39000000;
            delay_tick = ((g_data_rate >= 100000) ? 400
                                                  : (delay_tick / g_data_rate));
            Timer_Start(3, delay_tick);
        }
        while (tx_trigger == 0);
        tx_trigger = 0;
#else
        g_tx_len++;
        if (g_tx_len > (max_length - CRC16_LENGTH))
        {
            g_tx_len = PHY_MIN_LENGTH;
        }
#endif
        /* Send data */
        g_rfb_ctrl->data_send(&g_prbs9_buf[0], g_tx_len, 0, 0);
#endif
        /* Wait TX finish */
        while (tx_done_check() == false);

        /* Add delay to increase TX interval */
#if (!SUBG_TEST_PLAN_BER)
        Delay_us(30000);
#endif
        break;

    case RFB_PCI_SLEEP_TX_TEST:
        /* Abort test if TX count is reached in burst tx test */
        if (burst_tx_abort())
        {
            break;
        }

        g_tx_done = false;

#if (SUBG_MAC)
        g_rfb_ctrl->auto_state_set(true);

        /* Generate IEEE802.15.4 MAC Header and append data */
        mac_data_gen(&MacBuf, &tx_control, &Dsn);
        g_rfb_ctrl->data_send(MacBuf.dptr, MacBuf.len, tx_control, Dsn);
        g_tx_len = MacBuf.len;
#else
        g_rfb_ctrl->idle_set();

        /* Determine TX packet length */
        g_tx_len++;
        if (g_tx_len > (max_length - CRC16_LENGTH))
        {
            g_tx_len = PHY_MIN_LENGTH;
        }

        /* Send data */
        g_rfb_ctrl->data_send(&g_prbs9_buf[0], g_tx_len, 0, 0);
#endif
        /* Wait TX finish */
        while (tx_done_check() == false);

        /* Set RF State to SLEEP */
#if (SUBG_MAC)
        g_rfb_ctrl->auto_state_set(false);
#else
        g_rfb_ctrl->sleep_set();
#endif

        /* Start timer to wake me up later and sleep */
        timer_config_mode_t cfg;

        cfg.int_en   = ENABLE;
        cfg.mode     = TIMER_PERIODIC_MODE;
        cfg.prescale = TIMER_PRESCALE_1;

        Timer_Open(3, cfg, _timer_isr_handler);
        Timer_Start(3, 800000); //for 40kHz timer, 40k = 1s;

        Lpm_Set_Low_Power_Level(LOW_POWER_LEVEL_SLEEP0);
        Lpm_Enable_Low_Power_Wakeup(LOW_POWER_WAKEUP_32K_TIMER);
        Lpm_Enter_Low_Power_Mode();

        break;

    case RFB_PCI_RX_TEST:
#if (!SUBG_TEST_PLAN_BER)
        g_rx_total_count_last = g_rx_total_count;

        /* Check whether RX data is coming during certain interval */
        Delay_us(1000000);
        if (g_rx_total_count_last == g_rx_total_count)
        {
            printf("[E] No RX data in this period\n");
        }
#endif
        break;
    }
}
```

### 4.5 Rfb_MacFrameGen { #45-rfb_macframegen }

```c
void Rfb_MacFrameGen(MacBuffer_t *pbuf, uint8_t *tx_control, uint8_t Dsn,
                     uint16_t MacDataLength)
{
    uint16_t idx;
    uint16_t payloadLength = MacDataLength;
    uint8_t  initialCW;
    uint8_t  ackRequest;
    uint16_t max_data_size = ((g_rfb.modem_type == RFB_MODEM_FSK) ?
                              FSK_MAX_DATA_SIZE : OQPSK_MAX_DATA_SIZE);

    MacHdr_t MacHdr;
    memset(&pbuf->buf[0], 0x0, max_data_size);
    pbuf->dptr = &pbuf->buf[0];
    pbuf->len  = 0;

    MacHdr.macFrmCtrl.secEnab   = false;
    MacHdr.macSecCtrl.secLevel  = SEC_LEVEL_NONE;
    MacHdr.macSecCtrl.keyIdMode = KEY_ID_MODE_IMPLICITY;

    MacHdr.destPanid            = 0x1AAA;
    MacHdr.destAddr.mode        = SHORT_ADDR; //LONG_ADDR;
    MacHdr.destAddr.shortAddr   = 0x1234;
    MacHdr.destAddr.longAddr[0] = 0x11223333;
    MacHdr.destAddr.longAddr[1] = 0x55667788;

    MacHdr.macFrmCtrl.panidCompr = true;

    MacHdr.srcPanid             = 0x1aaa;
    MacHdr.srcAddr.mode         = SHORT_ADDR; //LONG_ADDR;
    MacHdr.srcAddr.shortAddr    = 0x1111;
    MacHdr.srcAddr.longAddr[0]  = 0x00000001;
    MacHdr.srcAddr.longAddr[1]  = 0xacde4800;

    MacHdr.macFrmCtrl.framePending = true;
    MacHdr.macFrmCtrl.frameType    = MAC_COMMAND;
    MacHdr.macFrmCtrl.ackReq       = true;

    MacHdr.dsn  = Dsn;
    initialCW   = DIRECT_TRANSMISSION;
    ackRequest  = MacHdr.macFrmCtrl.ackReq;
    *tx_control = (((initialCW << 1) & 0x02) | ((ackRequest) & 0x01));

    switch (MacHdr.macFrmCtrl.frameType)
    {
    case MAC_COMMAND:
    case MAC_BEACON:
    case MAC_DATA:
        mac_genHeader(pbuf, &MacHdr);
        break;
    case MAC_ACK:
        mac_genAck(pbuf, MacHdr.macFrmCtrl.framePending, MacHdr.dsn);
        break;
    default:
        break;
    }

    /* add payload */
    for (idx = pbuf->len; idx < (payloadLength + pbuf->len); idx++)
    {
        pbuf->buf[idx] = idx;
    }
    if ((pbuf->len + payloadLength) > max_data_size)
    {
        pbuf->len = max_data_size;
    }
    else
    {
        pbuf->len += payloadLength;
    }
}
```

---

## 修訂記錄 { #revision-history }

| 版本 | 說明 | 負責人 | 日期 |
|---|---|---|---|
| 1.0 | 初版 | Jiawei | 2022/09/16 |
| 1.1 | 配合 SDK_v1.3.0 更新 | Jiawei | 2023/01/05 |
| 1.2 | 配合 SDK_v1.6.0 更新 | Jiawei | 2023/07/21 |

---

## 附錄：對應至目前的 SDK { #appendix-mapping-to-the-current-sdk }

本指南對應至 `examples/sub-g/`，但 SDK 其後已經重構：本文件中處處使用的
`rfb_subg_ctrl_t` / `g_rfb_ctrl->xxx()` / `rfb_port_*` 符號
**已不存在於本儲存庫的任何位置**（對所有 `.c`/`.h` 執行 grep 不會有任何結果）。
函式名稱（`rfb_sample_init`、`rfb_sample_entry`、`data_gen`、`mac_data_gen`）與整體
流程維持不變——僅其下層被替換為三組獨立的 API。

### 對應的範例 { #corresponding-examples }

| 範例 | 路徑 | 說明 |
|---|---|---|
| `subg-sample` | [examples/sub-g/subg-sample](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/sub-g/subg-sample) | 最精簡的 SubG 收發範例 |
| `subg-trx` | [examples/sub-g/subg-trx](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/sub-g/subg-trx) | **本文件所描述的 SubG_TRX 專案**；主體位於 `subg-trx/RFB_SubG/rfb_sample.c` |
| `subg-wake-on-radio` | [examples/sub-g/subg-wake-on-radio](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/sub-g/subg-wake-on-radio) | Wake-on-radio 低功耗 RX 喚醒 |
| `mesh-it-up/` | [examples/sub-g/mesh-it-up](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/sub-g/mesh-it-up) | OpenThread over SubG（miu-ftd / miu-mtd / miu-sniffer） |

### 目前的三個 API 層 { #the-three-current-api-layers }

| 層級 | 標頭檔 | 職責 |
|---|---|---|
| `subg_ctrl_*` | `subg_ctrl.h` | PHY/modem：頻率、調變、preamble、SFD、CRC/whitening、濾波器、idle/sleep |
| `lmac15p4_*` | `lmac15p4.h` | 802.15.4 MAC：PIB、位址過濾器、auto ACK、pending bit、auto state、TX 提交、callback |
| `hosal_rf_ioctl` | `hosal_rf.h` | 底層 RF ioctl（例如 `HOSAL_RF_IOCTL_TX_PWR_SET`） |

### 新舊 API 對照表 { #old-to-new-api-table }

| 本文件（舊版 `rfb_port_*`） | 目前的 SDK |
|---|---|
| `rfb_subg_init()` + `g_rfb_ctrl->init(cb, keying, band)` | `lmac15p4_init(LMAC15P4_SUBG_FSK \| _OQPSK \| _BLE, band)` + `lmac15p4_cb_set(0, &mac_cb)` |
| `rfb_interrupt_event_t` (rx_done / tx_done / rx_timeout) | `lmac15p4_callback_t`（相同的三個 callback） |
| `rfb_port_15p4_mac_pib_set()` | `lmac15p4_mac_pib_set()`（參數相同） |
| `rfb_port_15p4_phy_pib_set()` | `lmac15p4_phy_pib_set()`（參數相同） |
| `rfb_port_15p4_auto_ack_set()` | `lmac15p4_auto_ack_set()` |
| `rfb_port_15p4_pending_bit_set()` | `lmac15p4_ack_pending_bit_set(0, ...)` |
| `rfb_port_15p4_address_filter_set()` | `lmac15p4_address_filter_set(0, ...)`（最前面多一個 instance 參數） |
| `rfb_port_auto_state_set()` | `lmac15p4_auto_state_set()` |
| `rfb_port_data_send()` | `lmac15p4_tx_data_send(0, dptr, len, tx_control, Dsn)` |
| `rfb_port_frequency_set()` | `subg_ctrl_frequency_set()` |
| `rfb_port_idle_set()` / `rfb_port_sleep_set()` | `subg_ctrl_idle_set()` / `subg_ctrl_sleep_set(true)` |
| `rfb_port_subg_tx_config_set()` / `rx_config_set()`（單一呼叫） | 拆分為多個：`subg_ctrl_modem_config_set()`、`subg_ctrl_mac_set()`、`subg_ctrl_preamble_set()`、`subg_ctrl_sfd_set()`、`subg_ctrl_filter_set()` |
| `tx_power`（`TX_POWER_20dBm` 引數） | `hosal_rf_ioctl(HOSAL_RF_IOCTL_TX_PWR_SET, &sPhyPowerStage)` |
| 常數 `FSK_100K` / `MOD_1` / `CRC_16` / `WHITEN_DISABLE` / `GFSK` | `SUBG_CTRL_MODU_FSK`, `SUBG_CTRL_FSK_MOD_1`, `SUBG_CTRL_CRC_TYPE_16`, `SUBG_CTRL_WHITEN_ENABLE`, `SUBG_CTRL_FILTER_TYPE_FSK` |

未變動之處：`#define SUBG_MAC (false)`（15p4 模式）仍位於
`subg-trx/RFB_SubG/rfb_sample.c` 的最上方；三個測試情境 `RFB_PCI_BURST_TX_TEST` /
`RFB_PCI_SLEEP_TX_TEST` / `RFB_PCI_RX_TEST`，以及 `mac_frame_gen.c` 中的 MAC-header 產生流程，
皆與上述說明相同。

---

© 2022 by Rafael Microelectronics, Inc. All Rights Reserved. — Confidential.

本文所含資訊為 Rafael Microelectronics, Inc. 之專有財產，未經 Rafael Microelectronics, Inc. 事先書面許可，不得全部或部分散布、重製或揭露。
