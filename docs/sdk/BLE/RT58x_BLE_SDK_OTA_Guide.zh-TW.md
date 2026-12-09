# RT58x BLE SDK OTA 指南 { #rt58x-ble-sdk-ota-guide }

## 簡介 { #introduction }

RT58x BLE SDK 使用雙 bank flash 執行韌體無線更新（firmware over-the-air，FOTA），確保隨時都有一份有效的
映像檔（image）處於啟用狀態。Bank 0 是啟用中的 FW 區塊；Bank 1 是 FW 更新緩衝區，新韌體會先串流寫入此處，
之後才會套用。

```
+----------------------+
| bootloader           |  32K
+----------------------+
| Bank 0 — Active FW   |
| ...                  |  928K (Bank 0 + Bank 1)
+----------------------+
| Bank 1 — FW update   |
| buffer               |
+----------------------+
| MP Sector            |  64K
+----------------------+
```

以上大小適用於 1MB flash 的晶片型號。實際的 bank 位址與大小依晶片而異——請參閱
[`components/common/fota/Include/fota_define.h`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/components/common/fota/Include/fota_define.h)
中各 `CONFIG_RT581`/`RT582`/`RT583`/`RT584H`/`RT584HA4`/`RT584L`/`RF1301` 對應的
`FOTA_UPDATE_BANK_INFO_ADDRESS`、`FOTA_UPDATE_BUFFER_FW_ADDRESS`、`SIZE_OF_FOTA_BANK` 與
`APP_START_ADDRESS`。

一次完整的 FOTA 更新涉及四個工具／角色：

1. 新的 FW 先編譯成單純的 `.bin` 檔案。
2. **PC 工具**將新的 FW 二進位檔與系統資訊／位址中繼資料合併成 FOTA bin 檔案。
3. **智慧型手機** App 載入 FOTA bin 檔案，解析出系統資訊與新的 FW，並查詢 BLE 裝置目前的系統資訊。
4. **BLE 裝置**回報其目前的 FW 資訊；手機判斷是否繼續更新，接著透過連線串流傳送新的 FW。

```
Build tool        PC tool                    Smart phone                BLE device
   |                |                            |                        |
   |-- BLE bin ---->|                            |                        |
   |         combine FW + sysinfo                |                        |
   |                |-- FOTA bin file ---------->|                        |
   |                |                     parse FW info & new FW          |
   |                |                            |-- Write req ---------->|
   |                |                            |<- Write rsp -----------|
   |                |                            |   (exchange current FW information)
   |                |                            |<- indication ----------|
   |                |                            |-- confirmation ------->|
   |                |                            |-- Write cmd ---------->|
   |                |                            |   (transfer new FW over the air)
```

## 1. 執行 FOTA 更新範例 { #1-running-fota-update-demo }

前置條件：目標 BLE 裝置必須已燒錄 bootloader 與 FOTA update service。提供此 service 的現成範例為
[`periph-trsp-fota`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/bluetooth-le/peripheral/periph-trsp-fota)（廣播的裝置
名稱為 `TRSP_FOTA_DEMO`），它整合了 TRSP 與 FOTA GATT service，並由
`ble_fota_cmd()`/`ble_fota_data()`/`ble_fota_timerexpiry_handler()` 驅動 FOTA 狀態機。

1. 編譯一個新的 BLE `.bin` 檔案，並更新 BLE 系統資訊（例如 FW 版本字串）。
2. 將新的 BLE `.bin` 檔案載入 PC 工具並輸入位址資訊；工具會將這些資料合併成 FOTA bin 檔案。
3. 使用手機 App 查詢 BLE 裝置目前的 FW 版本，並與 FOTA bin 檔案的版本比較，以決定是否執行更新。

### 1.1 建立含有 BLE 系統資訊的 BLE bin 檔案 { #11-build-the-ble-bin-file-with-ble-system-information }

