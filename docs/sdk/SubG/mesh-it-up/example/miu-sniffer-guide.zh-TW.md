# miu-sniffer 範例 { #miu-sniffer-example }

## 1. 什麼是 miu-sniffer 範例？ { #1-what-is-the-miu-sniffer-example }

`miu-sniffer` 範例是以 OpenThread RCP（Radio Co-Processor）為基礎。在此範例中，它被用作 sniffer，用來擷取 Thread 網路封包並顯示於 Wireshark。以下章節將說明如何設定與使用此架構。

在 `ncp.c` 檔案中，您會看到以下設定：

```c
CONFIG_APP_OT_NCP_OPERATION_UART_PORT
```

預設為 UART0。不過，使用者可以將其改為 `1`，改用 UART1 與 Wireshark 通訊。

---

## 2. Sub-GHz 頻段與資料速率設定 { #2-sub-ghz-frequency-data-rate-configuration }

MIU SDK 運用 Rafael RT58x 的 Sub-GHz 功能，可彈性設定頻段與資料速率。這些項目是在**編譯時期（compile-time）**透過特定的設定巨集來定義，通常位於 `sdk_config.h` 或專案的 `CMakeLists.txt` 中。

* **頻段（例如 `CONFIG_SUBG_FREQUENCY_BAND_915`）**：
    這些巨集決定裝置運作的 Sub-GHz 頻段。可選項目包括：
    * `CONFIG_SUBG_FREQUENCY_BAND_915`（915 MHz）
    * `CONFIG_SUBG_FREQUENCY_BAND_868`（868 MHz）
    * `CONFIG_SUBG_FREQUENCY_BAND_470`（470 MHz）
    * `CONFIG_SUBG_FREQUENCY_BAND_433`（433 MHz）
    預設通常選用 `HOSAL_RF_BAND_SUBG_915M`。

* **資料速率（例如 `CONFIG_SUBG_DATA_RATE_FSK_300K`）**：
    這些巨集用來選擇 Sub-GHz 通訊的實體層資料速率。可選項目包括：
    * `CONFIG_SUBG_DATA_RATE_FSK_300K`（300 kbps FSK）
    * `CONFIG_SUBG_DATA_RATE_FSK_200K`（200 kbps FSK）
    * `CONFIG_SUBG_DATA_RATE_FSK_100K`（100 kbps FSK）
    * `CONFIG_SUBG_DATA_RATE_FSK_50K`（50 kbps FSK）
    * `CONFIG_SUBG_DATA_RATE_OQPSK_25K`（25 kbps OQPSK）
    預設通常為 `HOSAL_RF_PHY_DATA_RATE_300K`。

**重要：** 若要讓裝置在同一個 mesh 網路中通訊，它們在編譯時**必須設定相同的頻段與資料速率**。

---

## 3. 所需工具 { #3-required-tools }

請下載並安裝下列工具：

