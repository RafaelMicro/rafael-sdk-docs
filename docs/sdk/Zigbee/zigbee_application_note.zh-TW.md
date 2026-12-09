# Zigbee 應用說明 { #zigbee-application-note }
## 簡介 { #introduction }
本文主要介紹使用 RT58x 平台開發 Zigbee 應用所需的資訊，包括：

* Rafael Zigbee 應用程式軟體流程
* Zigbee 範例原始碼檔案結構說明
* SDK 所提供的 Zigbee 裝置範例
* RT58x 開發板的操作方式
* Zigbee 範例的編譯方式

本說明涵蓋 [`examples/zigbee/`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/zigbee) 下的 Zigbee 裝置範例——
燈具、開關、插座、門鎖與感測器。

## Rafael Zigbee 應用程式軟體流程 { #rafael-zigbee-application-software-flow }
```
  +---------------------------- User Application ----------------------------+
  |                                                                          |
  |   Application input: button / sensor / timer   (device_api.c)            |
  |        |                                                                 |
  |        |  ZIGBEE_APP_NOTIFY / ZIGBEE_APP_NOTIFY_ISR                      |
  |        |  (set a bit in g_zb_app_evt_var, then signal the task)          |
  |        v                                                                 |
  |   app_main_loop()   "app-zigbee"                                         |
  |        ^                                                                 |
  |        |  ZB_APP_EVENT_INIT / ZB_APP_EVENT_NOT_JOINED / _JOINED          |
  |        |                                                                 |
  |   zboss_signal_handler()        zigbee_zcl_msg_handler()                 |
  |                                       |                                  |
  |                                       |  start / stop                    |
  |                                       v                                  |
  |                                  FreeRTOS timer callbacks                |
  |                                  identify / dimming / timed-off          |
  +-----|---|----------------------------------------------------------------+
        |   ^
        |   |   down: ZBOSS API calls, wrapped in ZB_THREAD_SAFE(...)
        |   |   up:   endpoint handler and stack signal callbacks
        v   |
  +-----|---|-------------------- Zigbee Stack ------------------------------+
  |   zbStackTask   "zb-thread"                                              |
  |   Zigbee 3.0 and network stack                                           |
  |   holds the stack lock (zb_extLock) while it runs                        |
  +-----|--------------------------------------------------------------------+
        |   IEEE 802.15.4 frames
        v
  +-----|------------------------ RF Function -------------------------------+
  |   __rf_proc   "hoasl-rf"                                                 |
  |   IEEE 802.15.4 MAC and radio control                                    |
  +-----|--------------------------------------------------------------------+
        |
        v
  +-----|-------------------- Peripheral Function ---------------------------+
  |   HOSAL peripheral drivers   GPIO, UART, PWM, Flash, WDT                 |
  |   Also reached directly by app_main_loop, the ZCL handler and the        |
  |   timer callbacks (pwm_ctl_set_level, efd_*, log), and by the            |
  |   stack for NVRAM (zb_osif_nvram_*)                                      |
  +-----|--------------------------------------------------------------------+
        |
        v
  +--------------------------------------------------------------------------+
  |   RT58x hardware platform                                                |
  +--------------------------------------------------------------------------+
```

此流程圖說明以 Zigbee 為基礎的應用程式中各軟體層之間的互動，採用由應用層向下至硬體平台的分層架構。此流程展示使用者的操作如何經由各軟體層處理與管理，最後透過硬體傳送出去。

當發生應用程式特定的輸入時——依範例不同，可能是按鈕按下、感測器讀值或軟體計時器——會觸發事件通知（ZIGBEE_APP_NOTIFY 或 ZIGBEE_APP_NOTIFY_ISR）並傳送至應用程式的主迴圈（app_main_loop），該主迴圈是在即時作業系統（RTOS）中運作的一個 task。此通知會觸發 app_main_loop，它作為 RTOS task，是使用者層級應用程式邏輯的主要進入點與處理者。兩個巨集都會在應用程式事件變數中設定一個 bit，然後通知應用程式 task；在中斷（interrupt）情境下請使用 ISR 版本。由實體按鈕驅動的範例（`switch`、`wall-switch`、`door-lock`、`door-sensor`、`thermostat`）會在其 `device_api.c` 的 GPIO callback 中發出此通知。

