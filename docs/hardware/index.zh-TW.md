# 晶片選擇

你要做什麼產品？選一個或多個技術，同時支援的晶片會亮起來。

<div class="tech-picker" data-interactive markdown>

<div class="tech-row" data-band="2.4 GHz" markdown>

[:material-bluetooth: Bluetooth LE](#){ .tech data-tech="ble" role="button" }
[:material-lightbulb-group: Bluetooth Mesh](#){ .tech data-tech="mesh" role="button" }
[:material-zigbee: Zigbee](#){ .tech data-tech="zigbee" role="button" }
[:material-hexagon-multiple-outline: Thread](#){ .tech data-tech="thread" role="button" }
[:material-home-automation: Matter](#){ .tech data-tech="matter" role="button" }

</div>

<div class="tech-row" data-band="Sub-GHz" markdown>

[:material-radio-tower: 自訂協定](#){ .tech data-tech="subg" role="button" }
[:material-hexagon-multiple-outline: Thread mesh（Mesh It Up）](#){ .tech data-tech="miu" role="button" }

</div>

</div>

<p class="chip-status" data-none="共 {total} 顆晶片，選技術來縮小範圍。" data-some="符合 {n} / {total} 顆。" data-zero="沒有一顆晶片同時支援這些技術。"></p>

<div class="chip-grid">
  <a class="chip-card" href="rt58x.html" data-tech="ble mesh zigbee thread subg miu">
    <span class="core">M3</span><span class="name">RT581</span>
    <span class="mem">1 MB flash · 144 KB RAM</span>
    <span class="tags"><span class="band">2.4 GHz</span><span data-tech="ble">BLE</span><span data-tech="mesh">Mesh</span><span data-tech="zigbee">Zigbee</span><span data-tech="thread">Thread</span></span><span class="tags"><span class="band">Sub-GHz</span><span data-tech="subg">自訂協定</span><span data-tech="miu">Mesh It Up</span></span>
    <span class="note">2.4 GHz 多協定加 Sub-GHz</span>
  </a>
  <a class="chip-card" href="rt58x.html" data-tech="ble mesh zigbee thread">
    <span class="core">M3</span><span class="name">RT582</span>
    <span class="mem">1 MB flash · 144 KB RAM</span>
    <span class="tags"><span class="band">2.4 GHz</span><span data-tech="ble">BLE</span><span data-tech="mesh">Mesh</span><span data-tech="zigbee">Zigbee</span><span data-tech="thread">Thread</span></span>
    <span class="note">2.4 GHz 多協定</span>
  </a>
  <a class="chip-card" href="rt58x.html" data-tech="ble mesh zigbee thread matter">
    <span class="core">M3</span><span class="name">RT583</span>
    <span class="mem">2 MB flash · 144 KB RAM</span>
    <span class="tags"><span class="band">2.4 GHz</span><span data-tech="ble">BLE</span><span data-tech="mesh">Mesh</span><span data-tech="zigbee">Zigbee</span><span data-tech="thread">Thread</span><span data-tech="matter">Matter</span></span>
    <span class="note">RT582 的 2 MB 版</span>
  </a>
  <a class="chip-card" href="rt584.html" data-tech="ble mesh zigbee thread matter">
    <span class="core m33">M33</span><span class="name">RT584H</span>
    <span class="mem">2 MB flash · 192 KB RAM</span>
    <span class="tags"><span class="band">2.4 GHz</span><span data-tech="ble">BLE</span><span data-tech="mesh">Mesh</span><span data-tech="zigbee">Zigbee</span><span data-tech="thread">Thread</span><span data-tech="matter">Matter</span></span>
    <span class="note">5x5 封裝 · Secure Boot</span>
  </a>
  <a class="chip-card" href="rt584.html" data-tech="ble mesh zigbee thread matter">
    <span class="core m33">M33</span><span class="name">RT584L</span>
    <span class="mem">2 MB flash · 192 KB RAM</span>
    <span class="tags"><span class="band">2.4 GHz</span><span data-tech="ble">BLE</span><span data-tech="mesh">Mesh</span><span data-tech="zigbee">Zigbee</span><span data-tech="thread">Thread</span><span data-tech="matter">Matter</span></span>
    <span class="note">4x4 封裝 · Secure Boot</span>
  </a>
  <a class="chip-card" href="rt584.html" data-tech="ble mesh zigbee thread matter">
    <span class="core m33">M33</span><span class="name">RT584HA4</span>
    <span class="mem">4 MB flash · 192 KB RAM</span>
    <span class="tags"><span class="band">2.4 GHz</span><span data-tech="ble">BLE</span><span data-tech="mesh">Mesh</span><span data-tech="zigbee">Zigbee</span><span data-tech="thread">Thread</span><span data-tech="matter">Matter</span></span>
    <span class="note">RT584H 的 4 MB 版</span>
  </a>
  <a class="chip-card" href="rt584.html" data-tech="ble mesh zigbee thread matter">
    <span class="core m33">M33</span><span class="name">RT584LC4</span>
    <span class="mem">4 MB flash · 192 KB RAM</span>
    <span class="tags"><span class="band">2.4 GHz</span><span data-tech="ble">BLE</span><span data-tech="mesh">Mesh</span><span data-tech="zigbee">Zigbee</span><span data-tech="thread">Thread</span><span data-tech="matter">Matter</span></span>
    <span class="note">RT584L 的 4 MB 版</span>
  </a>
  <a class="chip-card" href="rt584.html" data-tech="subg miu">
    <span class="core m33">M33</span><span class="name">RF1301</span>
    <span class="mem">1 MB flash · 192 KB RAM</span>
    <span class="tags"><span class="band">Sub-GHz</span><span data-tech="subg">自訂協定</span><span data-tech="miu">Mesh It Up</span></span>
    <span class="note">Sub-GHz 專用：自訂協定，或 Thread mesh（Mesh It Up）</span>
  </a>
</div>

<p class="tech-hint">選上面的技術，這裡會顯示建議的範例與要看的手冊。</p>

<div class="tech-starts" markdown>

<div class="tech-start" data-tech="ble" markdown>

:material-bluetooth: Bluetooth LE

感測器、穿戴裝置、遙控器（HID）、電子貨架標籤。

範例：`examples/bluetooth-le/peripheral/periph-trsp`

[開啟 BLE 使用手冊 →](../sdk/BLE/RT58x_BLE_SDK_User_Guide.md){ .md-button .md-button--primary }

</div>

<div class="tech-start" data-tech="mesh" markdown>

:material-lightbulb-group: Bluetooth Mesh

照明控制、可用手機配網的建築物網路。

範例：`examples/bluetooth-le/mesh/lightness-trsp`

[開啟 BLE Mesh 應用指南 →](../sdk/BLE/RT58x_BLE_Mesh_SDK_Application_Guide.md){ .md-button .md-button--primary }

</div>

<div class="tech-start" data-tech="zigbee" markdown>

:material-zigbee: Zigbee

燈具、開關、智慧插座、門鎖、感測器、閘道器。

範例：`examples/zigbee/lighting-app`

[開啟 Zigbee 應用說明 →](../sdk/Zigbee/zigbee_application_note.md){ .md-button .md-button--primary }

</div>

<div class="tech-start" data-tech="thread" markdown>

:material-hexagon-multiple-outline: Thread

2.4 GHz 的 Thread。SDK 只提供 CLI 範例，給 Matter 與 OTBR（OpenThread Border Router）使用。

範例：`examples/thread/ot-cli-ftd`、`examples/thread/ot-cli-ncp`

Sub-GHz 的 Thread mesh 請選下排的 Mesh It Up。

[開啟 Thread 使用手冊 →](../sdk/Thread/Thread_User_Guid.md){ .md-button .md-button--primary }

</div>

<div class="tech-start" data-tech="subg" markdown>

:material-radio-tower: Sub-GHz 自訂協定

長距離、可穿樓層：表計、警報、遙控。

範例：`examples/sub-g/subg-trx`

[開啟 Sub-GHz 總覽 →](../sdk/SubG/README.md){ .md-button .md-button--primary }

</div>

<div class="tech-start" data-tech="miu" markdown>

:material-hexagon-multiple-outline: Mesh It Up（Sub-GHz Thread）

Rafael 客製化的 Sub-GHz Thread，以 OpenThread 為基礎，跑在 RT581、RF1301。

範例：`examples/sub-g/mesh-it-up/miu-ftd`（router）、`examples/sub-g/mesh-it-up/miu-mtd`（低功耗終端）

[開啟 Mesh It Up 總覽 →](../sdk/SubG/mesh-it-up/README.md){ .md-button .md-button--primary }

</div>

<div class="tech-start" data-tech="matter" markdown>

:material-home-automation: Matter

跨生態系的智慧家庭裝置。

本 SDK 不含 Matter。RT583、RT584H、RT584L、RT584HA4、RT584LC4 請用另一套 Rafael Matter SDK。

[前往 Rafael Matter SDK ↗](https://github.com/RafaelMicro/Rafael_Matter_SDK){ .md-button .md-button--primary }

</div>

</div>

還沒裝 SDK？先看[安裝 SDK](../sdk/SDK_Setup/sdk_setup.md)與[編譯並燒錄 Hello World](../sdk/SDK_Setup/sdk_build_examples.md)。

??? info "各晶片支援的技術（表格）"

    | 技術 | RT581 | RT582 | RT583 | RT584H / RT584L | RT584HA4 / RT584LC4 | RF1301 |
    |---|:-:|:-:|:-:|:-:|:-:|:-:|
    | Bluetooth LE | ✓ | ✓ | ✓ | ✓ | ✓ | — |
    | Bluetooth Mesh | ✓ | ✓ | ✓ | ✓ | ✓ | — |
    | Zigbee | ✓ | ✓ | ✓ | ✓ | ✓ | — |
    | Thread（2.4 GHz） | ✓ | ✓ | ✓ | ✓ | ✓ | — |
    | Mesh It Up（客製化 Sub-GHz Thread） | ✓ | — | — | — | — | ✓ |
    | Sub-GHz 自訂協定 | ✓ | — | — | — | — | ✓ |
    | Matter（[另有 SDK](https://github.com/RafaelMicro/Rafael_Matter_SDK)） | — | — | ✓ | ✓ | ✓ | — |

    ✓ 表示晶片支援。

## 同系列怎麼挑

- **RT581 還是 RT582：** 兩顆都是 1 MB flash。RT581 多了 Sub-GHz。
- **RT582 還是 RT583：** 功能相同，RT583 有 2 MB flash，適合較大的應用。
- **RT58x 還是 RT584：** RT584 是 Cortex-M33、192 KB RAM、2 MB 或 4 MB flash，並支援 Secure Boot。新設計需要更多記憶體或 Secure Boot 時選它。
- **RT584H 還是 RT584L：** RT584H 是 5x5 封裝，RT584L 是 4x4 封裝。
- **2 MB 還是 4 MB：** RT584HA4 與 RT584LC4 是 RT584H 與 RT584L 的 4 MB 版本。
- **RF1301：** 只做 Sub-GHz，1 MB flash。


## 規格 { #specifications }

| 晶片 | 核心 | Flash | App 區 | RAM | 系統時脈 | 頁面 |
|---|---|---|---|---|---|---|
| RT581 | Cortex-M3 | 1 MB | 928 KB | 144 KB | 32 / 48 / 64 MHz | [RT58x](rt58x.md) |
| RT582 | Cortex-M3 | 1 MB | 928 KB | 144 KB | 32 / 48 / 64 MHz | [RT58x](rt58x.md) |
| RT583 | Cortex-M3 | 2 MB | 1952 KB | 144 KB | 32 / 48 / 64 MHz | [RT58x](rt58x.md) |
| RT584H | Cortex-M33 | 2 MB | 1920 KB | 192 KB | 32 / 48 / 64 MHz | [RT584](rt584.md) |
| RT584L | Cortex-M33 | 2 MB | 1920 KB | 192 KB | 32 / 48 / 64 MHz | [RT584](rt584.md) |
| RT584HA4 | Cortex-M33 | 4 MB | 1984 KB | 192 KB | 32 / 48 / 64 MHz | [RT584](rt584.md) |
| RT584LC4 | Cortex-M33 | 4 MB | 1984 KB | 192 KB | 32 / 48 / 64 MHz | [RT584](rt584.md) |
| RF1301 | Cortex-M33 | 1 MB | 896 KB | 192 KB | 32 / 48 / 64 MHz | [RT584](rt584.md) |

- **App 區**是應用程式映像可用的空間，其餘 Flash 放 bootloader、OTA bank 與 MP sector。見 [Flash 配置](../sdk/SDK_Overview/Flash_Layout_Overview.md)。
- **RAM** 是應用程式 linker script 使用的 SRAM 總量。FreeRTOS heap 是扣掉 `.data`、`.bss` 與 2 KB main stack 後剩下的全部 — 見 [RAM 與 heap](#ram-heap)。
- **系統時脈**由 `system_mcu.c` 的 `SET_SYS_CLK` 選擇。

## RAM 與 heap { #ram-heap }

SDK 把靜態資料用剩的 RAM 全部給 FreeRTOS heap（heap_5）：

```
heap 大小 = RAM − .data − .bss − main stack
```

- `FreeRTOSConfig.h` 的 `configTOTAL_HEAP_SIZE` **沒有作用**，改它不會改變 heap。
- 宣告大的靜態 buffer 會讓 heap 變小。編譯照樣成功，要到執行時 malloc 才會失敗。
- 要知道這次編譯的 heap 大小，看 `.map` 檔裡的 `_heap_size`。

## GPIO

見 [各晶片 GPIO 可用腳位](../sdk/SDK_Overview/pin_out.md)。
