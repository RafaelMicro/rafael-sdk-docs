# RT58x Bootloader FOTA 指南 { #rt58x-bootloader-fota-guide }

## 簡介 { #introduction }

本文件說明 RT58x/RT584 bootloader 的 FOTA（firmware
over-the-air，韌體無線更新）流程：它所依賴的記憶體配置、host 用來暫存
更新的共用 `fota_information_t`「Upgrade Information」結構、bootloader 自身的開機／驗證／更新
決策順序，以及它為初始燒錄所提供的
UART ISP 協定。

本文件直接衍生自
[`examples/bootloader-app/bootloader-app/`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/examples/bootloader-app/bootloader-app)
目前的原始碼（`main.c`、`bootloader.c`、`isp.c`、`slip.c`，以及它們的標頭檔），另加上位於
[`components/common/fota/Include/fota_define.h`](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/components/common/fota/Include/fota_define.h)
的共用 `fota_information_t` 定義。
本文件取代先前衍生自 PDF 指南、僅有流程圖的說明，因為該說明
與目前的實作並不相符。

`bootloader-app` 可為六個目標編譯，共用同一份 `main.c`（以
`#ifdef CONFIG_<CHIP>_NONE_OS` 區隔）：**RT582、RT583**（Cortex-M3）與 **RT584H、
RT584HA4、RT584L、RF1301**（Cortex-M33）。這兩組在記憶體配置，
以及是否存在舊版（早於 secure-boot）晶片版本上有所不同。

## 1. 記憶體配置圖 { #1-memory-map }

| | RT582 / RT583 | RF1301 / RT584H / RT584HA4 / RT584L |
|---|---|---|
| `BOOTLOADER_START_ADDRESS` | `0x00000000` | `0x10000000` |
| `BOOTLOADER_SIZE` | `0x8000` (32 KB) | `0x10000` (64 KB) |
| `FOTA_UPDATE_BANK_INFO_ADDRESS`（Upgrade Information 位址） | `0x00007000` | `0x1000F000` |
| `APP_START_ADDRESS` | `0x00008000` | `0x10010000` |
| Secure-boot OTP/info 頁面（`SECURE_BOOT_INFO_PAGE`） | `0x1000` | `0x1200` |

暫存 FOTA 映像檔的緩衝區位址／大小另外還取決於 flash 大小，
因為該緩衝區位於應用程式分割區之上：

| 晶片 | Flash | 壓縮緩衝區 | 大小 | 未壓縮緩衝區 | 大小 |
|---|---|---|---|---|---|
| RT581 / RT582 | 1 MB | `0x00099000` | `0x57000` | `0x0007C000` | `0x74000` |
| RF1301 | 1 MB | `0x1009C000` | `0x54000` | `0x10080000` | `0x70000` |
| RT583 | 2 MB | `0x0012F000` | `0xB1000` | `0x000F4000` | `0xEC000` |
| RT584H / RT584L | 2 MB | `0x10132000` | `0xAE000` | `0x100F8000` | `0xE8000` |
| RT584HA4 | 4 MB | `0x10200000` | `0x1D0000` | `0x10200000` | `0x1D0000` |
| （預設／其他） | 512 KB | `0x0004F000` | `0x2B000` | `0x00041000` | `0x39000` |

## 2. `fota_information_t`（Upgrade Information） { #2-fota_information_t-upgrade-information }

位於 `FOTA_UPDATE_BANK_INFO_ADDRESS` 的結構，只在
`fota_define.h` 中定義一次，並由 host 端的 FOTA 寫入程式與 bootloader 共用。
下列 offset 是實際編譯後的配置（4-byte 欄位對齊至 4
bytes；未使用 `packed` 屬性）：