app_main_loop 負責將訊息或事件分派給各種處理常式（handler），例如 Zigbee Cluster Library（ZCL）訊息處理常式（zigbee_zcl_msg_handler）或 Zigbee Stack 訊號處理常式（zboss_signal_handler）。這些處理常式會與 Zigbee Stack task（zbStackTask）互動，後者同樣以 RTOS task 的形式執行。

Zigbee Stack 包含 Zigbee 3.0 與網路協定堆疊，負責處理來自上層應用程式的訊息以及協定相關的工作。Zigbee 3.0 與網路協定堆疊實作 Zigbee 協定功能，依據 Zigbee 3.0 規格管理網路通訊、封包路由與資料處理。zbStackTask 會與底層的 RF 處理 task（__rf_proc）互動，後者負責 IEEE802.15.4 無線通訊。zbStackTask 與上層處理常式（zigbee_zcl_msg_handler 與 zboss_signal_handler）以及下層的周邊與 RF 功能皆進行雙向通訊。

此外，app_main_loop、ZCL 訊息處理常式以及應用程式的軟體計時器 callback，會透過 HOSAL 周邊驅動程式存取硬體資源，管理 GPIO、UART、PWM、Flash 及其他硬體功能。在 `lighting-app` 中，這些計時器 callback 負責產生識別閃爍（`t_id`，200 ms）、調光漸變（`t_lv`）、帶效果的關閉淡出（`t_off`）以及開啟後定時關閉的倒數（`t_ow`）；它們最終都會呼叫 `pwm_ctl_set_level()`。

應用程式事件路徑僅從兩處進入：範例本身的輸入處理，以及 `zboss_signal_handler()` 回報網路狀態變更。ZCL 訊息處理常式直接對 command 作出動作——更新屬性、驅動硬體並透過無線方式回應——而不是發出應用程式事件。

最底層標示為 RT58X 硬體平台，代表依上述軟體 task 的指示，實際執行訊號傳輸、周邊運作與 RF 通訊的實體硬體元件與積體電路。

Rafael Zigbee 應用程式軟體流程的設計，使 Zigbee 應用程式能有效率地將使用者操作轉換為具體的裝置行為，並與無線網路中的其他裝置通訊，達成智慧連網裝置應用的目標。

### 從應用程式 Task 呼叫 ZBOSS API { #calling-zboss-apis-from-the-application-task }
Zigbee stack 在其自己的 task（zbStackTask）中執行，因此從 `app_main_loop`（或任何其他應用程式 task）呼叫的 ZBOSS API，
必須與它進行序列化（serialise）。請將每一個此類呼叫包在
`ZB_THREAD_SAFE()` 中，它會取得並釋放 stack lock（`zbLock()` / `zbUnlock()`）：

```c
ZB_THREAD_SAFE(bdb_start_top_level_commissioning(ZB_BDB_NETWORK_STEERING);)

ZB_THREAD_SAFE(g_panid      = zb_get_pan_id();
               g_short_addr = zb_get_short_address();)
```

當呼叫會傳回值時，請改用 `ZB_THREAD_SAFE_RET(ret, ...)` 這個版本。這兩個巨集皆定義於
[`components/network/zigbee/zboss_port/include/zigbee_platform.h`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/components/network/zigbee/zboss_port/include/zigbee_platform.h)。
已在 stack 情境中執行的程式碼——ZCL 訊息處理常式與 `zboss_signal_handler()`——
本來就持有該 lock，不得再次取得。

