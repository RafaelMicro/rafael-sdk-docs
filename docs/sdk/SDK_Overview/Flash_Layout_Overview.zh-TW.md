# Flash 記憶體配置規格 { #flash-memory-layout-specification }

本文件定義 RT58x、RT584 與 RF1301 系列的 flash 記憶體配置，
將 flash 劃分為 Bootloader、Application 映像檔、保留資料（Reserved）與 MP Sector。

共有兩種配置：Basic Layout（單一映像檔）與 Application Layout（雙映像檔，供 OTA 使用）。

## 1. 配置總覽 { #1-layout-overview }

| 配置 | 說明 |
|---|---|
| **Basic Layout** | 單一映像檔，不支援 OTA，最為穩定。 |
| **Application Layout** | 雙映像檔（Primary 與 Secondary 兩個 bank），支援 OTA。 |

## Flash 基底位址 { #flash-base-address }

**RT581 / RT582 / RT583**（flash 基底 = `0x0000_0000`）

| Flash 大小 | 位址範圍 |
|---|---|
| 1 MB | `0x0000_0000` – `0x0010_0000` |
| 2 MB | `0x0000_0000` – `0x0020_0000` |

**RF1301 / RT584H / RT584L / RT584HA4**（flash 基底 = `0x1000_0000`）

| Flash 大小 | 位址範圍 |
|---|---|
| 1 MB | `0x1000_0000` – `0x1010_0000` |
| 2 MB | `0x1000_0000` – `0x1020_0000` |
| 4 MB | `0x1000_0000` – `0x1040_0000` |

# Part A. Basic Layout（單一映像檔） { #part-a-basic-layout-single-image }

## 2. 設計原則 { #2-design-principles }

- 僅有一個應用程式映像檔。
- MP Sector 為 64 KB，位於 flash 最上端。

## 3. Basic Layout — 容量配置 { #3-basic-layout-size-allocation }

### 1 MB 裝置 { #1-mb-devices }

| 平台 | Bootloader | Application | MP Sector |
|---|---|---|---|
| RT581 / RT582 | 32 KB | 928 KB | 64 KB |
| RF1301 | 64 KB | 896 KB | 64 KB |

### 2 MB 裝置 { #2-mb-devices }

| 平台 | Bootloader | Application | MP Sector |
|---|---|---|---|
| RT583 | 32 KB | 1952 KB | 64 KB |
| RT584H / RT584L | 64 KB | 1920 KB | 64 KB |

### 4 MB 裝置 { #4-mb-devices }

| 平台 | Bootloader | Application | MP Sector |
|---|---|---|---|
| RT584HA4 | 64 KB | 1984 KB | 64 KB |

⚠️ RT584HA4 有 flash 控制器的限制：位於 2 MB 界線（`0x10200000`）以上的程式碼無法
穩定執行。Application 區域以上其餘的 2048 KB 無法用來放置
程式碼，該空間改作何用，請見下方的 Part B。

# Part B. Application Layout（雙映像檔，OTA） { #part-b-application-layout-dual-image-ota }

## 4. 設計原則 { #4-design-principles }

- 包含一個 Primary bank 與一個 Secondary bank，bootloader 可從任一 bank 開機。
- 在 RT581/RT582、RF1301、RT583 與 RT584H/RT584L 上，Primary 與 Secondary 的大小一律相同，
  這讓 bootloader 可以在兩者之間自由切換。
- RT584HA4 打破了這種對稱性，請見下方警告。
- 2 MB 與 4 MB 的裝置也會在兩個 bank 之外額外保留 flash（請見 Reserved 欄位）。
- 所有裝置的 MP Sector 皆為 64 KB。

## 5. Application Layout — 容量配置 { #5-application-layout-size-allocation }

### 1 MB 裝置 { #1-mb-devices_1 }

| 平台 | Bootloader | Primary | Secondary | MP Sector |
|---|---|---|---|---|
| RT581 / RT582 | 32 KB | 464 KB | 464 KB | 64 KB |
| RF1301 | 64 KB | 448 KB | 448 KB | 64 KB |

### 2 MB 裝置 { #2-mb-devices_1 }

| 平台 | Bootloader | Primary | Secondary | Reserved | MP Sector |
|---|---|---|---|---|---|
| RT583 | 32 KB | 944 KB | 944 KB | 64 KB | 64 KB |
| RT584H / RT584L | 64 KB | 928 KB | 928 KB | 64 KB | 64 KB |

### 4 MB 裝置 { #4-mb-devices_1 }

| 平台 | Bootloader | Primary | Secondary | Reserved | MP Sector |
|---|---|---|---|---|---|
| RT584HA4 | 64 KB | 1984 KB | 1856 KB | 128 KB | 64 KB |

⚠️ **RT584HA4 上的 Primary 與 Secondary 大小不相同。** Primary（1984 KB）剛好結束於
2 MB 界線，flash 控制器無法穩定執行高於該位址的程式碼。Secondary
（1856 KB）作為 OTA 暫存空間使用，並不是第二個可直接開機的 bank。請勿將
Primary 的大小提高到超過 1984 KB。

## 6. MP Sector — 記憶體配置圖（64 KB） { #6-mp-sector-memory-map-64-kb }

兩個晶片系列的內部配置略有不同。

**RT581 / RT582 / RT583** — 沒有空隙：

```
 ╭────────────────────────────────────────╮ Base
 │ EFD — user key-value store (16 KB)     │
 ├────────────────────────────────────────┤
 │ Zigbee NVRAM (32 KB)                   │
 ├────────────────────────────────────────┤
 │ BLE bonding data (8 KB)                │
 ├────────────────────────────────────────┤
 │ Calibration data + MP Sector info (4 KB)│
 ╰────────────────────────────────────────╯ Top (end of flash)
```

**RT584H / RT584L / RT584HA4** — 在 Zigbee NVRAM 與 BLE bonding 之間有 4 KB 未使用的空隙：

```
 ╭────────────────────────────────────────╮ Base
 │ EFD — user key-value store (16 KB)     │
 ├────────────────────────────────────────┤
 │ Zigbee NVRAM (32 KB)                   │
 ├────────────────────────────────────────┤
 │ 4 KB gap (unused)                      │
 ├────────────────────────────────────────┤
 │ BLE bonding data (8 KB)                │
 ├────────────────────────────────────────┤
 │ Calibration data + MP Sector info (4 KB)│
 ╰────────────────────────────────────────╯ Top (end of flash)
```

在 RT584HA4 上，Zigbee NVRAM 為 64 KB，且不位於這個 64 KB 區塊內，而是位於 Part B
所述的 Reserved 區域。

- **EFD** — 16 KB 的 key-value 儲存區，用於一般設定。應用程式程式碼可直接使用。
  Thread 也將其設定儲存於此，而不是使用自己的 flash 區域。
- **Zigbee NVRAM** — 32 KB（RT584HA4 為 64 KB）。
- **BLE bonding data** — 8 KB。它剛好結束於為 MP Sector 保留的界線。
- **Calibration data + MP Sector info** — 合計 4 KB，位於 flash 最頂端。Calibration
  存放由量產工具寫入的 RF、石英震盪器與功率微調數值。MP Sector info
  是一個小型標頭：包含版本、大小，以及指向其他子區塊的指標。

## 備註 { #notes }

- 除了 RT584HA4 之外，所有晶片的 Primary 與 Secondary 大小皆相同。請見上方警告。
- Application Layout 支援 Zigbee、Thread、BLE 與 Matter 產品。

---
**文件類型**：Flash 記憶體配置規格
**平台**：RT581、RT582、RT583、RF1301、RT584H、RT584L、RT584HA4
