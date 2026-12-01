# Thread 使用指南 { #thread-user-guide }

本文件概述 Thread SDK 的架構，並指引您查看不同 Thread 裝置角色的使用範例：

* [`ot-cli-ftd`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/thread/ot-cli-ftd)：Full Thread Device（完整 Thread 裝置）
* [`ot-cli-mtd`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/thread/ot-cli-mtd-sleep)：Minimal Thread Device（精簡 Thread 裝置）
* [`ot-cli-ncp`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/thread/ot-cli-ncp)：Network Co-Processor（網路協同處理器）

---

## 📘 什麼是 Thread？ { #what-is-thread }

[Thread](https://openthread.io/) 是一種低功耗、安全且以 IPv6 為基礎的無線 Mesh 網路協定，適用於 IoT 與智慧家庭應用。它支援自我修復的 Mesh 拓撲與低延遲通訊，即使在惡劣的 RF 環境下也能穩定運作。

---

## 🧱 SDK 架構概觀 { #sdk-architecture-overview }

Thread SDK 的 `examples/thread/` 目錄下通常包含以下範例應用程式：

```
examples/thread/
├── ot-cli-ftd/   # Full Thread Device example
├── ot-cli-mtd/   # Minimal Thread Device example
└── ot-cli-ncp/   # Network Co-Processor example
```

### Thread 裝置類型 { #thread-device-types }

| 類型 | 說明                                                                | 適用對象                                  |
| ---- | ------------------------------------------------------------------- | ----------------------------------------- |
| FTD  | Full Thread Device。可成為 Leader、Router 或 Child。持續運作（always-on）。 | 市電供電、持續連線的裝置   |
| MTD  | Minimal Thread Device。只能作為 Child。支援睡眠。          | 低功耗、電池供電的裝置                |
| NCP  | Network Co-Processor。由外部主機控制。                  | 主機／NCP 架構，例如 Linux 閘道器 |

---

## 🔍 ot-cli-ftd { #ot-cli-ftd }

`ot-cli-ftd` 是 Full Thread Device 範例，可作為 Leader、Router 或 Child 運作。它持續運作，適用於需要維持完整 Mesh 路由能力的裝置。

📄 完整使用指南：`examples/thread/ot-cli-ftd/README.md`

**注意：**

* 適合作為網路的根節點或路由節點。
* 不適合低功耗裝置。

---

## 💥 ot-cli-mtd { #ot-cli-mtd }

`ot-cli-mtd` 是 Minimal Thread Device 範例。MTD 專為低功耗、電池供電的裝置設計，只能作為 Child 節點。

📄 完整使用指南：`examples/thread/ot-cli-mtd-sleep/README.md`

**注意：**

* 使用 `ot pollperiod` 設定輪詢（polling）間隔。
* MTD 無法路由流量，須仰賴 FTD Router。

---

## 🔌 ot-cli-ncp { #ot-cli-ncp }

`ot-cli-ncp` 是 Network Co-Processor 範例，適用於 Thread 協定堆疊（stack）執行於獨立 MCU（NCP）上，並由主機系統透過 Spinel 協定控制的情況。

📄 完整使用指南：`examples/thread/ot-cli-ncp/README.md`

**注意：**

* 在主機端使用 `wpantund` 或 `pyspinel` 等工具與 NCP 通訊。
* 請確認主機與 NCP 之間的 UART/SPI 已正確設定。

### 系統架構圖 { #system-diagram }

```
+----------------+         UART/SPI         +----------------+
|   Host System  | <----------------------> |   NCP (RT58x)  |
|  (Linux/RTOS)  |      Spinel Protocol     |  ot-cli-ncp     |
+----------------+                          +----------------+
```

---

## 📌 相關資源 { #related-resources }

* [OpenThread CLI 參考文件](https://github.com/openthread/openthread/blob/main/src/cli/README.md)
* [OpenThread GitHub](https://github.com/openthread/openthread)
* [Thread 入門簡介](https://openthread.io/guides/thread-primer)
* [Spinel 協定](https://github.com/openthread/openthread/blob/main/src/lib/spinel)