## Zigbee 範例原始碼檔案結構 { #zigbee-example-source-code-file-structure }
```
examples/zigbee/lighting-app/
├── CMakeLists.txt
├── Kconfig
├── default-RT582-EVB.config
├── default-RT583-EVB.config
├── default-RT584H-EVB.config
├── default-RT584HA4-EVB.config
├── default-RT584L-EVB.config
├── include
│   ├── device_api.h
│   ├── zigbee_api.h
│   └── zigbee_zcl_msg_handler.h
├── rtos
│   ├── CMakeLists.txt
│   └── config
│       ├── rt582
│       │   └── FreeRTOSConfig.h
│       └── rt584
│           └── FreeRTOSConfig.h
└──  src
    ├── device_api.c
    ├── main.c
    ├── zcl_construction.c
    ├── zigbee_api.c
    └── zigbee_zcl_msg_handler.c
```
一個 Zigbee 範例由上列檔案組成，且 [`examples/zigbee/`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/zigbee) 中的每個 Zigbee 裝置範例都採用此結構。各檔案的內容會依 Zigbee 裝置類型而異。此處的說明是以 ```./examples/zigbee/lighting-app/``` 相關的檔案為基礎。

* main.c
此檔案是 Zigbee 應用程式的進入點（main）。它會初始化 Zigbee stack、RF 硬體，並檢查裝置重新開機的條件。主應用程式迴圈（app_main_loop）負責處理 Zigbee 事件，例如網路初始化、加入網路的流程，以及在不同 Zigbee stack 事件發生時管理裝置狀態。啟動順序為 `hosal_rf_init()` → `zigbee_app_init()`（建立應用程式 task）→ `zbStart()` → `vTaskStartScheduler()`；接著 `app_main_loop()` 會以 `ZB_AF_REGISTER_DEVICE_CTX()` 註冊裝置 context，並以 `ZB_AF_SET_ENDPOINT_HANDLER()` 為每個 endpoint 安裝 ZCL 處理常式，然後才進入其事件迴圈。

* device_api.c
此檔案實作裝置特定的控制函式，主要用於管理 PWM（脈波寬度調變）運作。它以指定的頻率與輸出腳位初始化 PWM 設定（pwm_ctl_init），並提供一個函式（pwm_ctl_set_level）來調整 PWM duty cycle，以控制裝置的亮度​。

* zcl_construction.c
此原始檔包含屬性定義與 Zigbee Cluster Library（ZCL）設定，包括基本裝置屬性、OTA（Over-The-Air）更新屬性，以及 Zigbee endpoint 與 cluster 的定義。它描述所支援的功能，包括基本裝置資訊、韌體詳細資料與 OTA 升級參數。

* zigbee_api.c
定義 Zigbee 專用的 API 函式，負責管理網路啟動（zigbee_app_nwk_start）、OTA 更新檢查、處理 scene 資料庫、啟動設定，以及回應 Zigbee stack 訊號。此檔案包含 Zigbee 運作所需的事件處理機制，以及與硬體元件的互動。

* zigbee_zcl_msg_handler.c
此檔案處理從其他 Zigbee 裝置收到的 ZCL 訊息，處理用於管理裝置狀態、scene、group 與 on/off 操作的 command。它包含計時器的詳細實作，用以管理裝置狀態轉換、調光效果，以及各種 ZCL command 的處理，例如新增、移除、儲存或回復 scene​。

* device_api.h
標頭檔，定義裝置特定控制函式的原型，主要用於 PWM 控制（pwm_ctl_init、pwm_ctl_set_level）。它作為對應 ```.c``` 實作的介面，用於裝置層級的硬體控制。

* zigbee_api.h
標頭檔，提供重要資料結構（scene_entry_t、startup_entry_t）的宣告，以及與 Zigbee 網路管理、事件處理、scene 管理與啟動設定介接的函式原型。此標頭檔是 Zigbee 相關應用程式邏輯與互動的重要參考。