BLE 系統資訊是定義於
[`components/network/bluetooth/ble-host/fota/src/ble_fota.c`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/components/network/bluetooth/ble-host/fota/src/ble_fota.c)
的 `systeminfo` 陣列：

```c
const sys_information_t systeminfo =
{
    .prefix = "VerGet",          /* Specific string for FOTA tool to search system information, in the code base should not appear second string like this */
    .sysinfo = BLE_VERSION,      /* An example of current system information, able to modify by user */
    .feature_list = BLE_FOTA_IMAGE_COMPRESS_SUPPORT,
};
```

`sys_information_t` 為 `{ prefix[7]; sysinfo[16]; feature_list; }`——7 位元組的固定前綴字串、
最多 16 位元組的自由格式版本／系統資訊（`BLE_VERSION`，預設為 `"sys ver 0001"`），以及 1 位元組的功能位元遮罩
（目前只有 `BLE_FOTA_IMAGE_COMPRESS_SUPPORT = 0x01`）。PC 工具會在編譯產生的 `.bin` 中搜尋字串
`"VerGet"` 以定位此結構——因此它不得出現在韌體映像檔的其他任何位置。

### 1.2 使用 IOT Evaluation Tool 取得 FOTA bin 檔案 { #12-using-the-iot-evaluation-tool-to-get-a-fota-bin-file }

開啟 IOT Evaluation Tool，點選「FOTA」圖示即可進入「FOTA update tool」頁面。

#### 1.2.1 一般模式（Normal Mode） { #121-normal-mode }

1. 設定啟用中 FW 的起始位址（預設為 `0x8000`）——通常維持不變。
2. 選擇已編譯完成的 `.bin` 檔案。
3. 點選「Output」以產生 FOTA bin 檔案。

自 SDK v1.3.0 起，建議勾選「Compress(LZMA)」選項。

#### 1.2.2 Secure Boot（Security Boot Mode） { #122-security-boot-mode }

