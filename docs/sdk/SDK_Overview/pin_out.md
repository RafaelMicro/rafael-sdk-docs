# RT581/RT582/RT583/RF1301/RT584H/RT584L GPIO Pinout Table

> ✅ = Pin available  ❌ = Pin not available

---

| GPIO | (RT581/RT582/RT583) | RF1301 | RT584H | RT584L |
|------|-------|--------|--------|--------|
| GPIO0  | ✅ | ✅ | ✅ | ✅ |
| GPIO1  | ✅ | ✅ | ✅ | ✅ |
| GPIO2  | ✅ | ❌ | ✅ | ❌ |
| GPIO3  | ✅ | ❌ | ✅ | ❌ |
| GPIO4  | ✅ | ✅ | ✅ | ✅ |
| GPIO5  | ✅ | ✅ | ✅ | ✅ |
| GPIO6  | ✅ | ✅ | ✅ | ✅ |
| GPIO7  | ✅ | ✅ | ✅ | ✅ |
| GPIO8  | ✅ | ✅ | ✅ | ✅ |
| GPIO9  | ✅ | ✅ | ✅ | ✅ |
| GPIO10 | ✅ | ✅ | ✅ | ✅ |
| GPIO11 | ✅ | ✅ | ✅ | ✅ |
| GPIO12 | ✅ | ❌ | ❌ | ❌ |
| GPIO13 | ✅ | ❌ | ❌ | ❌ |
| GPIO14 | ✅ | ✅ | ✅ | ❌ |
| GPIO15 | ✅ | ✅ | ✅ | ❌ |
| GPIO16 | ✅ | ✅ | ✅ | ✅ |
| GPIO17 | ✅ | ✅ | ✅ | ✅ |
| GPIO18 | ✅ | ❌ | ❌ | ❌ |
| GPIO19 | ✅ | ❌ | ❌ | ❌ |
| GPIO20 | ✅ | ✅ | ✅ | ✅ |
| GPIO21 | ✅ | ✅ | ✅ | ✅ |
| GPIO22 | ✅ | ✅ | ✅ | ❌ |
| GPIO23 | ✅ | ✅ | ✅ | ❌ |
| GPIO24 | ✅ | ❌ | ❌ | ❌ |
| GPIO25 | ✅ | ❌ | ❌ | ❌ |
| GPIO26 | ✅ | ❌ | ✅ | ❌ |
| GPIO27 | ✅ | ❌ | ❌ | ❌ |
| GPIO28 | ✅ | ✅ | ✅ | ✅ |
| GPIO29 | ✅ | ✅ | ✅ | ✅ |
| GPIO30 | ✅ | ✅ | ✅ | ❌ |
| GPIO31 | ✅ | ✅ | ✅ | ❌ |

---

## RT582 pin functions

RT582, QFN 5x5 40-pin. Every GPIO below can also be set to open-drain.

| Pin | Default | QSPI0 | QSPI0 CSN | QSPI1 | UART | I2C | PWM | I2S |
|---|---|---|---|---|---|---|---|---|
| GPIO0 | GPIO0 |  | SPI0_CSN1/2/3 |  |  |  |  | I2S0_BCK |
| GPIO1 | GPIO1 |  | SPI0_CSN1/2/3 |  |  |  |  | I2S0_WCK |
| GPIO2 | GPIO2 |  | SPI0_CSN1/2/3 |  |  |  |  | I2S0_SDO |
| GPIO3 | GPIO3 |  | SPI0_CSN1/2/3 |  |  |  |  | I2S0_SDI |
| GPIO4 | GPIO4 | SPI0_SDATA2 |  |  | UART1_TX |  |  | I2S0_MCLK |
| GPIO5 | GPIO5 | SPI0_SDATA3 |  |  | UART1_RX |  |  | I2S0_MCLK |
| GPIO6 | GPIO6 | SPI0_SCLK |  |  | UART2_TX |  |  |  |
| GPIO7 | GPIO7 | SPI0_CSN0 |  |  | UART2_RX |  |  |  |
| GPIO8 | GPIO8 | SPI0_SDATA0 |  |  |  |  | PWM0 |  |
| GPIO9 | GPIO9 | SPI0_SDATA1 |  |  |  |  | PWM1 |  |
| GPIO14 | GPIO14 | SPI0_SDATA2 |  | SPI1_SDATA2 | UART1_RTSN |  | PWM2 |  |
| GPIO15 | GPIO15 | SPI0_SDATA3 |  | SPI1_SDATA3 | UART1_CTSN |  | PWM3 |  |
| GPIO16 | UART0_RX |  |  |  |  |  |  |  |
| GPIO17 | UART0_TX |  |  |  |  |  |  |  |
| GPIO20 | GPIO20 |  |  |  | UART1_RTSN | SCL | PWM0/1/2/3/4 |  |
| GPIO21 | GPIO21 |  |  |  | UART1_CTSN | SDA | PWM0/1/2/3/4 |  |
| GPIO22 | GPIO22 |  |  |  |  | SCL | PWM0/1/2/3/4 |  |
| GPIO23 | GPIO23 |  |  |  |  | SDA | PWM0/1/2/3/4 |  |
| GPIO28 (AIO4) | GPIO28 | SPI0_SCLK |  | SPI1_SCLK | UART1_TX |  |  |  |
| GPIO29 (AIO5) | GPIO29 | SPI0_CSN0 |  | SPI1_CSN | UART1_RX |  |  |  |
| GPIO30 (AIO6) | GPIO30 | SPI0_SDATA0 |  | SPI1_SDATA0 | UART2_TX |  |  |  |
| GPIO31 (AIO7) | GPIO31 | SPI0_SDATA1 |  | SPI1_SDATA1 | UART2_RX |  |  |  |
| SWCLK | SWCLK |  |  |  |  |  |  |  |
| SWDIO | SWDIO |  |  |  |  |  |  |  |