| Offset | 欄位 | 型別 | 意義 |
|---|---|---|---|
| `0x00` | `status` | `uint32_t` | Bank 燒錄狀態（`0` = 燒錄中，`1` = 抹除失敗）；bootloader 不會讀取 |
| `0x04` | `fotabank_ready` | `uint32_t` | 當暫存的映像檔完整寫入後，由 host 設為 `0xA55A6543`（`FOTA_IMAGE_READY`） |
| `0x08` | `fotabank_crc` | `uint32_t` | 暫存映像檔（`fotabank_startaddr`、`fotabank_datalen`）的 CRC32 |
| `0x0C` | `fotabank_datalen` | `uint32_t` | 暫存映像檔的長度，單位為 byte |
| `0x10` | `fotabank_startaddr` | `uint32_t` | 暫存映像檔寫入的 flash 位址 |
| `0x14` | `target_startaddr` | `uint32_t` | 最終映像檔的目的位址；必須 `>= APP_START_ADDRESS` |
| `0x18` | `fota_result` | `uint8_t` | 由 bootloader 在更新嘗試後寫入。`0xFF`（已抹除的 flash）= 尚未嘗試，`0x00` = 成功，其他任何值 = `FOTA_RESULT_ERR_*` 錯誤碼（§4） |
| `0x19` | `fota_image_info` | `uint8_t`（bit field） | bit0（`0x01`）= 映像檔經 LZMA 壓縮，bit1（`0x02`）= 映像檔已簽章 |
| `0x1C` | `signature_len` | `uint32_t` | 僅在映像檔為壓縮時才會參考 — 請見 §3.2 |

### 2.1 各模式的範例值 { #21-example-values-by-mode }

針對 `fota_image_info` 位元的每一種組合，host 在設定 `fotabank_ready` 之前
應寫入的內容（下方的 `0x8000`／`APP_START_ADDRESS` 代表
此晶片實際的 `FOTA_UPDATE_BANK_INFO_ADDRESS`／
`APP_START_ADDRESS` — 見 §1）：

| 模式 | `fota_image_info` | `fotabank_crc` | `fotabank_datalen` | `fotabank_startaddr` | `target_startaddr` | `signature_len` |
|---|---|---|---|---|---|---|
| Normal（未壓縮、未簽章） | `0x00` | 暫存映像檔的 CRC32 | 暫存映像檔長度 | 暫存映像檔位址 | `APP_START_ADDRESS` | N/A |
| Compressed | `0x01` | 暫存（壓縮後）映像檔的 CRC32 | 暫存映像檔長度 | 暫存映像檔位址 | `APP_START_ADDRESS` | N/A |
| Signed（未壓縮） | `0x02` | 暫存映像檔的 CRC32 | 暫存映像檔長度 | 暫存映像檔位址 | `APP_START_ADDRESS` | N/A |
| Compressed and signed | `0x03` | 暫存映像檔的 CRC32 | 暫存映像檔長度 | 暫存映像檔位址 | `APP_START_ADDRESS` | 僅壓縮 payload 的長度（不含 0xFF 填補與 256-byte 簽章頁，因此一律小於 `fotabank_datalen`） |

在每一種模式下，`fotabank_ready` 一律為 `0xA55A6543` — 這個值
是用來告訴 bootloader 有映像檔已暫存。`signature_len` 只有在「Compressed」與
「Compressed and signed」模式下，bootloader 才會讀取
（請見 §3.2 的 `check_verify_size` 推導）— 在兩種未壓縮模式下，
相同的大小改為直接從位於
`fotabank_startaddr + 0x28` 的原始映像檔中讀取。實務上，「Signed」與「Compressed and signed」
只適用於啟用 secure boot 的編譯（§3.1）— 在這樣的編譯中，只要 `fotabank_ready` 已設定，
該驗證路徑就會無條件執行，
因此在該處暫存的未簽章映像檔（`0x00`/`0x01`）只會
ECDSA 驗證失敗，而不會被視為「未簽章也沒問題」。

## 3. 開機流程（`main.c`） { #3-boot-sequence-mainc }

這是一個狀態機，因此以 Mermaid 狀態圖而非
流程圖繪製：每個 `<<choice>>` 偽狀態都是一個分支點，而
`Reboot -> ISPLoop` 的重新啟動只是一般的回返轉換 —
實際的 `NVIC_SystemReset()` 確實會從 reset vector 重新啟動 MCU，
重新執行 ISP 迴圈以及其後的整個流程。

注意：在實際程式碼中，`Update` 是無條件進入的，且在沒有有效的待處理映像檔時
內部不會做任何事（它會自行重新檢查 `fotabank_ready` —
見 §3.3），而 `Update` 之後的應用程式簽章複查，只要支援 secure boot 就一律執行，
不受上述任何結果影響。圖中將「是否支援 secure boot？」與「映像檔是否有效？」
保留為各自獨立、可見的判斷。