Security Boot Mode 封裝了 [OpenSSL](http://slproweb.com/products/Win32OpenSSL.html)，用來產生
ECDSA（SHA-256）金鑰對並對韌體映像檔簽章，讓 bootloader 能在接受更新之前驗證簽章。此處選用 ECDSA 而非 RSA，
是因為在同等安全強度下金鑰較短，且簽章／驗證速度較快。

工具流程（6 個步驟）：

1. 輸入私鑰檔名（例如 `private.pem`）並點選「GENERATE」。
2. 輸入公鑰檔名（例如 `public.pem`）並點選「GENERATE」——這也會產生一份 `public.der` 憑證。
3. 設定啟用中 FW 的起始位址（預設為 `0x8000`；簽署 `bootloader.bin` 時會被忽略）。
4. 選擇要簽章的檔案（例如 `bootloader.bin`）。
5. 勾選「signature」選項。
6. 點選「Output」——工具會將簽章附加在檔案尾端，並回報輸出的路徑／檔名。

`bootloader.bin` 檔案不可勾選「Compress(LZMA)」。

PC 工具會產生 32 位元組的簽章資訊，存放於 FOTA bin 檔案的開頭：

```
Octet: 0               4               8               12  13           16
       +---------------+---------------+---------------+---+------------+
       |                      BLE FW information                        |   <- PC-tool generated
       +---------------+---------------+---------------+---+------------+
       |      CRC      |     Start     |      End      |OTA| Signature  |   <- PC-tool generated
       |               |               |               |inf| image len  |
       +---------------+---------------+---------------+---+------------+
       |     Padding data (= active FW start address, default 0x8000)   |   <- PC-tool generated
       +----------------------------------------------------------------+
       |                      Updating FW (built)                       |
       +----------------------------------------------------------------+
```

第二列的最後 4 個位元組（FOTA bin 檔案的 offset 28–31）先前為保留欄位，現在的用途如下：

| Offset | 大小 | 欄位 | 說明 |
|---|---|---|---|
| 28 | 1 byte | OTA information | bit0 = 1：映像檔已壓縮（LZMA）。<br>bit1 = 1：映像檔已簽章。<br>其他位元為保留。 |
| 29–31 | 3 bytes | Signature image length | 僅在 OTA information 的 bit1 為 1 時有效：已簽章映像檔的長度（簽章所涵蓋的資料），以 big-endian 儲存（offset 29 為最高位元組）。 |

#### 1.2.3 操作 Security Boot Mode 的完整步驟 { #123-complete-steps-to-operate-security-boot-mode }

以下範例使用三個預先編譯好的二進位檔（`bootloader.bin`、
`TRSP_FOTA_Periph_0001.bin`、`TRSP_FOTA_Periph_0002.bin`）與六個由工具產生的輸出檔：

| # | 檔案 | 用途 |
|---|---|---|
| 4 | `private.pem` | FOTA 私鑰 |
| 5 | `public.pem` | FOTA 公鑰 |
| 6 | `bootloader_Signature.bin` | 已簽章的 bootloader，供 ISP 工具使用 |
| 7 | `TRSP_FOTA_Periph_0001_Signature_ISP.bin` | 已簽章的應用程式映像檔（情境 1），供 ISP 工具使用 |
| 8 | `TRSP_FOTA_Periph_0001_Signature_FOTA.bin` | 已簽章的應用程式映像檔（情境 1），供手機 App 使用 |
| 9 | `TRSP_FOTA_Periph_0002_Signature_FOTA.bin` | 已簽章的應用程式映像檔（情境 2），供手機 App 使用 |

請先產生 `private.pem` 與 `public.pem`（兩者都會出現在 `IoT_EVALUATION_TOOL.exe` 旁邊）——
其他所有檔案都依賴它們。接著：

- **#6**——勾選「signature」後簽署 `bootloader.bin`；這會成為 ISP 工具為安全模式燒錄的 bootloader。
- **#7**——同時勾選「Signature」與「Output bin For ISP Tool」後簽署 `TRSP_FOTA_Periph_0001.bin`，
  用於初次 ISP 燒錄。
- **#8**——僅勾選「Signature」後簽署同一個 `TRSP_FOTA_Periph_0001.bin`，用於透過 FOTA App 發佈。
- **#9**——與 #8 相同，但針對 `TRSP_FOTA_Periph_0002.bin`（用於在裝置已進入安全模式後測試無線更新的 FW 版本）。

**讓 DUT 進入 Security Mode：**

1. 使用 ISP 工具將 `bootloader_Signature.bin` 與 `TRSP_FOTA_Periph_0001_Signature_ISP.bin` 燒錄至 DUT——
   步驟與一般 ISP 下載相同，只是改用已簽章的二進位檔。
2. 將 `public.pem` 寫入 DUT 的 security page。這個步驟才是真正讓裝置切換為安全模式的動作：此後裝置在每次 reset 時
   都會檢查公鑰。按下「Write」時，請在 7 秒內 reset DUT 以進入 ISP 連線模式；成功時會印出
   「write MAC address and public key OK」。

進入安全模式後，使用手機 App 的 FOTA 功能將
`TRSP_FOTA_Periph_0002_Signature_FOTA.bin` 傳送至 DUT——應可更新成功。傳送未簽章的 bin 檔案則會更新失敗。

### 1.3 使用手機 App 開始 FOTA 更新 { #13-start-the-fota-update-using-the-mobile-app }

1. 將產生的 FOTA bin 檔案放入手機的 `download/fota_bin` 資料夾。
2. 開啟「Rafael BLE」App，掃描並連線至 BLE 裝置。
3. 開啟已連線裝置的 FOTA 更新頁面。不需要進行 BLE 配對／綁定（pairing/bonding）——
   FOTA service 的所有 GATT 屬性都已停用 bonding／加密／驗證權限（`ble_service_fotas.c`），
   因此單純的 GATT 連線即已足夠。
4. 在 FOTA 更新頁面上：
   - **Step 1**——選擇 FOTA bin 檔案。
   - **Step 2**——App 解析 FOTA bin 檔案的系統資訊，並查詢裝置目前的系統資訊。
   - **Step 3**——App 檢查裝置的 FW 更新緩衝區，並判斷這是續傳還是全新傳輸。若在緩衝區中發現先前未完成的更新，
     且與新的 FW 不相符，App 會傳送 Erase command（參閱 §3.1）——之後請從掃描頁面重新連線，並從 Step 1 重新開始。
     否則，App 會從上次中止的位址繼續。
   - **Step 4**——開始以無線方式傳輸 FW；App 會顯示進度與 log 資訊。
   - **Step 5**——裝置確認已完整收到 FW 後，會重新開機以套用新的 FW。

### 1.4 使用手機 App 對多部裝置開始 FOTA 更新 { #14-start-the-fota-update-for-multiple-devices-using-the-mobile-app }

一次更新多部裝置的方式：

1. 如上所述，將 FOTA bin 檔案放入 `download/fota_bin`。
2. 開啟 App 並掃描；由於尚未建立連線，請使用核取方塊選取裝置，而非點選以連線。
3. 選取超過一部裝置後，會出現「TO DO OTA」按鈕——按下後進入多裝置 OTA 畫面，該畫面會重新顯示每部所選裝置的
   名稱／MAC 供確認（若有任何疑義，請回到掃描畫面重新選取）。
4. 在多裝置頁面上：
   - **Step 1**——選擇 FOTA bin 檔案。
   - **Step 2**——對每部所選裝置啟動下列迴圈。

```
loop over each selected device:
    connect device
    check version              [§1.3 step 2]
    check Bank 1 state         [§1.3 step 3]
    download FW                [§1.3 step 4]
    CRC check and reboot       [§1.3 step 5]
    disconnect
more devices? -> yes: repeat / no: continue

save log [download/fota_log]
finish
```

## 2. FOTA 通訊流程 { #2-fota-communication-flow }

BLE 裝置與手機配對後，完整的交握流程如下：

```
Smart phone                                              BLE device
    |<----------------------- Adv_ind ------------------------------|   (x3)
    |======================= connection established ================|
    |------ FOTA command: Query ----------------------------------->|
    |<----- Indication: BLE system information ---------------------|   (Query BLE FW information)
    |------ FOTA command: Start ----------------------------------->|
    |<----- Indication: Start result -------------------------------|   (Return start result by bank status)
    |------ FOTA command: Erase (optional) ------------------------>|
    |<----- Indication: Success ------------------------------------|
    |====== disconnect & back to standby, erase legacy FW ==========|   (if Bank 1 has useless legacy FW)
    |------ FOTA data (Write cmd, repeated) ----------------------->|
    |<----- Notification (optional) --------------------------------|   (programming FOTA data into bank if valid)
    |====== disconnect & system reboot if updating FW is valid =====|
```

[`ble_fota.c`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/components/network/bluetooth/ble-host/fota/src/ble_fota.c)
中的兩個函式負責驅動此流程：

```c
void ble_fota_cmd(uint8_t host_id, uint8_t length, uint8_t *p_data);
void ble_fota_data(uint8_t host_id, uint8_t length, uint8_t *p_data);
```

### 2.1 FOTA command { #21-fota-command }

`ble_fota_cmd()` 每次呼叫解析一個 command。payload 的第一個位元組為 command ID
（`fota_cmd_t`，`ble_fota.h`）；每個 ID 後面接的資料各不相同。

| Command | ID | 參數 | 備註 |
|---|---|---|---|
| Query | `0x00` | — | 查詢目前的系統資訊 |
| Start | `0x01` | FW length:4, FW CRC:4, Notify interval:4, FW info:1, Signature length:3 | 詳見下文 |
| Erase | `0x02` | — | 中斷連線並清除舊有 FW 與 FW 資訊；僅在裝置回報 Bank 1 中有殘留且與即將進行的更新不相符的 FW 時才會傳送 |
| Apply | `0x03` | Bank0 address:4 | 當新 FW 的長度／CRC 與 Start command 相符後，套用新的 FW |

**Start command 詳細說明**——`fota_cmd_start_t` 將 `fw_info`（1 位元組）與 `signature_len`（3
位元組）打包成一個 4 位元組欄位，因此完整的 Start payload（1 位元組 command ID 之後）為 16
位元組：

```
octets    |1          |4       |4    |4         |1     |3          |
parameter | CommandID | FW     | FW  | Notify   | FW   | Signature |
          | (0x01)    | length | CRC | interval | info | length    |
```

（與 `ble_fota.c` 中 `OTA_CMD_START` 上方的格式註解相符。）`fw_info` 是位元遮罩
（`fota_define.h`）：bit 0 = 映像檔經 LZMA 壓縮，bit 1 = 映像檔帶有 ECDSA 簽章
（只有在此位元設定時，`signature_len` 才有意義）。為了向下相容，
`ble_fota_cmd()` 仍接受舊版 12 位元組的 payload（只有 length+CRC+interval，完全沒有
`fw_info`/`signature_len`）——而 13 位元組的 payload（只含 `fw_info` 而沒有簽章
欄位）並不屬於目前接受的兩種大小。

若在 FOTA 更新已進行中時又收到 Start command，裝置不會重新開始——而是回覆「Already start」indication（見下文），
手機會從回報的位址續傳。

**Indication**——每個 command 都會得到一個 indication 作為回應，內含 1 位元組的錯誤碼
（`fota_errcode_t`，`ble_fota.h`），部分錯誤碼還會附帶額外參數：

| 錯誤碼 | 值 | 額外參數 | 備註 |
|---|---|---|---|
| No error | `0x00` | 無，**但** Query 成功的回應例外，會附加完整的系統資訊：Info:16, Feature list:1 | |
| Command error | `0x01` | — | 不支援的 command ID |
| Already start | `0x02` | Updating FW length:4, Updating FW CRC:4, Updating FW next-expect address:3 | FOTA 程序已經開始；第三個欄位是已緩衝的長度，同時也是續傳位址（原始碼中稱為 `stored_fw_len`） |
| Update not started | `0x03` | — | 在 Start 之前就收到 Apply |
| Flash erase error | `0x04` | — | Bank flash 清除失敗 |
| FW CRC error | `0x05` | — | 收到的 FW 的 CRC 不相符 |
| FW length error | `0x06` | — | 收到的 FW 的長度不相符 |
| Out of bank size | `0x07` | Current FW bank size:4 | 更新 FW 的長度大於 bank |

### 2.2 FOTA 資料 { #22-fota-data }

`ble_fota_data()` 負責處理實際的 FW 傳輸。每個資料封包都以 4 位元組的標頭開頭：

| 欄位 | 大小（octets） | 備註 |
|---|---|---|
| Data programming address | 3 | |
| Data programming length | 1 | |
| Data | 可變 | |

若標頭無效，裝置會以 notification 回覆（見下表）；否則除非手機透過 Start command 的 notify interval 設定了
週期性通知，否則不會有任何回覆。

| Notify 原因 | 值 | 額外參數 | 備註 |
|---|---|---|---|
| Periodic | `0x00` | Updating FW next-expect address:3 | 依 Start command，每 `notify_interval` 位元組傳送一次 |
| Timeout | `0x01` | — | 於 `ble_fota.h` 中定義，但目前在 `ble_fota.c` 中沒有任何地方觸發——沒有任何程式路徑會設定此 notify 原因 |
| Address unexpected | `0x02` | Updating FW next-expect address:3 | 收到的資料位址並非預期的下一個位址 |
| Length error | `0x03` | Received FOTA data length:1 | |
| Total length error | `0x04` | Total received FOTA data length:4 | 累計接收的長度將超過 bank 大小 |
| Address error | `0x05` | — | 收到的資料位址大於 bank 大小 |
| Not started | `0x06` | — | 收到資料，但尚未開始任何 FOTA 程序 |