- UART0 (console) is on GPIO16 (RX) / GPIO17 (TX).
- SWD is on the dedicated SWCLK / SWDIO pins.
- The table lists 24 GPIOs; the availability table above marks all 32 as available. Please confirm which is right.

---

## RT584 / RF1301 pin functions

| GPIO | RF1301 | RT584H (5x5) | RT584L (4x4) | Boot strap | AIO | Default |
|---|---|---|---|---|---|---|
| GPIO0 | ✅ | ✅ | ✅ |  |  | GPIO0 |
| GPIO1 | ✅ | ✅ | ✅ |  |  | GPIO1 |
| GPIO2 | ❌ | ✅ | ❌ |  |  | GPIO2 |
| GPIO3 | ❌ | ✅ | ❌ |  |  | GPIO3 |
| GPIO4 | ✅ | ✅ | ✅ |  |  | GPIO4 |
| GPIO5 | ✅ | ✅ | ✅ |  |  | GPIO5 |
| GPIO6 | ✅ | ✅ | ✅ |  |  | GPIO6 |
| GPIO7 | ✅ | ✅ | ✅ |  |  | GPIO7 |
| GPIO8 | ✅ | ✅ | ✅ |  |  | GPIO8 |
| GPIO9 | ✅ | ✅ | ✅ |  |  | GPIO9 |
| GPIO10 | ✅ | ✅ | ✅ |  |  | SWCLK |
| GPIO11 | ✅ | ✅ | ✅ |  |  | SWDIO |
| GPIO14 | ✅ | ✅ | ❌ |  |  | GPIO14 |
| GPIO15 | ✅ | ✅ | ❌ |  |  | GPIO15 |
| GPIO16 | ✅ | ✅ | ✅ |  |  | UART0_RX |
| GPIO17 | ✅ | ✅ | ✅ | ✅ |  | UART0_TX |
| GPIO20 | ✅ | ✅ | ✅ | ✅ |  | GPIO20 |
| GPIO21 | ✅ | ✅ | ✅ | ✅ | AIO0 | GPIO21 |
| GPIO22 | ✅ | ✅ | ❌ |  | AIO1 | GPIO22 |
| GPIO23 | ✅ | ✅ | ❌ |  | AIO2 | GPIO23 |
| GPIO26 | ❌ | ⚠️ | ❌ |  |  | GPIO26 |
| GPIO28 | ✅ | ✅ | ✅ |  | AIO4 | GPIO28 |
| GPIO29 | ✅ | ✅ | ✅ |  | AIO5 | GPIO29 |
| GPIO30 | ✅ | ✅ | ❌ |  | AIO6 | GPIO30 |
| GPIO31 | ✅ | ✅ | ❌ |  | AIO7 | GPIO31 |

- UART0 (console) is on GPIO16 (RX) / GPIO17 (TX).
- SWD is on GPIO10 (SWCLK) / GPIO11 (SWDIO).
- GPIO17, GPIO20 and GPIO21 are boot-strap pins.
- GPIO26 (⚠️): the chip pin-function table marks it unavailable on every RT584 package, but the availability table above marks it available on RT584H. Please confirm.
