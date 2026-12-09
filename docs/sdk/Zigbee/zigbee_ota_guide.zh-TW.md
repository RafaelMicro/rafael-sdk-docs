# Zigbee OTA 升級指南 { #zigbee-ota-upgrade-guide }

## 簡介 { #introduction }

本文件說明如何透過 Rafael Zigbee 閘道器模組（gateway module），以無線方式（OTA）升級 RT58x Zigbee 裝置的韌體。內容涵蓋：

* RT58x Zigbee 裝置所使用的 OTA 檔案格式
* 如何使用 OTA Upload Tool 建立 OTA 檔案（LZMA 壓縮與選用的 ECDSA 簽章）
* 如何將 OTA 檔案上傳至閘道器模組
* 下載期間與下載完成後裝置端發生的行為

整體流程如下：

```
 firmware .bin
      |
      |  OTA Upload Tool (tools/Zigbee_Tool/ota_upload_tool.7z)
      |  - LZMA compression (always)
      |  - ECDSA P-256 signing (optional)
      |  - Rafael image header + Zigbee OTA header + AES-MMO hash
      v
   .ota file  --- UART (Gateway OTA commands 0xF000-xxxx) --->  Gateway module (OTA server)
                                                                     |
                                                                     | Zigbee OTA Upgrade cluster
                                                                     v
                                                               Zigbee device (OTA client)
                                                               - stores the image in the FOTA bank
                                                               - reboots, bootloader verifies,
                                                                 decompresses and installs it
```

## OTA 檔案格式 { #ota-file-format }

OTA 檔案遵循 Zigbee OTA File Format（Zigbee 文件 095264，第 6.3 節）。所有多位元組欄位皆為 little endian。

```
 offset 0    +-------------------------------------------+
             | Zigbee OTA header                (56 B)   |
 offset 56   +-------------------------------------------+
             | Upgrade image sub-element                 |
             |   tag 0x0000 (2 B) | length (4 B)         |
 offset 62   |   +---------------------------------------+
             |   | Rafael image header         (16 B)    |
 offset 78   |   +---------------------------------------+
             |   | Payload (compressed / signed image)   |
             +---+---------------------------------------+
             | Hash sub-element                          |
             |   tag 0x0003 (2 B) | length 16 (4 B)      |
             |   AES-MMO hash (16 B)                     |
             +-------------------------------------------+
```

### Zigbee OTA header（56 位元組） { #zigbee-ota-header-56-bytes }

| 欄位 | 大小 | 值 |
|---|---|---|
| OTA upgrade file identifier | 4 | `0x0BEEF11E` |
| OTA header version | 2 | `0x0100` |
| OTA header length | 2 | `0x0038` (56) |
| OTA header field control | 2 | `0x0010` |
| Manufacturer code | 2 | 必須與裝置的 Manufacturer ID 屬性相符（SDK 範例：`0x007B`） |
| Image type | 2 | 必須與裝置的 image type 相符（SDK 預設：`0x0141`） |
| File version | 4 | 新韌體的版本，以 `vAA.BB.CC.DD` 格式輸入 |
| Zigbee stack version | 2 | `0x0002`（Zigbee PRO） |
| OTA header string | 32 | `"The latest and greatest upgrade."` |
| Total image size | 4 | 整個 OTA 檔案的大小（位元組） |

### Upgrade image sub-element { #upgrade-image-sub-element }

Tag 為 `0x0000`，其後接 4 位元組的長度，再接 Rafael image header 與 payload。裝置會儲存從檔案 offset 62（Rafael image header）起的所有內容。

### Rafael image header（16 位元組） { #rafael-image-header-16-bytes }

Rafael image header 告知裝置 payload 的建置方式，使 bootloader 得知是否需要驗證簽章以及解壓縮映像檔。

| Offset | 欄位 | 大小 | 說明 |
|---|---|---|---|
| 0 | Magic | 4 | `0x544F4652` (`"RFOT"`) |
| 4 | Version | 1 | `1` |
| 5 | Header size | 1 | `16` |
| 6 | Image info | 1 | Bit 0 (`0x01`)：已壓縮。Bit 1 (`0x02`)：已簽章 |
| 7 | Reserved | 1 | `0` |
| 8 | Signature length | 4 | 已簽章的映像檔：外層簽章所涵蓋的壓縮資料長度。未簽章：`0` |
| 12 | Image length | 4 | 緊接在 header 之後的 payload 長度 |

### Payload { #payload }

| Image info | Payload |
|---|---|
| `0x01`（已壓縮） | `LZMA(firmware)` |
| `0x03`（已壓縮且已簽章） | `sign(LZMA(sign(firmware)))` |