```mermaid

stateDiagram-v2
    direction TB
    [*] --> ISPLoop

    ISPLoop --> secure_choice : ISP idle timeout
    state secure_choice <<choice>>

    secure_choice --> secure_image_choice : secure boot supported

    state secure_image_choice <<choice>>
    secure_image_choice --> secure_boot_supported_choice : not pending / invalid
    secure_image_choice --> Update : image pending and valid

    secure_choice --> Update : secure boot not supported
    Update --> secure_boot_supported_choice

    state secure_boot_supported_choice <<choice>>
    secure_boot_supported_choice --> Jump : secure boot not supported
    secure_boot_supported_choice --> app_image_choice : secure boot supported

    state app_image_choice <<choice>>
    app_image_choice --> fota_image_choice : app image invalid
    app_image_choice --> Jump : app image valid

    state fota_image_choice <<choice>>
    fota_image_choice --> Hang : otherwise
    fota_image_choice --> Reboot : FOTA image just verified

    Reboot --> ISPLoop : NVIC_SystemReset()
    Jump --> [*]

    ISPLoop : UART ISP mode loop
    ISPLoop : until watchdog idle timeout
    Update : FOTA update execution
    Update : CRC + address check,
    Update : decompress or copy,
    Update : write fota_result
    Jump : jump_to_application()
    Hang : while (1) {}

```

`<<choice>>` 方框上只標示簡短的邊緣標籤，而不含較完整的
條件細節（確切的欄位名稱、magic 值等）— 這些細節
請見下方 §3.1–§3.4。

### 3.1 ISP 迴圈，然後是開機決策 { #31-isp-loop-then-boot-decision }

`bootloader_uart_init()` + `bootloader_run_loop()` 會先執行，並實作一個
以 UART 為基礎的 In-System-Programming 模式（§5），由 watchdog 驅動
（`bootloader.c` 中的 `keep_alive_set(&g_keep_alive_init_cfg, 50)`）；一旦
watchdog 觸發且沒有有效的 ISP 流量，迴圈就會返回，接著執行下方的正常開機
邏輯。

只有 **RT582/RT583** 的編譯會依晶片版本決定是否啟用 secure boot
（`IC_CHIP_REVISION_MASK < IC_CHIP_REVISION_MPB`）：較舊的版本完全不會嘗試
secure boot。接著所有編譯都會讀取 secure-info 頁面並檢查
`PK_MAGIC_PATTERN`（`0x72A34B50`）；若不存在，也會停用該次開機的
secure boot。在這兩種「無 secure boot」的情況下，`fota_check` 都會無條件
設為 true — 未簽章、未驗證的 FOTA 映像檔將會被套用。

### 3.2 FOTA 映像檔預先驗證（僅限 secure boot） { #32-fota-image-pre-verification-secure-boot-only }

當啟用 secure boot 且 `fotabank_ready` 表示有待處理的映像檔時，
bootloader 會在將其標記為可進行更新步驟之前，先驗證**暫存的 FOTA 映像檔本身**：

- `check_verify_size`（要雜湊／驗證多少 byte）來自
  upgrade-information 結構中的 `signature_len`（offset `0x1C`），**若
  映像檔為壓縮的** — 此時映像檔仍處於壓縮狀態，
  無法從映像檔本身讀出大小；否則，它會以原始的
  4-byte little-endian 值從 `fotabank_startaddr + 0x28` 讀取 — 也就是簽章工具
  內嵌於原始映像檔中的大小欄位。
- 該大小必須非零且小於 `fota_max_size`（由偵測到的
  flash 大小減去 bootloader／MP-sector／頁面保留區推得），否則
  `fota_result` 會記錄 `VERIFY_SIZE_NOT_FOUND` / `IMAGE_SIZE`。
- 簽章區塊會從映像檔之後的下一個 flash 頁面邊界讀取。它必須以
  `SIG_MAGIC_PATTERN`（`0x58BF4E53`）開頭，並編碼相同的
  大小，否則 `fota_result` 會記錄不符的錯誤。
