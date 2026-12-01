# 晶片總覽

| 晶片 | 核心 | Flash | App 區 | RAM | 系統時脈 | 頁面 |
|---|---|---|---|---|---|---|
| RT581 | Cortex-M3 | 1 MB | 928 KB | 144 KB | 32 / 48 / 64 MHz | [RT58x](rt58x.md) |
| RT582 | Cortex-M3 | 1 MB | 928 KB | 144 KB | 32 / 48 / 64 MHz | [RT58x](rt58x.md) |
| RT583 | Cortex-M3 | 2 MB | 1952 KB | 144 KB | 32 / 48 / 64 MHz | [RT58x](rt58x.md) |
| RT584H | Cortex-M33 | 2 MB | 1920 KB | 192 KB | 32 / 48 / 64 MHz | [RT584](rt584.md) |
| RT584L | Cortex-M33 | 2 MB | 1920 KB | 192 KB | 32 / 48 / 64 MHz | [RT584](rt584.md) |
| RT584HA4 | Cortex-M33 | 4 MB | 1984 KB | 192 KB | 32 / 48 / 64 MHz | [RT584](rt584.md) |
| RF1301 | Cortex-M33 | 1 MB | 896 KB | 192 KB | 32 / 48 / 64 MHz | [RF1301](rf1301.md) |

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
