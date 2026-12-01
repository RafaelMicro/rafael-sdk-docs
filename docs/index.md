---
hide:
  - navigation
  - toc
---

# Rafael IoT SDK

SDK for Rafael Micro RT58x, RT584 and RF1301 wireless SoCs: BLE, BLE Mesh, Zigbee, Thread, Sub-GHz and multi-protocol.

<div class="grid cards" markdown>

-   :material-rocket-launch: **Get Started**

    ---

    Install VS Code, the toolchain and the Rafael extension, then build and flash your first example.

    [:octicons-arrow-right-24: Set up the SDK](sdk/SDK_Setup/sdk_setup.md)

-   :material-chip: **Hardware**

    ---

    Chip specs, RAM / flash, clocks, GPIO availability and flash layout for each SoC.

    [:octicons-arrow-right-24: Chip overview](hardware/index.md)

-   :material-access-point: **Protocol Guides**

    ---

    BLE, BLE Mesh, Zigbee, Thread, Sub-GHz and multi-protocol development guides.

    [:octicons-arrow-right-24: BLE User Guide](sdk/BLE/RT58x_BLE_SDK_User_Guide.md)

-   :material-book-open-variant: **Reference**

    ---

    Kconfig, CMake build flow, command manuals and release notes.

    [:octicons-arrow-right-24: Release notes](sdk/RELEASE_NOTES.md)

</div>

## Three steps to your first build

1. **Install** VS Code, the ARM toolchain and the Rafael extension — [SDK Setup](sdk/SDK_Setup/sdk_setup.md).
2. **Build** an example — [Build Your First Example](sdk/SDK_Setup/sdk_build_examples.md).
3. **Flash and debug** — [Extension User Guide](sdk/SDK_Setup/sdk_extension_user_guide.md).

## I want to…

| I want to… | Go to |
|---|---|
| Know how much RAM / flash my chip has | [Chip overview](hardware/index.md) |
| Know which GPIOs exist on my package | [GPIO availability](sdk/SDK_Overview/pin_out.md) |
| Know where my app, OTA bank and NVM live in flash | [Flash layout](sdk/SDK_Overview/Flash_Layout_Overview.md) |
| Update firmware over the air | [Bootloader & FOTA](sdk/Fota/Bootloader_FOTA_Guide.md) |
| Turn on Secure Boot | [Secure Boot (RT584)](sdk/Fota/RT584_Secure_Boot_User_Manual.md) |
| Change a build option | [Kconfig](sdk/SDK_Development/SDK_ConfigurationSystem(Kconfig).md) |
