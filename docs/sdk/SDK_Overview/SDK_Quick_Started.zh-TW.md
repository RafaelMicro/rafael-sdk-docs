# SDK 文件快速入門 { #sdk-document-quick-started }

請透過本頁找到符合您工作的正確文件。

## 文件分類 { #document-classification }

### 平台 { #platform }

1. [Platform_Getting_Started.md](Platform_Getting_Started.md) — 支援的晶片、所需項目、SDK 目錄配置、編譯／燒錄／除錯、開始您自己的專案
2. [SDK_Application_Overview.md](SDK_Application_Overview.md) — 應用程式架構、task／queue 模型、RTOS API
3. [Flash_Layout_Overview.md](Flash_Layout_Overview.md) — 各晶片的 flash 記憶體配置
4. [pin_out.md](pin_out.md) — 各晶片有哪些 GPIO

### 設定、編譯與除錯 { #setup-build-and-debug }

1. [sdk_setup.md](../SDK_Setup/sdk_setup.md) — 安裝 VS Code、toolchain 與 Rafael 擴充套件
2. [sdk_extension.md](../SDK_Setup/sdk_extension.md) — 如何使用 Rafael 擴充套件
3. [sdk_build_examples.md](../SDK_Setup/sdk_build_examples.md) — 編譯並燒錄您的第一個範例，或從命令列編譯
4. [sdk_debug.md](../SDK_Setup/sdk_debug.md) — 除錯工具列與除錯檢視
5. [sdk-setup-jlink.md](../SDK_Setup/sdk-setup-jlink.md) — SEGGER J-Link 設定
6. [sdk-wsl-setup.md](../SDK_Setup/sdk-wsl-setup.md) 與 [sdk-wsl-debug.md](../SDK_Setup/sdk-wsl-debug.md) — 在 WSL 中編譯與除錯

### 編譯系統 { #build-system }

- [SDK_CompilerFlow(RafaelCMAKE).md](<../SDK_Development/SDK_CompilerFlow(RafaelCMAKE).md>) — CMake 編譯是如何組成的
- [SDK_ConfigurationSystem(Kconfig).md](<../SDK_Development/SDK_ConfigurationSystem(Kconfig).md>) — `.config` 檔案如何產生與使用

### Bootloader 與 FOTA { #bootloader-and-fota }

1. Bootloader 原始碼 — `examples/bootloader-app/bootloader-app/`（`main.c`、`bootloader.c`、
   `isp.c`、`slip.c`）。`components/platform/soc/<family>/<family>_bootloader/` 僅存放其
   linker script 與 startup 程式碼。
2. 運作方式，以及如何套用 FOTA 更新 — 請參閱
   [Bootloader_FOTA_Guide.md](../Fota/Bootloader_FOTA_Guide.md)。
3. 如何燒錄 — 使用擴充套件 ISP Lite 面板的 **Bootloader image** 列，寫入
   `examples/bootloader-app/Prebuild/` 中的預先編譯映像檔。請參閱
   [sdk_extension.md，「Download」](../SDK_Setup/sdk_extension.md#download-flash-the-board)。
   另有獨立的 ISP GUI 工具，位於 `tools/IOT_Evaluation_Tool/`。
4. RT584 secure boot — 請參閱 [RT584_Secure_Boot_User_Manual.md](../Fota/RT584_Secure_Boot_User_Manual.md)。

### BLE { #ble }

1. [RT58x_BLE_SDK_User_Guide.md](../BLE/RT58x_BLE_SDK_User_Guide.md)
2. [RT58x_BLE_SDK_Application_Guide.md](../BLE/RT58x_BLE_SDK_Application_Guide.md)
3. [RT58x_BLE_SDK_OTA_Guide.md](../BLE/RT58x_BLE_SDK_OTA_Guide.md)
4. [RT58x_BLE_SDK_Service_Profile_Guide.md](../BLE/RT58x_BLE_SDK_Service_Profile_Guide.md)
5. [RT584_ESL_AP_Command_Manual.md](../BLE/RT584_ESL_AP_Command_Manual.md)

### BLE Mesh { #ble-mesh }

- [RT58x_BLE_Mesh_SDK_Application_Guide.md](../BLE/RT58x_BLE_Mesh_SDK_Application_Guide.md)
- [RT58x_BLE_Mesh_Gateway_Command_Manual.md](../BLE/RT58x_BLE_Mesh_Gateway_Command_Manual.md)

### Zigbee { #zigbee }

- [zigbee_application_note.md](../Zigbee/zigbee_application_note.md)
- [zigbee_ota_guide.md](../Zigbee/zigbee_ota_guide.md)
- [RT58x_Zigbee_Gateway_Command_Manual.md](../Zigbee/RT58x_Zigbee_Gateway_Command_Manual.md)

### Thread { #thread }

- [Thread_User_Guid.md](../Thread/Thread_User_Guid.md)

### Multi-Protocol { #multi-protocol }

- [RT58x_Multi_Protocol_Application_Guide.md](../Multi_Protocol/RT58x_Multi_Protocol_Application_Guide.md)

### Sub-G { #sub-g }

- [SubG/README.md](../SubG/README.md) — Sub-G 範例總覽
- [RT58x_RF_SubG_User_Guide.md](../SubG/RT58x_RF_SubG_User_Guide.md)
- [mesh-it-up/README.md](../SubG/mesh-it-up/README.md) — Mesh It Up (MIU)

## 常見問題對照 { #reference-questions-and-answers }

| 問題 | 解答 |
|---|---|
| 如何燒錄 bootloader？ | 使用 ISP Lite 面板的 **Bootloader image** 列，或使用 `tools/IOT_Evaluation_Tool/`。請參閱 [Bootloader 與 FOTA](#bootloader-and-fota)。 |
| 如何設定 VS Code 並開始編譯？ | 請參閱 [sdk_setup.md](../SDK_Setup/sdk_setup.md)，接著參閱 [sdk_build_examples.md](../SDK_Setup/sdk_build_examples.md)。 |
| 我的晶片有哪些 GPIO？ | 請參閱 [pin_out.md](pin_out.md)。 |
| MCU 記憶體配置在哪裡？ | 請參閱 [Flash_Layout_Overview.md](Flash_Layout_Overview.md)。 |
| MCU flash 燒錄演算法在哪裡？ | 請參閱 `tools/Flash_Programming_Algorithm/`。 |
| 如何開始 BLE 應用程式？ | 請參閱 [RT58x_BLE_SDK_Application_Guide.md](../BLE/RT58x_BLE_SDK_Application_Guide.md)。 |
| 如何開始 Zigbee 應用程式？ | 請參閱 [zigbee_application_note.md](../Zigbee/zigbee_application_note.md)。 |
| 校正工具在哪裡？ | 請參閱 `tools/Mass_Production_Tool/` 與 `docs/MP/`。 |
