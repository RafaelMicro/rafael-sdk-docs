# Sub-GHz 範例總覽 { #sub-ghz-examples-overview }

本文件彙整 `examples/sub-g/` 資料夾下所有可用的 Sub-GHz 範例。這些範例展示 Rafael RT58x 平台上各種 Sub-GHz 通訊功能。

---

## 📂 目錄結構 { #directory-structure }

```
examples/sub-g/
├── subg-sample
├── subg-trx
├── subg-wake-on-radio
└── mesh-it-up/
    ├── miu-ftd/
    ├── miu-mtd/
    └── miu-sniffer/
```

---

## 📄 API 參考 { #api-reference }

- [RT58x RF Sub-G 使用指南](RT58x_RF_SubG_User_Guide.md) — SubG API 使用方式（V1.2），並附有新舊 API 對照表。

---

## 🔍 範例說明 { #example-descriptions }

| 範例目錄                  | 說明                                                                        | 更多資訊  |
|---------------------------|-----------------------------------------------------------------------------|-----------|
| `subg-sample`             | 最精簡的 Sub-GHz 收發範例，用於基本封包傳輸。                               | –         |
| `subg-trx`                | 雙向 Sub-GHz 收發器範例，示範雙向通訊。                                     | –         |
| `subg-wake-on-radio`      | 示範 wake-on-radio 低功耗 RX 喚醒功能。                                     | –         |
| `mesh-it-up/`             | 使用 MIU SDK、以 OpenThread 為基礎的 Thread Sub-GHz Mesh 網路。             | [MIU 使用指南](mesh-it-up/README.md) |

> 📌 注意：`mesh-it-up` 包含多種裝置角色範例：
> - `miu-ftd/` – Full Thread Device（FTD）範例
> - `miu-mtd/` – Minimal Thread Device（MTD）範例
> - `miu-sniffer/` – Radio Co-Processor / Sniffer 範例

---

## 📘 後續步驟 { #next-steps }

若要開始使用 mesh 網路，請閱讀：  
👉 [Mesh It Up 使用指南](mesh-it-up/README.md)

若要進行基本的 Sub-GHz 通訊測試，可嘗試：  
📌 [`subg-sample`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/sub-g/subg-sample)、[`subg-trx`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/sub-g/subg-trx)，或 [`subg-subg-wake-on-radio`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/sub-g/subg-wake-on-radio)

---
