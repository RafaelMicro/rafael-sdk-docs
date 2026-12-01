# Chip Overview

| Chip | Core | Flash | App area | RAM | System clock | Page |
|---|---|---|---|---|---|---|
| RT581 | Cortex-M3 | 1 MB | 928 KB | 144 KB | 32 / 48 / 64 MHz | [RT58x](rt58x.md) |
| RT582 | Cortex-M3 | 1 MB | 928 KB | 144 KB | 32 / 48 / 64 MHz | [RT58x](rt58x.md) |
| RT583 | Cortex-M3 | 2 MB | 1952 KB | 144 KB | 32 / 48 / 64 MHz | [RT58x](rt58x.md) |
| RT584H | Cortex-M33 | 2 MB | 1920 KB | 192 KB | 32 / 48 / 64 MHz | [RT584](rt584.md) |
| RT584L | Cortex-M33 | 2 MB | 1920 KB | 192 KB | 32 / 48 / 64 MHz | [RT584](rt584.md) |
| RT584HA4 | Cortex-M33 | 4 MB | 1984 KB | 192 KB | 32 / 48 / 64 MHz | [RT584](rt584.md) |
| RF1301 | Cortex-M33 | 1 MB | 896 KB | 192 KB | 32 / 48 / 64 MHz | [RF1301](rf1301.md) |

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