* zigbee_zcl_msg_handler.h
宣告處理 Zigbee Cluster Library（ZCL）訊息的函式原型（zigbee_zcl_msg_handler）。此處理常式負責處理來自 Zigbee stack 的 ZCL command，並確保在應用程式情境中作出適當的反應或動作。

* CMakeLists.txt
範例的建置描述：要編譯的原始檔、應用程式專用的編譯選項、EnhancedFlashDataset 所使用的 flash 位址、Zigbee 角色巨集（`ZB_ED_ROLE` /
`ZB_USE_SLEEP`，由 `CONFIG_HOSAL_SOC_IDLE_SLEEP` 選擇）、主檔案
（`sdk_set_main_file()`），以及最後連結映像檔的 `setup_project()`。

* Kconfig
範例自己的設定選單，在選取該範例時由
[`config/examples/zigbee_examples.config`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/config/examples/zigbee_examples.config) 引入。對於 Zigbee 裝置範例，此檔案目前是空的佔位檔；
當應用程式需要自己的 `menuconfig` 選項時，請在此加入 `config` 項目，這些項目之後會成為
`CONFIG_*` 編譯定義。

* default-\<CHIP\>-EVB.config
每個支援的晶片（RT582、RT583、RT584H、RT584HA4、RT584L）各有一個預先產生的設定檔。
此檔案是 CMake 樹狀結構唯一讀取的輸入：它選擇晶片、開發板、啟用的元件與範例本身，並透過 `-DCUSTOM_CONFIG_DIR` 傳給 CMake。它也透過 `CONFIG_HOSAL_SOC_IDLE_SLEEP` 固定了所發布建置的 Zigbee 角色。

* rtos/
範例所使用的 FreeRTOS 設定：`rtos/CMakeLists.txt` 會選擇與目標系列相符的
`FreeRTOSConfig.h`（`config/rt582/` 或 `config/rt584/`）。請在此調整 task
大小、tick 頻率與 heap 設定。

## Zigbee 裝置範例 { #zigbee-device-examples }
下表列出 Zigbee 裝置範例，以及各範例在其 `zcl_construction.c` 中宣告的 endpoint 定義。每個範例另外還會宣告第二個 endpoint，其中只包含
OTA Upgrade cluster，並支援全部五種 EVB 目標。Role 欄為所發布的 `default-*.config` 檔案中設定的角色；它由 `CONFIG_HOSAL_SOC_IDLE_SLEEP` 決定，因此這些範例中的任何一個都
可以編譯成任一種角色。

| 範例 | HA device ID | 主要 cluster（應用程式 endpoint） | 預設角色 |
|---|---|---|---|
| [`lighting-app`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/zigbee/lighting-app) | 0x0101 Dimmable Light | Basic, Identify, Scenes, Groups, On/Off, Level Control | Router |
| [`wall-switch`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/zigbee/wall-switch) | 0x0103 On/Off Light Switch | Basic, Identify, Groups, On/Off, Level Control (client) | Router |
| [`switch`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/zigbee/switch) | 0x0103 On/Off Light Switch | Basic, Identify, Groups, On/Off (client) | Sleepy end device |
| [`smart-plug`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/zigbee/smart-plug) | 0x0051 Smart Plug | Basic, Identify, Groups, On/Off, Metering, Electrical Measurement | Sleepy end device |
| [`door-lock`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/zigbee/door-lock) | 0x000A Door Lock | Basic, Identify, Groups, Power Configuration, IAS Zone, Door Lock | Sleepy end device |
| [`door-sensor`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/zigbee/door-sensor) | 0x0402 IAS Zone | Basic, Identify, Groups, Power Configuration, IAS Zone | Sleepy end device |
| [`pir-sensor`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/zigbee/pir-sensor) | 0x0402 IAS Zone | Basic, Identify, Groups, Power Configuration, IAS Zone | Sleepy end device |
| [`temperature-sensor`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/zigbee/temperature-sensor) | 0x0302 Temperature Sensor | Basic, Identify, Groups, Power Configuration, Temperature Measurement, Relative Humidity Measurement | Sleepy end device |
| [`illuminance-sensor`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/zigbee/illuminance-sensor) | 0x0106 Light Sensor | Basic, Identify, Groups, Power Configuration, Illuminance Measurement | Sleepy end device |
| [`thermostat`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/zigbee/thermostat) | 0x0301 Thermostat | Basic, Identify, Groups, Thermostat | Sleepy end device |