- Bootloader 會對映像檔計算 SHA-256，並依據儲存於
  secure-info 頁面中的公鑰，驗證 ECDSA-P256
  簽章（來自簽章區塊的 `r`、`s`）。只有成功時，映像檔才會被標記為可更新
  （`fota_check = true`）；任何失敗都會寫入對應的
  `FOTA_RESULT_ERR_*` 錯誤碼，且該次開機會略過更新步驟。

### 3.3 FOTA 更新執行 { #33-fota-update-execution }

只要 `fota_check` 為 true，就會執行此步驟 — 不論是因為 secure boot 已停用
（映像檔在沒有任何簽章檢查的情況下被套用），或是因為 §3.2 已驗證過該映像檔。
它會重新檢查 `fotabank_ready`、`fota_result` 仍為
`0xFF`（因此已完成／失敗的嘗試絕不會重複）、暫存映像檔的 CRC32，以及
`target_startaddr` 不低於 `APP_START_ADDRESS`。若
`fota_image_info` 的 bit0 已設定，映像檔會以 LZMA 解壓縮（64 KB
dictionary）並直接寫入 `target_startaddr`；否則會先抹除，
再逐 byte 複製。結果會寫回 `fota_result`。

### 3.4 應用程式驗證與移交 { #34-application-verification-and-handoff }

若不支援 secure boot，bootloader 會直接跳到
`APP_START_ADDRESS`。若支援，bootloader 會對目前位於
`APP_START_ADDRESS` 的應用程式映像檔（而非 FOTA bank）重新執行相同的
大小／magic／ECDSA 檢查。成功（或 secure boot 已關閉）
即進入 `jump_to_application()`。若失敗，且該次開機剛好驗證過 FOTA
映像檔，則會觸發 `NVIC_SystemReset()` — 因此剛套用但已損壞的更新
會得到一次自動重試的機會；否則 bootloader 會卡在
無窮迴圈中，而不是啟動未經驗證的映像檔。

## 4. `fota_result` 錯誤碼 { #4-fota_result-codes }

| 值 | 巨集 | 意義 |
|---|---|---|
| `0x00` | `FOTA_RESULT_SUCCESS` | 更新成功套用 |
| `0x01` | `FOTA_RESULT_ERR_VERIFY_SIZE_NOT_FOUND` | 無法判定映像檔的驗證大小 |
| `0x02` | `FOTA_RESULT_ERR_IMAGE_SIZE` | 驗證大小達到或超過該 flash 的最大 FOTA 大小 |
| `0x03` | `FOTA_RESULT_ERR_SECURE_MAGIC_PATTERN_MISMATCH` | 簽章區塊遺失／magic 錯誤（`0x58BF4E53`） |
| `0x04` | `FOTA_RESULT_ERR_SECURE_VERIFY_SIZE_MISMATCH` | 簽章區塊中記錄的大小與計算出的驗證大小不一致 |
| `0x05` | `FOTA_RESULT_ERR_IMAGE_ECDSA_VERIFY_FAIL` | ECDSA-P256 簽章檢查失敗 |
| `0x06` | `FOTA_RESULT_ERR_CHECK_IMAGE_CRC_FAIL` | `fotabank_crc` 與暫存映像檔不符 |
| `0x07` | `FOTA_RESULT_ERR_TARGET_ADDR_IS_ILLEGAL` | `target_startaddr` 低於 `APP_START_ADDRESS` |
| `0x08` | `FOTA_RESULT_ERR_COMPRESS_DECODE_FAIL` | LZMA 解碼（或原始複製）失敗 |
| `0xFF` | *（已抹除 flash 的預設值）* | 尚未嘗試任何更新 |

## 5. ISP（in-system programming）協定 { #5-isp-in-system-programming-protocol }

在 §3 的開機邏輯執行之前，`bootloader_run_loop()` 會輪詢 UART1/UART2
（2 Mbaud，以中斷驅動的 RX 寫入 ring buffer），等待 host 燒錄器：

1. **同步交握**（`bootloader_isp_proc`，逐 byte 處理）：
   - Host 送出 `0xAA` → bootloader 回覆四個 `0x55` byte（「wake」探測）。
   - Host 送出 `0x69` → bootloader reset watchdog，並回覆四個 `0x6A` byte。
   - Host 送出 `0xC0` → 同步建立，watchdog 停止（不再有
     閒置逾時），且 bootloader 切換進入 SLIP command 迴圈。