* **Python（3.7 版或更新版本）**
  [https://www.python.org/downloads/release/python-379/](https://www.python.org/downloads/release/python-379/)

* **Wireshark**
  [https://www.wireshark.org/download.html](https://www.wireshark.org/download.html)

### 環境設定 { #environment-setup }

您可以使用提供的自動化腳本，而不必手動安裝相依套件並複製檔案：

1. 從 [https://github.com/RafaelMicro/pyspinel.git](https://github.com/RafaelMicro/pyspinel.git) 複製（clone）或下載此儲存庫。
2. 在複製下來的儲存庫中，執行 `install_sniffer.bat`（Windows）。您可以連按兩下該檔案，或在命令提示字元中執行。此腳本會自動：
    - 檢查您的 Python 與 Wireshark 環境。
    - 安裝 `pyspinel` 函式庫。
    - 將 `extcap_ot.py` 及其他必要檔案部署到正確的 Wireshark `extcap` 資料夾。

### 圖 1：Extcap 資料夾 { #figure-1-extcap-directory }
  <p align="center">
    <img src="../picture/miu-sniffer-extcap-directory.jpg" alt="MIU Sniffer Extcap 資料夾" width="600"/>
  </p>

設定完成後，請重新啟動 Wireshark，並確認是否出現「sniffer」介面。若未出現，請前往 **Capture → Refresh Interfaces** 重新掃描可用的介面。

### 圖 2：擷取介面 { #figure-2-capture-interfaces }
  <p align="center">
    <img src="../picture/miu-sniffer-capture-interfaces.jpg" alt="MIU Sniffer 擷取介面" width="600"/>
  </p>

---

## 4. Wireshark 選項設定 { #4-wireshark-options-settings }

點選「OpenThread Sniffer」介面旁的**齒輪圖示**，開啟設定選單：

1. **Min/Max Channel**：依照您編譯時所用的 Sub-GHz 頻段設定邊界（例如 915MHz 時，Min 設為 `1`、Max 設為 `10`）。
2. **Channel**：選擇您要擷取的 channel，並確保其落在 Min/Max 範圍之內。
3. **Baudrate**：介面會自動偵測鮑率（預設為 2Mbps）。若您的韌體使用不同的速率，可以透過下拉選單手動覆寫。
4. 勾選 **IEEE 802.15.4 TAP**，以確保 channel 資訊會包含在 pcap 輸出中，並顯示於 Wireshark 圖形介面。
5. 勾選 **Save parameters on capture start**，以保留這些設定供日後使用。
6. 點選 **Start** 開始擷取。

> **疑難排解：**
> 若出現錯誤彈出視窗 `[ERROR] Channel X is out of range!`，請確認您所選的 Channel 嚴格落在已定義的 Min Channel 與 Max Channel 範圍之內。

### 圖 3：channel { #figure-3-channel }
  <p align="center">
    <img src="../picture/miu-sniffer-channel.jpg" alt="MIU Sniffer channel" width="600"/>
  </p>

---

## 5. 在 Wireshark 中設定 Thread 協定 { #5-thread-protocol-configuration-in-wireshark }

在 Wireshark 中前往 **Preferences → Protocols**，設定協定相關選項。

### 5.1 IEEE 802.15.4 { #51-ieee-802154 }

1. 點選 `+` 按鈕新增解密金鑰。
2. 在 **Decryption Key** 欄位輸入 **Thread Network Master Key**。
3. 將 **Decryption Key Index** 設為 `1`。
4. 將 **Key Hash** 設為 `Thread hash`。

### 圖 4：IEEE802.15.4 金鑰 { #figure-4-ieee802154-key }
  <p align="center">
    <img src="../picture/miu-sniffer-IEEE802.15.4-key.jpg" alt="MIU Sniffer IEEE802.15.4 金鑰" width="600"/>
  </p>

### 5.2 Thread { #52-thread }

1. 將 **Thread sequence counter** 設為 `00000000`。
2. 取消勾選 **Use PAN ID as first two octets of master key**。
3. 勾選 **Automatically acquire Thread sequence counter**。

### 圖 5：Thread { #figure-5-thread }
  <p align="center">
    <img src="../picture/miu-sniffer-thread.jpg" alt="MIU Sniffer Thread" width="600"/>
  </p>

### 5.3 CoAP { #53-coap }

1. 將 **UDP port** 設為 `61631`。
2. 將 **TCP port** 設為 `5683`。

### 圖 6：UDP { #figure-6-udp }
  <p align="center">
    <img src="../picture/miu-sniffer-coap.jpg" alt="MIU Sniffer CoAP" width="600"/>
  </p>

完成上述步驟後，您就能在 Wireshark 中檢視 Thread 網路封包。

這些設定通常只需設定一次。不過，若某些參數變更（例如 IEEE 802.15.4 網路金鑰），您需要再次更新對應的設定。

---

## 6. 後續步驟 { #6-next-steps }

您已成功使用 `miu-sniffer` 裝置建立基本的 Mesh 網路，接下來可以探索更進階的功能：

* **探索其他範例：** 學習執行 `miu-ftd` 或 `miu-mtd`，以了解不同的 MIU 範例。
    * [`miu-ftd 範例指南`](miu-ftd-guide.md)
    * [`miu-mtd 範例指南`](miu-mtd-guide.md)
* **了解 MIU 服務：** 深入了解 Rafael 專有的 OTA 功能。
    * [`OTA 指南`](../OTA-guide.md)
