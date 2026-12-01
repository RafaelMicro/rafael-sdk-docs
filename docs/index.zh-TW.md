---
hide:
  - navigation
  - toc
---

# Rafael IoT SDK

Rafael Micro RT58x、RT584、RF1301 無線 SoC 的 SDK：BLE、BLE Mesh、Zigbee、Thread、Sub-GHz 與多協定。

!!! note "翻譯說明"
    尚未翻譯的頁面會自動顯示英文版。

<div class="grid cards" markdown>

-   :material-rocket-launch: **快速開始**

    ---

    安裝 VS Code、toolchain 與 Rafael 擴充套件，編譯並燒錄第一個範例。

    [:octicons-arrow-right-24: 安裝 SDK](sdk/SDK_Setup/sdk_setup.md)

-   :material-chip: **硬體**

    ---

    各晶片規格、RAM / Flash、時脈、GPIO 可用腳位與 Flash 配置。

    [:octicons-arrow-right-24: 晶片總覽](hardware/index.md)

-   :material-access-point: **協定指南**

    ---

    BLE、BLE Mesh、Zigbee、Thread、Sub-GHz 與多協定開發指南。

    [:octicons-arrow-right-24: BLE 使用手冊](sdk/BLE/RT58x_BLE_SDK_User_Guide.md)

-   :material-book-open-variant: **參考**

    ---

    Kconfig、CMake 編譯流程、指令手冊與版本說明。

    [:octicons-arrow-right-24: 版本說明](sdk/RELEASE_NOTES.md)

</div>

## 三步完成第一次編譯

1. **安裝** VS Code、ARM toolchain 與 Rafael 擴充套件 — [安裝 SDK](sdk/SDK_Setup/sdk_setup.md)。
2. **編譯**範例 — [編譯第一個範例](sdk/SDK_Setup/sdk_build_examples.md)。
3. **燒錄與除錯** — [擴充套件使用手冊](sdk/SDK_Setup/sdk_extension_user_guide.md)。

## 我想要…

| 我想要… | 前往 |
|---|---|
| 知道晶片有多少 RAM / Flash | [晶片總覽](hardware/index.md) |
| 知道我的封裝有哪些 GPIO | [GPIO 可用腳位](sdk/SDK_Overview/pin_out.md) |
| 知道 App、OTA bank、NVM 在 Flash 的哪裡 | [Flash 配置](sdk/SDK_Overview/Flash_Layout_Overview.md) |
| 空中更新韌體 | [Bootloader 與 FOTA](sdk/Fota/Bootloader_FOTA_Guide.md) |
| 開啟 Secure Boot | [Secure Boot（RT584）](sdk/Fota/RT584_Secure_Boot_User_Manual.md) |
| 修改編譯選項 | [Kconfig](sdk/SDK_Development/SDK_ConfigurationSystem(Kconfig).md) |
