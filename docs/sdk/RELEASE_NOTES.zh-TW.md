# Rafael-IoT-SDK 發行說明 { #rafael-iot-sdk-release-note }

![Date](https://img.shields.io/badge/Date-2026--11--09-green) ![Release](https://img.shields.io/badge/Release-v2.2.5-blue)

---

## 🆕 新功能 { #new-features }

### RF MCU 韌體 { #rf-mcu-firmware }
- RT584H / RT584L（MAC | PCI、BLE、Multi-protocol）與 RF1301（MAC | PCI）：韌體由 **v2.3.7** 更新至 **v2.4.0**
- RT582：rt569 韌體更新至 **v2.2.2**（Pure-MAC、Pure-BLE、Multi-protocol、MP FW）
- SQC 韌體：在 PDU 問題釐清之前，還原 scheduler 的變更
- host 與 RF MCU 之間的系統睡眠通知（LPM）
- 供 RF 測試使用的 RF Sleep command

### 平台／驅動程式 { #platform-drivers }
- 支援 OTA 映像檔簽章，並更新映像檔簽章 GUI
- 支援多種裝置的 Bootloader 設定
- 新增 flash ioctl `HOSAL_FLASH_GET_END_ADDR`
- 使用 RF radio 的 AES-CCM（RF Radio 版本），並附 CCM 效能比較範例
- 透過停用未使用的周邊來降低功耗
- 支援 user project，並可調整除錯腳本的 JTAG 速度

### BLE / BLE Mesh { #ble-ble-mesh }
- LESC 除錯模式 API `ble_cmd_lesc_debug_mode_set`
- BLE Mesh 函式庫更新（bearer ADV 啟用／停用狀態、adv 時序、network transmit / relay count 調校）
- 針對 377 bytes 資料傳輸調校 Transport layer 重傳參數
- 移除 BLE host 與 Mesh 中的低功耗管理 mask/unmask 呼叫

### Sub-G / Mesh-It-Up (MIU) { #sub-g-mesh-it-up-miu }
- MIU 支援 FSK 150K / 75K 資料速率，以及 868 MHz 250k channel 間隔
- MIU 在 OTA 中支援 ECDSA-P256 簽章映像檔
- MIU 針對 190 節點 Sub-G mesh 調校（MLE 與 MAC）
- MIU TX 功率設定，以及 sniffer TX 功率／RX 靈敏度
- MiuTool 由 V3.0 更新至 V3.1（mesh 診斷拓撲檢視）

### Zigbee { #zigbee }
- Zigbee OTA GUI 工具，支援壓縮／簽章的 OTA 映像檔
- Zigbee 工具套件拆分為 `ota_upload_tool`、`smarthome_app` 與 `zigbee_gateway_pc_tool`

---

## 🛠️ 編譯系統與工具 { #build-system-tools }
- 自動偵測預先編譯的函式庫（於 configure 時選擇原始碼編譯或預先編譯的 `.a`）
- 針對 SDK 函式庫採用嚴格的 include 相依性，並清除無用的 `#include`
- 支援含有空白字元的 SDK 路徑編譯
- Rafael IoT extension v0.3.51 與 extension 使用者指南
- MP Tool（RT58x v1.11.3、RT584 v2.1.8），ISP 工具更新
- OpenOCD 執行檔（Windows / Linux / macOS）更新以支援新的 RF1301 chip ID
- 更新 IOT Evaluation Tool、rf-labtest-tool 與 bootloader 預先編譯的執行檔（新增 RT584L 10 dBm rf-labtest 與 RT583 bootloader）
- 修正 POST_BUILD 註解（`\r\n`）造成 Linux 上 Ninja 失敗的問題
- RT584HA4 映像檔大小上限改為 flash 控制器的上限（1984 KB）

---

## 🐞 重要修正 { #notable-fixes }
- BLE bonding 重新連線失敗（LESC 隨機值全為零）
- 啟用 bonding 時 BLE host service 被解析兩次
- L2CAP SDU 重組的錯誤處理
- BLE Mesh scene store、configure model 與 lightness callback 的問題
- HCI command queue 大小餘裕
- Bootloader flash 覆寫／過度抹除，以及壓縮簽章映像檔的大小檢查
- Crypto API 缺少 clock enable、FreeRTOS mutex 錯誤，以及 curve25519 資源釋放
- AES-CCM 長度限制
- RT584 deep sleep（RF 未進入 deep sleep）與睡眠前的 system tick
- RF MCU 中斷啟用與低功耗模式處理
- GPIO 驅動程式 capture 問題、RT58x PWM 參數錯誤
- Zigbee gateway OTA 逾時與 OTA command
- MIU OTA 下載停滯與 OTA payload 對齊
- MIU OTA 在啟動 self-update 之前重建 bootinfo（正確讀取簽章長度）
- I2C slave 資料緩衝區改以 `pvPortMalloc` 配置
- `zigbee_platform.h` 中的 Zigbee 事件狀態值
- `partition.h` 的保留 RAM 檢查支援 weak symbol 覆寫

---

## 📖 文件 { #documentation }
- FOTA 指南、RF SubG 使用者指南、Multi-Protocol 應用指南、Zigbee gateway command 手冊、Platform Getting Started、SDK Application Overview 與 SDK Quick Started 已由 PDF 轉換為 Markdown
- 新增 Zigbee OTA 指南
- 新增 BLE 範例測試圖片（資料速率、ESL AP、HOGP）
- Rafael IoT SDK extension 使用者指南與設定文件

---

## 📡 協定支援 { #protocol-support }  
- Bluetooth Low Energy (BLE)  
- Zigbee  
- Mesh Networking  
- Sub-G 無線通訊  
---

## 🛠️ 開發者工具 { #developer-tools }  
- 支援外部除錯工具：  
  - **Rafael CMSIS-DAPLink**  
  - **SEGGER J-Link ICE**  

- 功能：  
  - 韌體燒錄  
  - 除錯  
  - 即時追蹤（Real-time trace）  

📷 **Rafael CMSIS-DAP**  
![Rafael CMSIS-DAP](SDK_Overview/picture/rafael-cmsis-dap.jpg)  

---
