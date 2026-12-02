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

See [RT582 pin functions](../sdk/SDK_Overview/pin_out.md#rt582-pin-functions) for the pin multiplexing table, console UART and SWD pins.

## Related

- [Flash layout](../sdk/SDK_Overview/Flash_Layout_Overview.md)
- [Bootloader & FOTA](../sdk/Fota/RT58x_Bootloader_FOTA_Guide.md)
