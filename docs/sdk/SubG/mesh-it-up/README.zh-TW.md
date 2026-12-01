# Mesh It Up (MIU) SDK 概覽 { #mesh-it-up-miu-sdk-overview }

本文件提供 **Mesh It Up (MIU) SDK** 的高階概覽，涵蓋其核心功能、底層架構，以及 MIU 所支援的獨特 Sub-GHz 網路特性。

---

## 1. 核心功能與目標 { #1-core-features-and-objectives }

**Mesh It Up (MIU)** 是以 **[OpenThread](https://openthread.io/guides/thread-primer) over Sub-GHz** 為基礎的開發 SDK，旨在協助開發人員快速建構長距離、低功耗的**多躍點（multi-hop）mesh 網路**解決方案。

### MIU 主要技術亮點： { #key-miu-technological-highlights }

* **長距離 Sub-GHz 支援：** 支援全球 Sub-GHz 頻段（例如 **433、470、868、915 MHz**），提供更佳的涵蓋範圍與傳輸距離。
* **彈性的 Data Rate：** 支援多種 data rate（**50、100、150、200、250、300 kbps**），可在效能與距離之間取得最佳平衡。
* **Over-the-Air (OTA) 更新：** 提供自行開發的 **OTA** 解決方案，讓已部署的產品能無縫進行遠端韌體更新。

MIU 是智慧電表、工業物聯網（IIoT）及其他需要**長距離、可靠 mesh 網路**之應用情境的理想選擇。

---

## 2. SDK 架構與元件深入說明 { #2-in-depth-sdk-architecture-and-components }

MIU SDK 採用嚴謹的模組化結構，明確劃分為**元件層（Components Layer）**與**應用範例層（Application Examples Layer）**。

### 圖 1：MIU SDK 分層架構 { #figure-1-miu-sdk-layered-architecture }
![MIU SDK 架構](picture/miu_protocol_stack.jpg)

### 2.1 核心元件層 { #21-core-components-layer }

這些元件位於 `components/network/mesh-it-up/`，構成 MIU 網路功能的**核心實作與基礎架構**：

| 元件名稱 | 說明與核心功能 |
| :--- | :--- |
| **`miu-openthread`** | **OpenThread 協定堆疊的核心實作。** 包含所有標準 Thread 網路邏輯與 API。 |
| **`HOSAL Abstraction Layer`** | **硬體／作業系統抽象層（HOSAL）。** 讓應用程式邏輯能快速移植並切換於不同的 **RT58x 系列 IC**，簡化跨平台相容性。 |
| **`miu-port`** | **平台介面層（Bridge）。** 作為關鍵橋接層，將 OpenThread 核心直接連接至底層 HOSAL 抽象層，並管理 RF、計時器及其他底層驅動程式的介面。 |

### 2.2 應用範例層 { #22-application-examples-layer }

這些範例位於 `examples/sub-g/mesh-it-up/`，提供預先編譯的應用程式，示範如何使用核心元件：

| 裝置名稱 | Thread 類型 | 說明 | 對應文件 |
| :--- | :--- | :--- | :--- |
| **`miu-ftd`** | FTD (Router) | **Full Thread Device。** 持續運作的節點，可擔任 Leader 或 Router，構成網路骨幹。 | [`miu-ftd-guide.md`](example/miu-ftd-guide.md) |
| **`miu-mtd`** | MTD (Child) | **Minimal Thread Device。** 低功耗節點，依賴 parent router，並定期喚醒以傳送或接收資料。 | [`miu-mtd-guide.md`](example/miu-mtd-guide.md) |
| **`miu-sniffer`** | RCP / Sniffer | Radio Co-Processor（RCP）。專門用於**擷取與分析**空中傳輸的 Sub-GHz 網路封包，以進行診斷。 | [`miu-sniffer-guide.md`](example/miu-sniffer-guide.md)|

---

## 3. 相關資源與後續步驟 { #3-related-resources-and-next-steps }

### 延伸閱讀（文件連結位於 `docs/SubG/mesh-it-up/` 資料夾內） { #further-reading-document-links-are-within-the-docssubgmesh-it-up-folder }

* [`Quick-start.md`](Quick-start.md)：逐步說明如何設定開發環境、編譯並執行您的第一個 MIU 範例。
* **範例指南：** [`miu-ftd-guide.md`](example/miu-ftd-guide.md)、[`miu-mtd-guide.md`](example/miu-mtd-guide.md)、[`miu-sniffer-guide.md`](example/miu-sniffer-guide.md)
* **OTA 指南：** [`OTA-guide.md`](OTA-guide.md)：OTA 設計與操作說明。
* [`topology-guide.md`](topology-guide.md)：使用 MiuTool 掃描運作中的 mesh——拓樸圖、連結品質、逐裝置 ping，以及 CSV/PNG 匯出。

### 外部資源 { #external-resources }

* [OpenThread 官方文件](https://openthread.io/)
* [OpenThread GitHub 儲存庫](https://github.com/openthread/openthread)