* **壓縮**一律會執行。格式為 LZMA "alone"（`.lzma`）：5 位元組的屬性、8 位元組的未壓縮大小，接著是 LZMA1 資料流（字典 64 KB，lc=3、lp=0、pb=2）。
* **簽章**使用 ECDSA P-256 搭配 SHA-256。先對韌體簽章，再壓縮，然後對壓縮後的資料再簽一次，使裝置能在解壓縮前後檢查映像檔。每個簽章以 256 位元組的 trailer 附加於後，並對齊 256 位元組（magic `0x58BF4E53`、資料長度，接著是簽章的 r 與 s 值）。在第一次簽章之前，韌體長度會被寫入韌體映像檔的 offset `0x28`。
* 韌體（若啟用簽章則為簽章後）不得超過 1984 KB，且 payload 必須能放入裝置的 FOTA bank。

### Hash sub-element { #hash-sub-element }

Tag 為 `0x0003`，長度為 16，其後是 AES-MMO hash（Zigbee 規格 B.6），計算範圍為從 OTA header 的第一個位元組到 upgrade image sub-element 結尾的所有內容。

## 建立 OTA 檔案 { #creating-the-ota-file }

請使用 OTA Upload Tool 建立 OTA 檔案。該工具會壓縮韌體、選擇性地簽章，並建立上述所有 header。

### 取得工具 { #getting-the-tool }

解壓縮 [`tools/Zigbee_Tool/ota_upload_tool.7z`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/tools/Zigbee_Tool/ota_upload_tool.7z) 並啟動工具。它會開啟 **Zigbee OTA Upload Tool** 視窗，其中有兩個分頁：

* **OTA build / upload**：從韌體 `.bin` 建立 OTA 檔案，及（或）將 OTA 檔案上傳至閘道器模組。
* **Sign image**：僅對韌體 `.bin` 簽章，不進行壓縮，也不加入 OTA header。

工具的原始碼位於
[`examples/zigbee/gateway-module/ota_upload_tool_src/`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/zigbee/gateway-module/ota_upload_tool_src)。
若要從原始碼執行，請安裝 Python 3 與 `pyserial`（若需要簽章，還需安裝 `cryptography`），然後執行 `start_gui.bat` 或 `python ota_gui.py`。

### 在 GUI 中建立 OTA 檔案 { #building-an-ota-file-in-the-gui }

截圖中的編號與以下步驟相對應。

![Zigbee OTA Upload Tool](images/ota_gui_tool.png)

1. 在 **OTA build / upload** 分頁中，選擇 **Build from firmware .bin**。
2. **Firmware**：選擇由 SDK 編譯產生的裝置韌體 `.bin`（位於 build 目錄中的 `<project>_<CHIP>.bin`）。
3. **Save OTA as**：輸出的 `.ota` 檔案（自動填入）。
4. 設定 OTA header 欄位：
   * **File version**：`vAA.BB.CC.DD`（十六進位，例如 `v01.02.01.01`）。請使用與裝置目前韌體版本不同（通常為更高）的版本。
   * **Manufacturer code**：四位十六進位數字，例如 `0x007B`。必須與裝置相符。
   * **Image type**：四位十六進位數字，例如 `0x0141`。必須與裝置相符。
5. 壓縮（LZMA）一律開啟。若要對映像檔簽章，請勾選 **Sign image (ECDSA P-256)** 並選擇：
   * **Private key**：ECDSA P-256（prime256v1）私鑰，未加密的 PEM。
   * **Public key**（選用）：對應的公鑰，PEM 格式。若提供，工具會在每次簽章後立即驗證該簽章。
6. 按下 **Create OTA only** 以寫出 `.ota` 檔案。若要一次完成寫出並上傳至閘道器模組，請先選擇 **Gateway serial port** 與 **Baudrate**，再按下 **Create && Upload**（請見下一節）。

記錄（log）會顯示壓縮前後的大小、簽章長度，以及所產生檔案的 AES-MMO hash。

可使用 OpenSSL 產生金鑰對，例如：

```bash
openssl ecparam -name prime256v1 -genkey -noout -out private.pem
openssl ec -in private.pem -pubout -out public.pem
```

請妥善保管私鑰。裝置的 bootloader 必須持有對應的公鑰，才能接受已簽章的映像檔。

## 將 OTA 檔案上傳至閘道器模組 { #uploading-the-ota-file-to-the-gateway-module }

閘道器模組擔任 Zigbee OTA server。OTA 檔案會先透過 UART 以閘道器 OTA command（`0xF000-xxxx`）上傳至閘道器，再由閘道器提供給 Zigbee 裝置。

