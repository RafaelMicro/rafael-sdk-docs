# SDK Document Quick Started

Use this page to find the correct document for your task.

## Document classification

### Platform

1. [Platform_Getting_Started.md](Platform_Getting_Started.md) — supported chips, what you need, SDK layout, build/flash/debug, starting your own project
2. [SDK_Application_Overview.md](SDK_Application_Overview.md) — application architecture, task/queue model, RTOS API
3. [Flash_Layout_Overview.md](Flash_Layout_Overview.md) — flash memory layout of each chip
4. [pin_out.md](pin_out.md) — which GPIOs each chip has

### Setup, build, and debug

1. [sdk_setup.md](../SDK_Setup/sdk_setup.md) — install VS Code, the toolchain, and the Rafael extension
2. [sdk_extension.md](../SDK_Setup/sdk_extension.md) — how to use the Rafael extension
3. [sdk_build_examples.md](../SDK_Setup/sdk_build_examples.md) — build and flash your first example, or build from the command line
4. [sdk_debug.md](../SDK_Setup/sdk_debug.md) — debug toolbar and debug views
5. [sdk-setup-jlink.md](../SDK_Setup/sdk-setup-jlink.md) — SEGGER J-Link setup
6. [sdk-wsl-setup.md](../SDK_Setup/sdk-wsl-setup.md) and [sdk-wsl-debug.md](../SDK_Setup/sdk-wsl-debug.md) — build and debug in WSL

### Build system

- [SDK_CompilerFlow(RafaelCMAKE).md](<../SDK_Development/SDK_CompilerFlow(RafaelCMAKE).md>) — how the CMake build is put together
- [SDK_ConfigurationSystem(Kconfig).md](<../SDK_Development/SDK_ConfigurationSystem(Kconfig).md>) — how the `.config` files are generated and used

### Bootloader and FOTA

1. Bootloader source code — `examples/bootloader-app/bootloader-app/` (`main.c`, `bootloader.c`,
   `isp.c`, `slip.c`). `components/platform/soc/<family>/<family>_bootloader/` holds only the
   linker script and startup code for it.
2. How it works, and how FOTA updates are applied — see
   [Bootloader_FOTA_Guide.md](../Fota/Bootloader_FOTA_Guide.md).
3. How to flash it — write the prebuilt image from `examples/bootloader-app/Prebuild/` with the
   **Bootloader image** row of the extension's ISP Lite panel. See
   [sdk_extension.md, "Download"](../SDK_Setup/sdk_extension.md#download-flash-the-board). A
   standalone ISP GUI tool is also available, under `tools/IOT_Evaluation_Tool/`.
4. RT584 secure boot — see [RT584_Secure_Boot_User_Manual.md](../Fota/RT584_Secure_Boot_User_Manual.md).

### BLE

1. [RT58x_BLE_SDK_User_Guide.md](../BLE/RT58x_BLE_SDK_User_Guide.md)
2. [RT58x_BLE_SDK_Application_Guide.md](../BLE/RT58x_BLE_SDK_Application_Guide.md)
3. [RT58x_BLE_SDK_OTA_Guide.md](../BLE/RT58x_BLE_SDK_OTA_Guide.md)
4. [RT58x_BLE_SDK_Service_Profile_Guide.md](../BLE/RT58x_BLE_SDK_Service_Profile_Guide.md)
5. [RT584_ESL_AP_Command_Manual.md](../BLE/RT584_ESL_AP_Command_Manual.md)

### BLE Mesh

- [RT58x_BLE_Mesh_SDK_Application_Guide.md](../BLE/RT58x_BLE_Mesh_SDK_Application_Guide.md)
- [RT58x_BLE_Mesh_Gateway_Command_Manual.md](../BLE/RT58x_BLE_Mesh_Gateway_Command_Manual.md)

### Zigbee

- [zigbee_application_note.md](../Zigbee/zigbee_application_note.md)
- [zigbee_ota_guide.md](../Zigbee/zigbee_ota_guide.md)
- [RT58x_Zigbee_Gateway_Command_Manual.md](../Zigbee/RT58x_Zigbee_Gateway_Command_Manual.md)

### Thread

- [Thread_User_Guid.md](../Thread/Thread_User_Guid.md)

### Multi-Protocol

- [RT58x_Multi_Protocol_Application_Guide.md](../Multi_Protocol/RT58x_Multi_Protocol_Application_Guide.md)

### Sub-G

- [SubG/README.md](../SubG/README.md) — overview of the Sub-G examples
- [RT58x_RF_SubG_User_Guide.md](../SubG/RT58x_RF_SubG_User_Guide.md)
- [mesh-it-up/README.md](../SubG/mesh-it-up/README.md) — Mesh It Up (MIU)

## Reference questions and answers

| Question | Answer |
|---|---|
| How do I flash the bootloader? | Use the ISP Lite panel's **Bootloader image** row, or `tools/IOT_Evaluation_Tool/`. See [Bootloader and FOTA](#bootloader-and-fota). |
| How do I set up VS Code and start building? | See [sdk_setup.md](../SDK_Setup/sdk_setup.md), then [sdk_build_examples.md](../SDK_Setup/sdk_build_examples.md). |
| Which GPIOs does my chip have? | See [pin_out.md](pin_out.md). |
| Where is the MCU memory layout? | See [Flash_Layout_Overview.md](Flash_Layout_Overview.md). |
| Where is the MCU flash programming algorithm? | See `tools/Flash_Programming_Algorithm/`. |
| How do I start a BLE application? | See [RT58x_BLE_SDK_Application_Guide.md](../BLE/RT58x_BLE_SDK_Application_Guide.md). |
| How do I start a Zigbee application? | See [zigbee_application_note.md](../Zigbee/zigbee_application_note.md). |
| Where is the calibration tool? | See `tools/Mass_Production_Tool/` and `docs/MP/`. |
