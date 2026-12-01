# SDK 應用程式概覽 { #sdk-application-overview }

本頁說明 Rafael IoT SDK 應用程式的軟體分層，也說明應用程式如何與協定堆疊（protocol stack）溝通，以及在哪裡可以找到 flash 與腳位資訊。

## 1. 簡介 { #1-introduction }

SDK 提供協定函式庫與應用程式範例，可用來開發支援 BLE、BLE Mesh、Zigbee、OpenThread、Sub-G 或多協定 RCP 的產品。所有應用程式
皆執行於 FreeRTOS 之上，應用程式可使用單一 task 或多個 task。

執行範例之前，請先將 bootloader 燒錄到您的 EVK。請參閱
[Platform_Getting_Started.md，「開始您自己的應用程式」](Platform_Getting_Started.md#4-start-your-own-application)。

## 2. 應用程式架構 { #2-application-architecture }

```
Application            your example or project code
        |
Protocol Stack API      BLE Host / BLE Mesh / Zigbee / OpenThread / Sub-G / 802.15.4 MAC
        |
HOSAL                    portable peripheral API (UART, timer, GPIO, ...)
        |
Hardware Peripheral Driver    register-level driver for your specific chip
```

FreeRTOS 執行於整個堆疊之下。同一個 FreeRTOS 執行個體會排程您的應用程式 task 與各個協定堆疊 task，
並沒有獨立的「OS」層與「middleware」層。

## 3. 應用程式與協定堆疊如何互相溝通 { #3-how-the-application-and-a-protocol-stack-talk-to-each-other }

應用程式與協定堆疊（例如 BLE host）各自執行於獨立的 FreeRTOS
task。應用程式會建立一個 FreeRTOS queue，應用程式與協定堆疊透過這個
queue 互相傳送事件。典型的應用程式在啟動時會執行下列動作：

```c
g_app_msg_q = xQueueCreate(APP_QUEUE_SIZE, sizeof(app_queue_t));
xTaskCreate(app_main_entry, "main", APP_STACK_SIZE, NULL, APP_TASK_PRIORITY, NULL);
```

協定堆疊會將事件送入 queue，應用程式的 task 迴圈以
`xQueueReceive` 讀取這些事件，然後做出回應。這是單純的 FreeRTOS 用法，SDK 並未額外加上自己的 queue
或 task 封裝。此模式的完整可執行範例請參閱 `examples/bluetooth-le/peripheral/periph-hrs/`。

## 4. Flash 記憶體配置圖 { #4-flash-memory-map }

Bootloader 的大小因晶片而異。應用程式區域可放置單一應用程式映像檔，
或是供 OTA 更新使用的 Primary/Secondary 一組映像檔，這同樣取決於您的晶片與電路板。各晶片的位址範圍與大小，
以及 MP Sector 的配置，請參閱
[Flash_Layout_Overview.md](Flash_Layout_Overview.md)。

## 5. GPIO 腳位 { #5-gpio-pinout }

各晶片可用的 GPIO 編號請參閱 [pin_out.md](pin_out.md)。

## 6. RTOS 與記憶體 API { #6-rtos-and-memory-api }

task、queue 與記憶體請直接使用 FreeRTOS API：

| 需求 | API |
|---|---|
| 建立 task | `xTaskCreate` |
| 建立訊息 queue | `xQueueCreate` |
| 傳送／接收訊息 | `xQueueSend`（或 `xQueueSendFromISR`）／ `xQueueReceive` |
| 配置／釋放 heap 記憶體 | `pvPortMalloc` / `vPortFree` |

FreeRTOS 本身位於 `thirdparty/freertos`。若要變更 FreeRTOS 的 hook 函式，請編輯 `components/common/rtos_port/app_hooks.c`。
Hook 函式的範例包括：發生 stack overflow、malloc 失敗、tick 或 idle 時要執行的動作。此檔案實作了 FreeRTOS 標準的 weak hook：
`vApplicationStackOverflowHook`、`vApplicationMallocFailedHook`、`vApplicationIdleHook` 與
`vApplicationTickHook`，同時也設定 SDK 雙區域 heap 的 heap 區域。
