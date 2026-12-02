---
hide:
  - navigation
  - toc
---

<div class="rafael-hero" markdown>

# Rafael IoT SDK

SDK for Rafael Micro RT58x, RT584 and RF1301 wireless SoCs — BLE, BLE Mesh, Zigbee, Thread, Sub-GHz and multi-protocol.

[Get started](sdk/SDK_Setup/sdk_setup.md){ .md-button .md-button--primary }
[Download the SDK](https://github.com/RafaelMicro/Rafael-IoT-SDK){ .md-button }

<small>These docs follow SDK **{{ sdk_version }}** and the latest `main` · [What's new](sdk/RELEASE_NOTES.md) · Docs for an older release: open that [release tag](https://github.com/RafaelMicro/Rafael-IoT-SDK/tags) on GitHub and browse `docs/`.</small>

</div>

<div class="grid cards" markdown>

-   :material-rocket-launch: **Get Started**

    ---

    Install the toolchain, build an example, flash and debug it.

    [:octicons-arrow-right-24: Set up the SDK](sdk/SDK_Setup/sdk_setup.md)

-   :material-microsoft-visual-studio-code: **VS Code Extension**

    ---

    Build, flash, debug and monitor from the Rafael extension.

    [:octicons-arrow-right-24: Extension guide](sdk/SDK_Setup/sdk_extension.md)

-   :material-chip: **Hardware**

    ---

    RAM / flash, clocks, GPIO and flash layout of each chip.

    [:octicons-arrow-right-24: Chip overview](hardware/index.md)

-   :material-access-point: **Development Guides**

    ---

    BLE, BLE Mesh, Zigbee, Thread, Sub-GHz, Mesh It Up and multi-protocol.

    [:octicons-arrow-right-24: SDK architecture](sdk/SDK_Overview/SDK_Application_Overview.md)

-   :material-shield-lock: **OTA & Security**

    ---

    Bootloader, firmware update over the air and Secure Boot.

    [:octicons-arrow-right-24: Bootloader & FOTA](sdk/Fota/RT58x_Bootloader_FOTA_Guide.md)

-   :material-book-open-variant: **Reference**

    ---

    Gateway command manuals and release notes.

    [:octicons-arrow-right-24: Release notes](sdk/RELEASE_NOTES.md)

</div>

## Three steps to your first build

1. **Install** VS Code, the ARM toolchain and the Rafael extension — [Set up the SDK](sdk/SDK_Setup/sdk_setup.md).
2. **Build** an example — [Build your first example](sdk/SDK_Setup/sdk_build_examples.md).
3. **Flash and debug** — [Rafael Extension](sdk/SDK_Setup/sdk_extension.md#download-flash-the-board).

## I want to…

| I want to… | Go to |
|---|---|
| Know how much RAM / flash my chip has | [Chip overview](hardware/index.md) |
| Know which GPIOs exist on my package | [GPIO availability](sdk/SDK_Overview/pin_out.md) |
| Know where my app, OTA bank and NVM live in flash | [Flash layout](sdk/SDK_Overview/Flash_Layout_Overview.md) |
| Update firmware over the air | [Bootloader & FOTA](sdk/Fota/RT58x_Bootloader_FOTA_Guide.md) |
| Change a build option | [Kconfig editor](sdk/SDK_Setup/sdk_extension.md#the-kconfig-editor) |
| Build a Sub-GHz mesh | [Mesh It Up quick start](sdk/SubG/mesh-it-up/Quick-start.md) |
