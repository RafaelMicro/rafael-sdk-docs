# SDK 文件快速入門 { #sdk-document-quick-started }

請透過本頁找到符合您工作的正確文件。

## 文件分類 { #document-classification }

### 平台 { #platform }

1. [Platform_Getting_Started.md](Platform_Getting_Started.md) — 開發環境、架構、目錄配置、編譯／燒錄／除錯、新增範例
2. [SDK_Application_Overview.md](SDK_Application_Overview.md) — 應用程式架構、task／queue 模型、flash 配置圖、RTOS API
3. [SDK_Setup/sdk_setup.md](../SDK_Setup/sdk_setup.md) — 如何安裝 VS Code、toolchain 與 Rafael extension
4. [SDK_Setup/sdk_extension.md](../SDK_Setup/sdk_extension.md) — 如何使用 Rafael extension

### Bootloader { #bootloader }

1. Bootloader 原始碼 — `examples/bootloader-app/bootloader-app/`（`main.c`、`bootloader.c`、
   `isp.c`、`slip.c`）。`components/platform/soc/<family>/<family>_bootloader/` 僅存放其
   linker script 與 startup 程式碼。
2. 運作方式，以及如何套用 FOTA 更新 — 請參閱
   [docs/Fota/RT58x_Bootloader_FOTA_Guide.md](../Fota/RT58x_Bootloader_FOTA_Guide.md)。
3. 如何燒錄 — 使用 Rafael extension 的 Download 面板。若您沒有 debug probe，請改用
   ISP Lite。請參閱 [SDK_Setup/sdk_extension.md](../SDK_Setup/sdk_extension.md)。
   另有獨立的 ISP GUI 工具，位於 `tools/IOT_Evaluation_Tool/`。

### BLE { #ble }

1. `docs/BLE/RT58x_BLE_SDK_User_Guide.md`
2. `docs/BLE/RT58x_BLE_SDK_Application_Guide.md`
3. `docs/BLE/RT58x_BLE_SDK_OTA_Guide.md`
4. `docs/BLE/RT58x_BLE_SDK_Service_Profile_Guide.md`

### BLE Mesh { #ble-mesh }

- `docs/BLE/RT58x_BLE_Mesh_SDK_Application_Guide.md`
- `docs/BLE/RT58x_BLE_Mesh_Gateway_Command_Manual.md`

### Zigbee { #zigbee }

- `docs/Zigbee/zigbee_application_note.md`
- `docs/Easy_Gateway/` — Easy Gateway command 手冊，僅提供 PDF

### Thread { #thread }

- `docs/Thread/Thread_User_Guid.md`

### Multi-Protocol { #multi-protocol }

- `docs/Multi_Protocol/RT58x_Multi_Protocol_Application_Guide.md`

### Sub-G { #sub-g }

- `docs/SubG/README.md`

## 常見問題對照 { #reference-questions-and-answers }

| 問題 | 解答 |
|---|---|
| 如何燒錄 bootloader？ | 使用 Rafael extension 的 Download 面板，或使用 `tools/IOT_Evaluation_Tool/`。 |
| 如何設定 VS Code 並開始編譯？ | 請參閱 [SDK_Setup/sdk_setup.md](../SDK_Setup/sdk_setup.md) 與 [Platform_Getting_Started.md](Platform_Getting_Started.md)。 |
| EVK 按鈕與 ICE 連接器的配置在哪裡？ | 請參閱 [Platform_Getting_Started.md](Platform_Getting_Started.md) 第 1 節。 |
| MCU 記憶體配置在哪裡？ | 請參閱 [Flash_Layout_Overview.md](Flash_Layout_Overview.md)。 |
| MCU flash 燒錄演算法在哪裡？ | 請參閱 `tools/Flash_Programming_Algorithm/`。 |
| 如何開始 BLE 應用程式？ | 請參閱 `docs/BLE/RT58x_BLE_SDK_Application_Guide.md`。 |
| 如何開始 Zigbee 應用程式？ | 請參閱 `docs/Zigbee/zigbee_application_note.md`。 |
| 校正工具在哪裡？ | 請參閱 `tools/Mass_Production_Tool/` 與 `docs/MP/`。 |
