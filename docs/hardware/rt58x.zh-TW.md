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
| 封裝 | 待補 | QFN 5x5 40-pin | 待補 |
| Linker script | `rt582.ld` | `rt582.ld` | `rt583.ld` |

!!! warning "待補"
    - RT581、RT583 的封裝。
    - 工作電壓、電流、RF 發射功率與接收靈敏度（datasheet）。
    - Datasheet 下載連結。

## GPIO 與腳位功能

RT582，QFN 5x5 40-pin：

![RT582 腳位功能](img/RT58x_PinOut.jpg)

- UART0（console）在 GPIO16（RX）/ GPIO17（TX）。
- SWD 在專用的 SWCLK / SWDIO 腳。

!!! danger "資料衝突 — 請確認"
    上圖只列 24 支 GPIO（GPIO0–9、14–17、20–23、28–31）。
    [GPIO 可用腳位](../sdk/SDK_Overview/pin_out.md)卻標示 RT581/RT582/RT583 的 32 支 GPIO 全部可用。

## 相關文件

- [Flash 配置](../sdk/SDK_Overview/Flash_Layout_Overview.md)
- [Bootloader 與 FOTA](../sdk/Fota/RT58x_Bootloader_FOTA_Guide.md)
