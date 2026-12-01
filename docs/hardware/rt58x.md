# RT58x (RT581 / RT582 / RT583)

## Key specs

| Item | RT581 | RT582 | RT583 |
|---|---|---|---|
| Core | Cortex-M3 | Cortex-M3 | Cortex-M3 |
| Flash | 1 MB | 1 MB | 2 MB |
| App area | 928 KB | 928 KB | 1952 KB |
| Bootloader | 32 KB | 32 KB | 32 KB |
| RAM | 144 KB | 144 KB | 144 KB |
| System clock | 32 / 48 / 64 MHz, default 48 MHz | same | same |
| Package | TODO | QFN 5x5 40-pin | TODO |
| Linker script | `rt582.ld` | `rt582.ld` | `rt583.ld` |

!!! warning "TODO — needs input"
    - Package of RT581 and RT583.
    - Operating voltage, current consumption, RF TX power and sensitivity (datasheet).
    - Datasheet download link.

## GPIO and pin functions

RT582, QFN 5x5 40-pin:

![RT582 pin functions](img/RT58x_PinOut.jpg)

- UART0 (console) is on GPIO16 (RX) / GPIO17 (TX).
- SWD is on dedicated SWCLK / SWDIO pins.

!!! danger "Conflict — please confirm"
    The picture above lists 24 GPIOs (GPIO0–9, 14–17, 20–23, 28–31).
    [GPIO availability](../sdk/SDK_Overview/pin_out.md) marks all 32 GPIOs as available on RT581/RT582/RT583.

## Related

- [Flash layout](../sdk/SDK_Overview/Flash_Layout_Overview.md)
- [Bootloader & FOTA](../sdk/Fota/RT58x_Bootloader_FOTA_Guide.md)
