# RT58x（RT581 / RT582 / RT583）

## 主要規格

| 項目 | RT581 | RT582 | RT583 |
|---|---|---|---|
| 核心 | Cortex-M3 | Cortex-M3 | Cortex-M3 |
| Flash | 1 MB | 1 MB | 2 MB |
| App 區 | 928 KB | 928 KB | 1952 KB |
| Bootloader | 32 KB | 32 KB | 32 KB |
| RAM | 144 KB | 144 KB | 144 KB |
| 系統時脈 | 32 / 48 / 64 MHz，預設 48 MHz | 同左 | 同左 |
| Linker script | `rt582.ld` | `rt582.ld` | `rt583.ld` |

RT582 封裝：QFN 5x5 40-pin。


## GPIO 與腳位功能

腳位多工表、console UART 與 SWD 腳位見 [RT582 腳位功能](../sdk/SDK_Overview/pin_out.md#rt582-pin-functions)。

## 相關文件

- [Flash 配置](../sdk/SDK_Overview/Flash_Layout_Overview.md)
- [Bootloader 與 FOTA](../sdk/Fota/RT58x_Bootloader_FOTA_Guide.md)