2. **SLIP 封包框架**（`slip.c`）：封包以 `0xC0`
   （`SLIP_DELIMITER`）作為分隔，並將 `0xC0`/`0xDB` byte 以 `0xDB` + `0xDC`/`0xDD`
   （`SLIP_ESC` + `SLIP_ESC_DELIM`/`SLIP_ESC_ESC`）進行跳脫，為標準的 SLIP 編碼。
3. **Command 封包配置**（SLIP 解碼後），除非另有註明，所有欄位皆為
   little-endian：

   | Bytes | 欄位 | 備註 |
   |---|---|---|
   | `[0]` | `0x52` | 固定的同步 byte（'R'） |
   | `[1]` | `seq` | 序號，會在回應中回傳 |
   | `[2..3]` | `length` | Big-endian；`command + option + payload` 的長度 |
   | `[4]` | `checksum` | `~(byte1 + byte2 + byte3) & 0xFF` |
   | `[5]` | `command` | 操作碼，見下表 |
   | `[6]` | `option` | 依 command 而定 |
   | `[7..]` | payload | `length - 2` 個 byte |
   | 最後 2 bytes | CRC16-CCITT | Big-endian，涵蓋到此處為止的整個封包 |

   會修改 flash 的 command（抹除／寫入）不會立即執行：它們會
   被放入佇列（`bootloader_flash_op_event_trigger`，由 64 個 256-byte
   緩衝區組成的資源池），再由 `bootloader_check_flash_op_command()` 處理，
   該函式會在 SLIP byte 接收迴圈內被輪詢，使 flash 操作
   與接收下一個封包得以重疊進行。

   | Opcode | 名稱 | 狀態 |
   |---|---|---|
   | `0x02` | `ISP_WRITE_REG_CMD` | 已實作 — 直接寫入 32-bit 暫存器 |
   | `0x04` | `ISP_READ_ID_CMD` | 已實作 — 回傳 `flash_get_deviceinfo()` |
   | `0x05` | `ISP_READ_STATUS_CMD` | 已實作 — 回傳 flash 狀態暫存器 1 或 2 |
   | `0x06` | `ISP_WRITE_STATUS_CMD` | 已實作（僅回 ack；與 `0x0B` 共用處理） |
   | `0x07` | `ISP_WRITE_BYTE_CMD` | 在 enum 中宣告，但**未處理**（落入 `default: break`） |
   | `0x08` | `ISP_ERASE_FLASH_CMD` | 已實作 — 以 flash 操作放入佇列 |
   | `0x09` | `ISP_WRITE_MEMORY_VERIFY_CMD` | 已實作 — 以 flash 操作放入佇列（256-byte 頁面寫入） |
   | `0x0A` | `ISP_WRITE_JUMP_FLASH_CMD` | 會回 ack，但實際的跳轉／remap 程式碼已被註解掉 — 目前不做任何事 |
   | `0x0B` | `ISP_WRITE_SRAM_CMD` | 已實作（僅回 ack；與 `0x06` 共用處理） |
   | `0x0C` | `ISP_CHECK_CHIP_ID_CMD` | 已實作 — 回傳固定的 4-byte chip ID |
   | `0x0E` | `ISP_VERIFY_FLASH_CMD` | 在 enum 中宣告，但**未處理** |
   | `0x1A` | *（未公開文件）* | 已實作 — 回覆 16 個 `0xFF` byte |

## 6. 原始檔案 { #6-source-files }

| 檔案 | 角色 |
|---|---|
| `main.c` | 進入點；secure-boot 偵測、FOTA 驗證／更新、應用程式移交 |
| `bootloader.c` / `bootloader.h` | UART 驅動程式銜接層、事件佇列、由 watchdog 控制的 ISP 主迴圈 |
| `isp.c` / `isp.h` | ISP command 解析／分派與回應封包產生 |
| `slip.c` / `slip.h` | SLIP 編碼／解碼 |
| `include/crc.h` | CRC16-CCITT 表與輔助函式（ISP 封包完整性） |
| `include/project_config.h` | 此範例的電路板／周邊功能開關 |
