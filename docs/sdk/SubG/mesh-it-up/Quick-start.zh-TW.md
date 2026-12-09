# Mesh It Up (MIU) 快速入門 { #mesh-it-up-miu-quick-start }

本文件引導您完成必要步驟，快速設定開發環境、編譯並燒錄基本的 MIU 範例，並驗證其是否成功運作。

---

## 1. 先決條件 { #1-prerequisites }

開始之前，請確認您已備妥下列硬體：

* MIU 開發板：至少一片 Rafael RT58x 系列開發板（例如 RT58X 開發板），用於初步驗證設定。

* USB 線：用於將開發板連接至電腦。

* J-Link 或 CMSIS-DAP 除錯器：程式燒錄與除錯時需要，特別是使用 VS Code Extension 時。
 
### 圖 1：RT58X 開發 EVK 板 { #figure-1-rt58x-development-evk-board }
  <p align="center">
    <img src="../../picture/evk.png" alt="RT58X 開發 EVK 板" width="600"/>
  </p>


## 2. 開發環境設定 { #2-development-environment-setup }
開發環境設定所需的所有步驟，包括軟體安裝、取得 SDK，以及環境變數設定，皆詳述於專用的設定指南中。

詳細說明請參閱 [`Rafael-IoT-SDK 設定指南`](../../SDK_Setup/)。

本指南涵蓋：

* 安裝所需軟體（例如 Toolchain、Python、Git）。

* 取得 Rafael-IoT-SDK SDK 原始碼。

* 設定必要的環境變數。


## 3. 設定頻段 { #3-configure-frequency-band }

Sub-GHz 頻段是**編譯期（compile-time）**的設定。編譯前，請編輯與您的開發板相符的 `.config` 檔案：

**檔案：** `examples/sub-g/mesh-it-up/<example>/default-<board>.config`

將所需的頻段設為 `=y`，其餘頻段則標示為 `is not set`：

```
CONFIG_SUBG_FREQUENCY_BAND_915=y
# CONFIG_SUBG_FREQUENCY_BAND_868 is not set
# CONFIG_SUBG_FREQUENCY_BAND_470 is not set
# CONFIG_SUBG_FREQUENCY_BAND_433 is not set
```

> **注意：** 請確認所選的頻段符合您當地的無線電法規。

各頻段完整的 channel 與頻率對應表，請參閱 [`頻段參考`](frequency-band-reference.md)。


## 4. 首次編譯與燒錄（miu-ftd） { #4-first-build-and-flash-miu-ftd }
依照 [`Rafael-IoT-SDK 設定指南`](../../SDK_Setup/) 完成開發環境設定後，即可編譯並燒錄您的第一個 MIU FTD 範例。我們的目標是在單一開發板上執行 miu-ftd 範例，以確認設定運作正常。

### 4.1 選擇並編譯 miu-ftd 範例： { #41-select-and-build-miu-ftd-example }
### 圖 2：RT58X miu build ftd user space { #figure-2-rt58x-miu-build-ftd-user-space }
  <p align="center">
    <img src="picture/miu-build-ftd-user-space.jpg" alt="RT58X miu build ftd user space" width="600"/>
  </p>

* 使用 Rafael VS Code Extension（通常位於側邊欄或狀態列），選擇 miu-ftd 範例與您的目標 RT58x 開發板。

* 點擊 extension 的「Build」按鈕。

* 在 VS Code 的 TERMINAL 面板中確認編譯順利完成。編譯產生的 .bin 檔案（例如 miu-ftd.bin）會位於該範例的 build 資料夾中。

### 4.2 將 miu-ftd 範例燒錄至開發板： { #42-flash-miu-ftd-example-to-board }

* 確認您的 J-Link 或 CMSIS-DAP 除錯器已正確連接至開發板。

* 在 Rafael MIU VS Code Extension 中，針對 miu-ftd 範例點擊「Download」按鈕。

* 在 VS Code 的 TERMINAL 面板中監看燒錄過程。

### 4.3 連接 UART 除錯工具： { #43-connect-uart-debug-tool }

* 使用 USB 轉 UART 線，將開發板的除錯 UART 介面連接至電腦。

* 開啟 Tera Term 或 PuTTY 等終端機程式，設定正確的 COM Port 與 baud rate（例如 115200 bps）。

### 4.4 觀察開機訊息： { #44-observe-boot-messages }

* 開發板重新啟動後（或手動 reset），您應該會在 UART 終端機中看到 MIU 開機訊息與 Thread 網路狀態輸出。

範例輸出：

```
Mesh It Up FTD
Band               : SubG_915M
Data Rate          : 300K
Active Timestamp   : 1
Channel            : 1
Wake-up Channel    : 0
Ext PAN ID         : 000db80000000000
Mesh Local Prefix  : fd00:0db8:0000:0000::/64
Network Key        : 00112233445566778899aabbccddeeff
Network Name       : Rafael Miu
Link Mode          : 1, 1, 1
PAN ID             : 0xabcd
Extaddr            : 5600000000000000
UDP PORT           : 0x162e
```

