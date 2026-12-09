---
hide:
  - navigation
  - toc
---

<div class="rafael-hero" markdown>

# Rafael IoT SDK

Rafael Micro RT58x、RT584、RF1301 無線 SoC 開發套件 — BLE、BLE Mesh、Zigbee、Thread、Sub-GHz 與多協定。

[開始使用](sdk/SDK_Setup/sdk_setup.md){ .md-button .md-button--primary }
[下載 SDK](https://github.com/RafaelMicro/Rafael-IoT-SDK){ .md-button }

<small>本文件對應 SDK **{{ sdk_version }}** 與最新 `main` · [版本說明](sdk/RELEASE_NOTES.md) · 要看舊版文件：到 GitHub 開啟該版的 [release tag](https://github.com/RafaelMicro/Rafael-IoT-SDK/tags)，瀏覽 `docs/` 資料夾。</small>

</div>

<div class="grid cards" markdown>

-   :material-rocket-launch: **開始使用**

    ---

    安裝 toolchain、編譯範例、燒錄與除錯。

    [:octicons-arrow-right-24: 安裝 SDK](sdk/SDK_Setup/sdk_setup.md)

-   :material-microsoft-visual-studio-code: **VS Code extension**

    ---

    在 Rafael extension 裡編譯、燒錄、除錯與看 log。

    [:octicons-arrow-right-24: 使用手冊](sdk/SDK_Setup/sdk_extension_user_guide.md)

-   :material-chip: **硬體**

    ---

    各晶片的 RAM / Flash、時脈、GPIO 與 Flash 配置。

    [:octicons-arrow-right-24: 晶片總覽](hardware/index.md)

-   :material-access-point: **開發指南**

    ---

    BLE、BLE Mesh、Zigbee、Thread、Sub-GHz、Mesh It Up 與多協定。

    [:octicons-arrow-right-24: SDK 架構](sdk/SDK_Overview/SDK_Application_Overview.md)

-   :material-shield-lock: **OTA 與安全**

    ---

    Bootloader、無線更新韌體與 Secure Boot。

    [:octicons-arrow-right-24: Bootloader 與 FOTA](sdk/Fota/RT58x_Bootloader_FOTA_Guide.md)

-   :material-book-open-variant: **參考**

    ---

    Gateway command 手冊與版本說明。

    [:octicons-arrow-right-24: 版本說明](sdk/RELEASE_NOTES.md)

</div>

## 三步完成第一次編譯

1. **安裝** VS Code、ARM toolchain 與 Rafael extension — [安裝 SDK](sdk/SDK_Setup/sdk_setup.md)。
2. **編譯**範例 — [編譯第一個範例](sdk/SDK_Setup/sdk_build_examples.md)。
3. **燒錄與除錯** — [extension 使用手冊](sdk/SDK_Setup/sdk_extension_user_guide.md)。

## 我想要…

| 我想要… | 前往 |
|---|---|
| 知道晶片有多少 RAM / Flash | [晶片總覽](hardware/index.md) |
| 知道我的封裝有哪些 GPIO | [GPIO 可用腳位](sdk/SDK_Overview/pin_out.md) |
| 知道 App、OTA bank、NVM 在 Flash 的哪裡 | [Flash 配置](sdk/SDK_Overview/Flash_Layout_Overview.md) |
| 無線更新韌體 | [Bootloader 與 FOTA](sdk/Fota/RT58x_Bootloader_FOTA_Guide.md) |
| 修改編譯選項 | [Kconfig](sdk/SDK_Development/SDK_ConfigurationSystem(Kconfig).md) |
| 建 Sub-GHz mesh 網路 | [Mesh It Up 快速開始](sdk/SubG/mesh-it-up/Quick-start.md) |
