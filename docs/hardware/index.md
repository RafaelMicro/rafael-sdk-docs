# Choose a Chip

What are you building? Pick one or more technologies. The chips that support all of them stay lit.

<div class="tech-picker" data-interactive markdown>

<div class="tech-row" data-band="2.4 GHz" markdown>

[:material-bluetooth: Bluetooth LE](#){ .tech data-tech="ble" role="button" }
[:material-lightbulb-group: Bluetooth Mesh](#){ .tech data-tech="mesh" role="button" }
[:material-zigbee: Zigbee](#){ .tech data-tech="zigbee" role="button" }
[:material-hexagon-multiple-outline: Thread](#){ .tech data-tech="thread" role="button" }
[:material-home-automation: Matter](#){ .tech data-tech="matter" role="button" }

</div>

<div class="tech-row" data-band="Sub-GHz" markdown>

[:material-radio-tower: Custom protocol](#){ .tech data-tech="subg" role="button" }
[:material-hexagon-multiple-outline: Thread mesh (Mesh It Up)](#){ .tech data-tech="miu" role="button" }

</div>

</div>

<p class="chip-status" data-none="All {total} chips. Pick a technology to narrow down." data-some="{n} of {total} chips match." data-zero="No single chip supports all of these."></p>

<div class="chip-grid">
  <a class="chip-card" href="rt58x.html" data-tech="ble mesh zigbee thread subg miu">
    <span class="core">M3</span><span class="name">RT581</span>
    <span class="mem">1 MB flash · 144 KB RAM</span>
    <span class="tags"><span class="band">2.4 GHz</span><span data-tech="ble">BLE</span><span data-tech="mesh">Mesh</span><span data-tech="zigbee">Zigbee</span><span data-tech="thread">Thread</span></span><span class="tags"><span class="band">Sub-GHz</span><span data-tech="subg">Custom protocol</span><span data-tech="miu">Mesh It Up</span></span>
    <span class="note">2.4 GHz multiprotocol plus Sub-GHz</span>
  </a>
  <a class="chip-card" href="rt58x.html" data-tech="ble mesh zigbee thread">
    <span class="core">M3</span><span class="name">RT582</span>
    <span class="mem">1 MB flash · 144 KB RAM</span>
    <span class="tags"><span class="band">2.4 GHz</span><span data-tech="ble">BLE</span><span data-tech="mesh">Mesh</span><span data-tech="zigbee">Zigbee</span><span data-tech="thread">Thread</span></span>
    <span class="note">2.4 GHz multi-protocol</span>
  </a>
  <a class="chip-card" href="rt58x.html" data-tech="ble mesh zigbee thread matter">
    <span class="core">M3</span><span class="name">RT583</span>
    <span class="mem">2 MB flash · 144 KB RAM</span>
    <span class="tags"><span class="band">2.4 GHz</span><span data-tech="ble">BLE</span><span data-tech="mesh">Mesh</span><span data-tech="zigbee">Zigbee</span><span data-tech="thread">Thread</span><span data-tech="matter">Matter</span></span>
    <span class="note">RT582 with 2 MB flash</span>
  </a>
  <a class="chip-card" href="rt584.html" data-tech="ble mesh zigbee thread matter">
    <span class="core m33">M33</span><span class="name">RT584H</span>
    <span class="mem">2 MB flash · 192 KB RAM</span>
    <span class="tags"><span class="band">2.4 GHz</span><span data-tech="ble">BLE</span><span data-tech="mesh">Mesh</span><span data-tech="zigbee">Zigbee</span><span data-tech="thread">Thread</span><span data-tech="matter">Matter</span></span>
    <span class="note">5x5 package · Secure Boot</span>
  </a>
  <a class="chip-card" href="rt584.html" data-tech="ble mesh zigbee thread matter">
    <span class="core m33">M33</span><span class="name">RT584L</span>
    <span class="mem">2 MB flash · 192 KB RAM</span>
    <span class="tags"><span class="band">2.4 GHz</span><span data-tech="ble">BLE</span><span data-tech="mesh">Mesh</span><span data-tech="zigbee">Zigbee</span><span data-tech="thread">Thread</span><span data-tech="matter">Matter</span></span>
    <span class="note">4x4 package · Secure Boot</span>
  </a>
  <a class="chip-card" href="rt584.html" data-tech="ble mesh zigbee thread matter">
    <span class="core m33">M33</span><span class="name">RT584HA4</span>
    <span class="mem">4 MB flash · 192 KB RAM</span>
    <span class="tags"><span class="band">2.4 GHz</span><span data-tech="ble">BLE</span><span data-tech="mesh">Mesh</span><span data-tech="zigbee">Zigbee</span><span data-tech="thread">Thread</span><span data-tech="matter">Matter</span></span>
    <span class="note">RT584H with 4 MB flash</span>
  </a>
  <a class="chip-card" href="rt584.html" data-tech="ble mesh zigbee thread matter">
    <span class="core m33">M33</span><span class="name">RT584LC4</span>
    <span class="mem">4 MB flash · 192 KB RAM</span>
    <span class="tags"><span class="band">2.4 GHz</span><span data-tech="ble">BLE</span><span data-tech="mesh">Mesh</span><span data-tech="zigbee">Zigbee</span><span data-tech="thread">Thread</span><span data-tech="matter">Matter</span></span>
    <span class="note">RT584L with 4 MB flash</span>
  </a>
  <a class="chip-card" href="rt584.html" data-tech="subg miu">
    <span class="core m33">M33</span><span class="name">RF1301</span>
    <span class="mem">1 MB flash · 192 KB RAM</span>
    <span class="tags"><span class="band">Sub-GHz</span><span data-tech="subg">Custom protocol</span><span data-tech="miu">Mesh It Up</span></span>
    <span class="note">Sub-GHz only: custom protocol, or Thread mesh (Mesh It Up)</span>
  </a>
</div>

<p class="tech-hint">Pick a technology above to see which example to start from and which guide to read.</p>

<div class="tech-starts" markdown>

<div class="tech-start" data-tech="ble" markdown>

:material-bluetooth: Bluetooth LE

Sensors, wearables, remote controls (HID), electronic shelf labels.

Example: `examples/bluetooth-le/peripheral/periph-trsp`

[Open the BLE User Guide →](../sdk/BLE/RT58x_BLE_SDK_User_Guide.md){ .md-button .md-button--primary }

</div>

<div class="tech-start" data-tech="mesh" markdown>

:material-lightbulb-group: Bluetooth Mesh

Lighting control and building networks that phones can provision.

Example: `examples/bluetooth-le/mesh/lightness-trsp`

[Open the BLE Mesh Application Guide →](../sdk/BLE/RT58x_BLE_Mesh_SDK_Application_Guide.md){ .md-button .md-button--primary }

</div>

<div class="tech-start" data-tech="zigbee" markdown>

:material-zigbee: Zigbee

Lights, switches, smart plugs, door locks, sensors, gateways.

Example: `examples/zigbee/lighting-app`

[Open the Zigbee Application Note →](../sdk/Zigbee/zigbee_application_note.md){ .md-button .md-button--primary }

</div>

<div class="tech-start" data-tech="thread" markdown>

:material-hexagon-multiple-outline: Thread

Thread on 2.4 GHz. The SDK provides CLI examples only, for use with Matter and OTBR (OpenThread Border Router).

Examples: `examples/thread/ot-cli-ftd`, `examples/thread/ot-cli-ncp`

For a Sub-GHz Thread mesh, pick Mesh It Up in the Sub-GHz row.

[Open the Thread User Guide →](../sdk/Thread/Thread_User_Guid.md){ .md-button .md-button--primary }

</div>

<div class="tech-start" data-tech="subg" markdown>

:material-radio-tower: Sub-GHz custom protocol

Long range and through floors: metering, alarms, remote control.

Example: `examples/sub-g/subg-trx`

[Open the Sub-GHz Overview →](../sdk/SubG/README.md){ .md-button .md-button--primary }

</div>

<div class="tech-start" data-tech="miu" markdown>

:material-hexagon-multiple-outline: Mesh It Up (Sub-GHz Thread)

Rafael's customized Sub-GHz Thread, based on OpenThread, on RT581 and RF1301.

Example: `examples/sub-g/mesh-it-up/miu-ftd` (router) or `examples/sub-g/mesh-it-up/miu-mtd` (low-power end device)

[Open the Mesh It Up Overview →](../sdk/SubG/mesh-it-up/README.md){ .md-button .md-button--primary }

</div>

<div class="tech-start" data-tech="matter" markdown>

:material-home-automation: Matter

Smart home devices that work across ecosystems.

Matter is not in this SDK. RT583, RT584H, RT584L, RT584HA4 and RT584LC4 use the separate Rafael Matter SDK.

[Go to Rafael Matter SDK ↗](https://github.com/RafaelMicro/Rafael_Matter_SDK){ .md-button .md-button--primary }

</div>

</div>

New to the SDK? Start with [Set up the SDK](../sdk/SDK_Setup/sdk_setup.md) and [Build and flash Hello World](../sdk/SDK_Setup/sdk_build_examples.md).

??? info "All technologies by chip (table)"

    | Technology | RT581 | RT582 | RT583 | RT584H / RT584L | RT584HA4 / RT584LC4 | RF1301 |
    |---|:-:|:-:|:-:|:-:|:-:|:-:|
    | Bluetooth LE | ✓ | ✓ | ✓ | ✓ | ✓ | — |
    | Bluetooth Mesh | ✓ | ✓ | ✓ | ✓ | ✓ | — |
    | Zigbee | ✓ | ✓ | ✓ | ✓ | ✓ | — |
    | Thread (2.4 GHz) | ✓ | ✓ | ✓ | ✓ | ✓ | — |
    | Mesh It Up (customized Sub-GHz Thread) | ✓ | — | — | — | — | ✓ |
    | Sub-GHz custom protocol | ✓ | — | — | — | — | ✓ |
    | Matter ([separate SDK](https://github.com/RafaelMicro/Rafael_Matter_SDK)) | — | — | ✓ | ✓ | ✓ | — |

    ✓ means the chip supports it.

## Choosing within a family

- **RT581 or RT582:** both have 1 MB flash. RT581 adds Sub-GHz.
- **RT582 or RT583:** same features. RT583 has 2 MB flash for larger applications.
- **RT58x or RT584:** RT584 has a Cortex-M33, 192 KB RAM, 2 MB or 4 MB flash and Secure Boot. Choose it for new designs that need more memory or Secure Boot.
- **RT584H or RT584L:** RT584H comes in a 5x5 package, RT584L in a 4x4 package.
- **2 MB or 4 MB:** RT584HA4 and RT584LC4 are the 4 MB versions of RT584H and RT584L.
- **RF1301:** Sub-GHz only, 1 MB flash.


## Specifications

| Chip | Core | Flash | App area | RAM | System clock | Page |
|---|---|---|---|---|---|---|
| RT581 | Cortex-M3 | 1 MB | 928 KB | 144 KB | 32 / 48 / 64 MHz | [RT58x](rt58x.md) |
| RT582 | Cortex-M3 | 1 MB | 928 KB | 144 KB | 32 / 48 / 64 MHz | [RT58x](rt58x.md) |
| RT583 | Cortex-M3 | 2 MB | 1952 KB | 144 KB | 32 / 48 / 64 MHz | [RT58x](rt58x.md) |
| RT584H | Cortex-M33 | 2 MB | 1920 KB | 192 KB | 32 / 48 / 64 MHz | [RT584](rt584.md) |
| RT584L | Cortex-M33 | 2 MB | 1920 KB | 192 KB | 32 / 48 / 64 MHz | [RT584](rt584.md) |
| RT584HA4 | Cortex-M33 | 4 MB | 1984 KB | 192 KB | 32 / 48 / 64 MHz | [RT584](rt584.md) |
| RT584LC4 | Cortex-M33 | 4 MB | 1984 KB | 192 KB | 32 / 48 / 64 MHz | [RT584](rt584.md) |
| RF1301 | Cortex-M33 | 1 MB | 896 KB | 192 KB | 32 / 48 / 64 MHz | [RT584](rt584.md) |

- **App area** is the space your application image can use. The rest of the flash holds the bootloader, the OTA bank and the MP sector. See [Flash layout](../sdk/SDK_Overview/Flash_Layout_Overview.md).
- **RAM** is the total SRAM the application linker script uses. The FreeRTOS heap is whatever RAM is left after `.data`, `.bss` and the 2 KB main stack — see [RAM and heap](#ram-and-heap).
- **System clock** is selected with `SET_SYS_CLK` in `system_mcu.c`.

## RAM and heap

The SDK gives all RAM left after static data to the FreeRTOS heap (heap_5):

```
heap size = RAM − .data − .bss − main stack
```

- `configTOTAL_HEAP_SIZE` in `FreeRTOSConfig.h` is **not used**. Changing it does not change the heap.
- A large static buffer makes the heap smaller. The build still succeeds; an allocation fails at run time.
- To check the heap of your build, read `_heap_size` from the `.map` file.

## GPIO

See [GPIO availability by chip](../sdk/SDK_Overview/pin_out.md).