若要建立新的裝置類型，請從 cluster 組合最接近目標裝置的範例開始，並修改 `zcl_construction.c`（屬性、cluster、endpoint）、`zigbee_zcl_msg_handler.c`
（command 處理）與 `device_api.c`（硬體控制）。

## RT58x 開發板操作 { #rt58x-evaluation-board-operation }
* 各晶片可用的 GPIO 列於
  [GPIO pinout 表](../SDK_Overview/pin_out.md)。範例所驅動的腳位是其 `device_api.c` 中編譯時的
  預設值——`lighting-app` 在 `CONFIG_APP_LIGHTING_PWM_PIN`（GPIO20）上驅動其 PWM 輸出，並使用 `CONFIG_APP_LIGHTING_PWM_ID`（PWM0），兩者皆以
  `#ifndef` 後備值定義，因此可由 Kconfig 選項或編譯定義覆寫。
* 除錯主控台（debug console）是範例 `.config` 中設定的 stdio UART
  （預設為 `CONFIG_UART_STDIO_PORT=0`、TX GPIO17、RX GPIO16、115200 8N1）。終端機設定請參閱
  [Serial Monitor](../SDK_Setup/sdk_extension.md#serial-monitor)。
* 燒錄方式請參閱 [Download (Flash the Board)](../SDK_Setup/sdk_extension.md#download-flash-the-board)。
* JLink 除錯請參閱 [J-Link setup](../SDK_Setup/sdk-setup-jlink.md)。

## 編譯與映像檔更新程序 { #compilation-and-image-update-procedure }
每個 Zigbee 範例都是透過讓 CMake 指向其中一個 `default-<CHIP>-EVB.config` 檔案來編譯：

```bash
cmake -DCUSTOM_CONFIG_DIR="examples/zigbee/lighting-app/default-RT582-EVB.config" -S . -B build_zigbee -G Ninja
cmake --build build_zigbee -j16
```

請確認 `arm-none-eabi-gcc`、`cmake` 與 `ninja` 已在 PATH 中。請參閱
[Setup guide](../SDK_Setup/sdk_setup.md)。CMake 會在第一次建立 build 目錄時設定 generator。若之後要變更 generator，請刪除 build 目錄，然後再次執行 cmake command。

映像檔會產生於 build 目錄中，檔名為 `<CONFIG_BUILD_PROJECT>_<CHIP>.elf/.bin/.hex`。若要
變更設定，請在儲存庫根目錄執行 `python3 -m menuconfig`，並將結果儲存回
範例的 `.config` 檔案；Zigbee 範例由
`CONFIG_ZIGBEE_EXAMPLE` 搭配各範例專屬的符號（例如
`CONFIG_ZIGBEE_LIGHTING_APP`）選取，而 Zigbee stack 本身則由 `CONFIG_BUILD_COMPONENT_ZIGBEE` 選取。

關於 toolchain 設定、VS Code Rafael extension 的建置流程，以及映像檔更新（燒錄）
程序，請參閱：
* [Setup guide](../SDK_Setup/sdk_setup.md)：toolchain、建置、燒錄、UART 與 JLink 除錯
* [Build Examples](../SDK_Setup/sdk_build_examples.md) — 從 VS Code Rafael extension 建置與燒錄
* [SDK Configuration System (Kconfig)](<../SDK_Development/SDK_ConfigurationSystem(Kconfig).md>) — `.config` 檔案如何產生與使用