### 4.5 驗證：若您看到類似的輸出，恭喜！您的開發環境已正確設定，且您的第一個 MIU 範例已成功執行。 { #45-verification-if-you-observe-similar-output-congratulations-your-development-environment-is-correctly-set-up-and-your-first-miu-example-is-running-successfully }


## 5. 網路設定標準作業程序（SOP） { #5-standard-operating-procedure-sop-for-network-setup }

本節引導您使用三片 EVK 開發板，從零開始建立 **Leader-Router-Child** 網路。

### 5.1 裝置準備與燒錄 { #51-device-preparation-and-flashing }

準備 3 片 EVK 開發板（假設為 EVK #1、#2、#3）。

| 裝置 | 要燒錄的韌體 | 網路角色 | 備註 |
| :--- | :--- | :--- | :--- |
| **EVK #1** | `miu-ftd.bin` | Leader | 開機後自動升級為 Leader。 |
| **EVK #2** | `miu-ftd.bin` | Router/Child | 自動連接至既有網路。 |
| **EVK #3** | `miu-mtd.bin` | Child | 自動連接至既有網路。 |

### 5.2 網路建立與初始化 { #52-network-formation-and-initialization }

1.  **恢復原廠設定（Factory Reset）：** 為確保從乾淨的狀態開始，建議在建立網路之前，先對 FTD 裝置（EVK #1 與 EVK #2）執行 factory reset。在每個 FTD 的 CLI 終端機上執行：
    ```bash
    factoryreset
    ```
    > **注意：** EVK #3（MTD）沒有 CLI 介面，無法執行 `factoryreset`。若要 reset 其儲存的憑證，請重新燒錄韌體（clean reflash）。
### 5.3 Leader 初始化（EVK #1） { #53-leader-initialization-evk-1 }
1.  **Leader（EVK #1）上電：**
    當偵測不到既有的 Thread 網路時，EVK #1 會自動建立新網路並將自己升級為 Leader。這可能需要最多 1 分鐘。
2.  **確認 Leader 狀態：**
    * 在 EVK #1 的 CLI 終端機中輸入：
        ```bash
        state
        ```
    * **預期輸出：** `leader`
    * 若 1 分鐘後裝置仍為 `detached`，您可以手動強制設定：
        ```bash
        state leader
        ```
### 5.4 Router 與 MTD 自動連接 { #54-router-and-mtd-automatic-attach }

1.  **Router（EVK #2）與 MTD（EVK #3）上電。**
2.  兩個裝置會使用預設參數，自動掃描並加入由 EVK #1 建立的網路。
3.  **確認狀態：**
    * 在 EVK #2 的 CLI 終端機中輸入 `state`。**預期輸出：** `router`
    * EVK #3（MTD）沒有 CLI。請觀察 UART 開機記錄來確認連接狀態——加入網路後它會印出 `Current role : child`。

---

## 6. 網路功能驗證 { #6-network-functionality-verification }

我們將從 Leader 使用 UDP 與 Ping command 來驗證應用層的連線能力。

1.  **取得 MTD 的 Mesh Local EID：**
    * EVK #3（MTD）沒有 CLI。其 Mesh Local EID 會在連接後印在 UART 開機記錄中：
        ```
        Mesh IPv6 Address  : fd00:db8:0:0:200:0:0:0
        ```
    * 請將此位址作為下列 command 的目標。

2.  **從 Leader 傳送 UDP command：**
    * 回到 Leader（EVK #1）的 CLI 終端機，輸入 `app udp` command。
    * **Command 格式：** `app udp send <Target EID/RLOC IPv6> -x <Hex Data>`
    * **範例：**
        ```bash
        app udp send fd00:db8:0:0:a0b4:c3d2:5e67:890a -x 123456
        ```
    * **預期結果：** MTD（EVK #3）應顯示 
        ```bash
        123456
        ```
3.  **從 Leader 傳送 ping command：**
    * 回到 Leader（EVK #1）的 CLI 終端機，輸入 `ping` command。
    * **Command 格式：** `ping <Target EID/RLOC IPv6> <Size> <Count>`
    * **範例：**
        ```bash
        ping fd00:db8:0:0:a0b4:c3d2:5e67:890a 64 1
        ```
    * **預期結果：**
        ```bash
        72 bytes from fd00:db8:0:0:a0b4:c3d2:5e67:890a: icmp_seq=1 hlim=64 time=39ms
        1 packets transmitted, 1 packets received. Packet loss = 0.0%. Round-trip min/avg/max = 39/39.0/39 ms.
        ```

---

## 7. 後續步驟 { #7-further-steps }

您已成功建置並驗證 MIU Mesh 網路。若要了解程式碼細節與進階功能，請參閱下列指南：

* **程式碼與功能深入說明：**
    * [`miu-ftd 範例指南`](example/miu-ftd-guide.md)
    * [`miu-mtd 範例指南`](example/miu-mtd-guide.md)
* **診斷與除錯：**
    * [`Mesh 拓樸與 Ping 指南`](topology-guide.md) — 與上述相同的 `state` 與
      `ping` 檢查，改由 PC 工具一次對整個網路執行
    * [`miu-sniffer 範例指南`](example/miu-sniffer-guide.md)
* **進階功能（待補充）：**
    * [`OTA 指南`](OTA-guide.md)
