# SoC 平台 — 快速入門 { #soc-platform-getting-started }

本頁說明如何設定您的開發環境，也說明 SDK 的組織方式，以及如何編譯您的第一個專案。

## 支援的晶片 { #supported-chips }

| 系列 | 核心 | Flash |
|---|---|---|
| RT581, RT582 | Cortex-M3 | 1 MB |
| RT583 | Cortex-M3 | 2 MB |
| RF1301 | Cortex-M33 | 1 MB |
| RT584H, RT584L | Cortex-M33 | 2 MB |
| RT584HA4 | Cortex-M33 | 4 MB |

SDK 支援下列協定：BLE、BLE Mesh、Zigbee、OpenThread、Sub-G 與多協定 RCP。

## 1. 所需項目 { #1-what-you-need }

- 一支 debug probe。可使用 SEGGER J-Link 轉接器，或 Rafael CMSIS-DAP probe。
- 一片對應您目標晶片的 EVK。請使用 20-pin SWD 連接器將 EVK 連接到 probe。
- VS Code，並已安裝 Rafael VS Code 擴充套件。
- ARM toolchain、CMake 與 Ninja，且需位於 PATH 中。Windows、原生 Linux 與 WSL 各自擁有
  獨立的 PATH，請在您使用的每個系統中設定 PATH。

完整的逐步說明（含圖片）請參閱[設定指南](../SDK_Setup/sdk_setup.md)。
若您使用 J-Link probe，另請參閱 [J-Link 設定](../SDK_Setup/sdk-setup-jlink.md)。

## 2. SDK 的組織方式 { #2-how-the-sdk-is-organized }

SDK 共有四個軟體層：

```
Application            your example or project code
        |
Middleware              protocol stacks: BLE, BLE Mesh, Zigbee, OpenThread, Sub-G, 802.15.4 MAC
        |
HOSAL                    portable peripheral API (UART, timer, GPIO, ...)
        |
Chip driver              register-level driver for your specific chip
```

FreeRTOS 執行於這四層之下。應用程式與各協定堆疊皆以 FreeRTOS
task 的形式執行。應用程式程式碼必須使用 HOSAL API 存取周邊，請勿直接存取晶片的暫存器，
這樣同一份應用程式程式碼才能在不同晶片上執行。

此架構反映在 SDK 的目錄樹中：

```
Rafael-IoT-SDK/
├── cmake/            build-system scripts (CMake DSL, toolchain, compiler flags)
├── components/       common/  cpc/  libc/  network/ (protocol stacks)  platform/ (HOSAL + chip drivers)  utility/
├── config/            Kconfig files that build up your project's .config
├── docs/              you are here
├── examples/          one directory per protocol family, each example has a default-<CHIP>-<BOARD>.config
├── scripts/           CI build scripts (daily, QA, and library builds)
├── thirdparty/        FreeRTOS, TensorFlow Lite Micro
├── toolchain/         toolchain install notes; installing on the PATH is recommended
├── tools/             flashing, debugging, and production tools, plus the Rafael VS Code extension
└── user_project/      your own project, outside the examples directory
```

## 3. 編譯、燒錄與除錯 { #3-build-flash-and-debug }

請在 Rafael 擴充套件的側邊欄中執行下列步驟：

1. 在 **Build Configuration** 中，選擇您的專案、晶片與電路板。
2. 按下 **Build**。
3. 按下 **Download** 將韌體燒錄到電路板。
4. 按下 **Debug** 啟動除錯工作階段。

完整細節請參閱 [Rafael 擴充套件](../SDK_Setup/sdk_extension.md)。日常工作中，您
不需要手動輸入編譯指令，擴充套件會為您執行相同的 CMake configure 步驟與
Ninja 編譯。您也可以不使用擴充套件，直接從命令列編譯。請參閱
[編譯範例，「從命令列編譯」](../SDK_Setup/sdk_build_examples.md#building-from-the-command-line)。

範例請參閱[編譯範例](../SDK_Setup/sdk_build_examples.md)，其中示範如何
編譯並燒錄 `helloworld` 範例。

## 4. 開始您自己的應用程式 { #4-start-your-own-application }

燒錄應用程式之前，請先燒錄 bootloader。空白的晶片若沒有 bootloader，就無法啟動應用程式
映像檔。**Download** 不會寫入 bootloader。

1. 在 `examples/bootloader-app/Prebuild/` 中找到您晶片的預先編譯 bootloader。
2. 執行 **Rafael: Download via UART (ISP Lite)**，然後連線到電路板。
3. 將預先編譯的檔案放入 **Bootloader image** 列。
4. 按下 **Download**。

請參閱 [Rafael 擴充套件，「Download」](../SDK_Setup/sdk_extension.md#download-flash-the-board)。若要
修改 bootloader 本身，請編譯 `examples/bootloader-app`。其原始碼為 `main.c`、`bootloader.c`、
`isp.c` 與 `slip.c`。`components/platform/soc/<family>/<family>_bootloader/` 僅存放其
linker script 與 startup 程式碼。

若要建立您自己的專案：

1. 執行指令 **Rafael: Create / Copy Project**。
2. 選擇空白範本，或選擇複製一個既有範例。
3. 選擇您的晶片。

擴充套件會在 `user_project/<name>` 中建立專案，並同時設定好編譯環境。詳細資訊請參閱
[Rafael 擴充套件，「建立新專案」](../SDK_Setup/sdk_extension.md#create-a-new-project)。

在 SDK 本身的 `examples/` 目錄中新增範例，與在 `user_project/` 中建立您自己的專案是不同的工作，
只有 SDK 維護人員才會進行前者。