關於 command 協定、上傳流程，以及主機端必須遵守的規則（區塊順序、重傳、CRC32 檢查、裝置下載期間的忙碌狀態），請參閱
[RT58x Zigbee Gateway Command Manual，第 5 節 "Over the Air(OTA) Upgrade Management"](RT58x_Zigbee_Gateway_Command_Manual.md#5-over-the-airota-upgrade-management)。
簡言之，上傳順序如下：

1. OTA Upload Start Request（`0xF000-0000`），附上整個 OTA 檔案的 CRC32
2. 對每個區塊送出 OTA Image Block Request（`0xF000-0001`），直到收到 OTA Upload End Response（`0xF000-8002`）
3. Insert OTA Candidate Request（`0xF000-0005`）
4. OTA File Insert Request（`0xF000-0003`）

您可以在自己的主機端軟體中實作此順序，或使用 OTA Upload Tool：

1. 將閘道器模組的 command UART 連接至 PC。
2. 在 **OTA build / upload** 分頁中，可依前述方式從韌體 `.bin` 建置，或選擇 **Use existing .ota file** 並挑選一個 `.ota` 檔案。對於既有檔案，file version、manufacturer code 與 image type 會從其 header 讀取。
3. 在 **Gateway serial port** 下，選擇連接埠與 baudrate（預設 115200）。
4. 按下 **Create && Upload**（若為既有 `.ota` 檔案則按 **Upload**）。
5. 等待出現 "OTA image uploaded and set as candidate."。開始時清除 FOTA bank 以及結束時驗證映像檔，各可能需要數秒。

此工具僅接受包含 Rafael image header 且已壓縮的 `.ota` 檔案。由舊版工具產生的 OTA 檔案必須從韌體 `.bin` 重新建立。

映像檔插入後，閘道器會通知裝置（Image Notify），所有 manufacturer code 與 image type 相符的裝置都會下載該映像檔。

## 裝置端行為 { #device-side-behavior }

OTA client 的處理實作於
[`components/network/zigbee/zboss_port/src/zb_freertos.c`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/components/network/zigbee/zboss_port/src/zb_freertos.c) 的 `raf_device_cb()` 中。

### 對裝置應用程式的需求 { #requirements-on-the-device-application }

* 裝置必須宣告 client 角色的 OTA Upgrade cluster（請參閱範例 `zcl_construction.c` 檔案中的 `ota_upgrade_cli_attr_list`）。
* 映像檔的 **manufacturer code** 必須等於裝置的 Manufacturer ID 屬性（範例中的 `manufacturer`，預設 `123` = `0x007B`）。
* 映像檔的 **image type** 必須等於 `raf_image_type`（預設 `321` = `0x0141`）。它是 weak symbol：可在您的應用程式中定義 `uint16_t raf_image_type` 以使用其他值，並以相同的 image type 建立 OTA 檔案。
* 目前的韌體版本即 CurrentFileVersion 屬性（範例中的 `file_version`）。請在每次發布新韌體時更新它。

若 manufacturer code 或 image type 不相符，裝置會在下載開始時拒絕該映像檔。

### 下載與升級 { #download-and-upgrade }

1. **開始**：裝置檢查 manufacturer code 與 image type，並清除其 FOTA bank。
2. **接收**：區塊必須依序到達。裝置會略過 62 位元組的 Zigbee OTA header，解析 Rafael image header（驗證 magic、version、image info、signature length 與 image length），並將 payload 寫入 FOTA bank。payload 之後的 hash sub-element 不會被儲存。
3. **檢查**：只有在收到有效的 Rafael image header 且整個 payload 皆已儲存時，下載才算成功。
4. **完成**：裝置為 bootloader 寫入 FOTA 資訊（image info、signature length、image length、FOTA bank 的 CRC32，以及新的 file version），然後在約 3 秒後重新開機。
5. **Bootloader**：對已簽章的映像檔驗證簽章、解壓縮映像檔，並將其安裝至應用程式區域。

若任何檢查失敗，裝置會向 OTA server 回報錯誤，且不會將映像檔標示為就緒，因此目前的韌體會繼續執行。

### 疑難排解 { #troubleshooting }

裝置會在其除錯 UART 上印出以下訊息：

| Log 訊息 | 原因 |
|---|---|
| `OTA: Rafael image header not found` | OTA 檔案不是由 OTA Upload Tool（或其舊版）所建立。請從 `.bin` 重新建立。 |
| `OTA: unsupported Rafael header version ...` | OTA 檔案是由比裝置韌體所支援版本更新的工具所建立。 |
| `OTA: unknown image info 0x..` | Image info 欄位中設定了壓縮／簽章以外的位元。 |
| `OTA: invalid image length ...` | Payload 為空、大於 FOTA bank，或大於 OTA 檔案。 |
| `OTA: invalid signature length ...` | 已簽章映像檔的簽章長度與映像檔長度不一致。 |
| `OTA: image incomplete, ...` | 下載在收到完整 payload 之前就結束。 |
| `OTA: no valid image in the FOTA bank, skip update` | 未儲存任何有效映像檔；裝置不會重新開機進入 bootloader 更新。 |
