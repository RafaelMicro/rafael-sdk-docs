# Rafael Extension { #rafael-extension }

此 extension 為 VS Code 加入適用於 Rafael Micro **RT58x / RT584 /
RF1301** 晶片的完整工作環境。您可以選擇範例、編譯、燒錄到開發板、進行 debug，並監看 UART 輸出。這些都在側邊欄中完成，不需要輸入編譯指令。

## 目錄 { #contents }

- [安裝](#install)
- [關鍵詞彙](#key-words)
- [側邊欄總覽](#sidebar-overview)
- [Build Configuration](#build-configuration)
- [Build](#build)
- [Kconfig 編輯器](#the-kconfig-editor)
- [建立新專案](#create-a-new-project)
- [韌體戳記（SHA256）](#firmware-stamping-sha256)
- [Download（燒錄開發板）](#download-flash-the-board)
- [Debug](#debug)
- [Serial Monitor](#serial-monitor)
- [SDK Manager](#sdk-manager)
- [文件瀏覽器](#documentation-browser)
- [工具、Toolchain Manager 與設定](#tools-toolchain-manager-and-settings)
- [設定參考](#settings-reference-rafael)
- [疑難排解](#troubleshooting)

## 安裝 { #install }

1. 在 SDK checkout 中找到 `.vsix` 檔案，路徑為
   `tools/rafael_extension/rafael-iot-<version>.vsix`。
2. 在 SDK 根目錄執行以下指令來安裝該檔案：
   ```sh
   code --install-extension tools/rafael_extension/rafael-iot-<version>.vsix
   ```
3. VS Code 會同時安裝 `cortex-debug` debugger extension。
   這會自動完成，不需要另外的步驟。
4. 將您的 `Rafael-IoT-SDK` checkout 作為 VS Code 的工作區資料夾開啟
   （**File > Open Folder…**）。extension 會在工作區根目錄找到檔案
   `cmake/entry.cmake` 並自動啟用。它的圖示隨後會出現在 Activity Bar
   （視窗左側的圖示列）中。
5. 開啟 **Tools & SDK** 區域，並檢查 **Tools** 清單。若 ARM GCC、
   CMake 或 Ninja 沒有顯示版本，請在編譯前自行安裝。
   請參閱 [工具、Toolchain Manager 與設定](#tools-toolchain-manager-and-settings)。

若您是第一次使用此 extension，請開啟 **Help > Welcome > Walkthroughs**，然後選取
**Get started with Rafael IoT SDK**。這個逐步導覽（walkthrough）會以檢查清單的形式呈現相同的步驟。

## 關鍵詞彙 { #key-words }

| 詞彙 | 說明 |
|---|---|
| **SDK root** | 您的 `Rafael-IoT-SDK` 副本的主資料夾。您會在 VS Code 中開啟這個資料夾。 |
| **`.config`** | 位於 SDK root 的單一檔案。它儲存您目前的編譯設定：範例、晶片以及每一個選項。SDK 只會從這一個檔案編譯韌體。 |
| **defconfig** | 針對某一款晶片與開發板預先準備好的設定檔。例如：`default-RT582-EVB.config`。當您選擇晶片時，extension 會將其 defconfig 複製到 `.config`。 |
| **Build configuration** | 三個選擇的組合：專案、晶片/開發板，以及編譯類型（Debug 或 Release）。 |
| **Kconfig** | SDK 的設定系統。請使用 [Kconfig 編輯器](#the-kconfig-editor)檢視與變更設定。請勿手動編輯 `.config`。 |
| **Debug probe** | 連接您的電腦與開發板的 USB 轉接器：**CMSIS-DAP** 或 **SEGGER J-Link**。 |
| **ELF file** | 您編譯完成的韌體，內含 debug 資訊。 |
| **SVD file** | 晶片暫存器的對應表。debugger 使用此檔案來顯示暫存器名稱，而不只是數字。 |

## 側邊欄總覽 { #sidebar-overview }

Activity Bar 中的 Rafael 圖示會開啟一個側邊欄。側邊欄包含以下區域：

| 側邊欄區域 | 功能 |
|---|---|
| **Project** | 選擇範例或您自己的專案。選擇晶片與開發板。在 **Sources** 下查看您的編譯會編譯哪些原始碼檔案。 |
| **Build & Download** | 對目前的編譯設定執行 Build、Rebuild、Clean 與 Download（燒錄）。 |
| **Debug** | 使用已連接的探針啟動 debug 工作階段。 |
| **Serial Monitor** | 開啟開發板 UART 主控台的終端機。 |
| **Tools & SDK** | 查看目前使用的編譯器、CMake、Ninja、OpenOCD 與 J-Link 版本，以及各自的來源。安裝缺少的工具。 |
| **SDK Manager** | 下載、更新及切換 Rafael IoT SDK 的不同版本。 |
| **Documentation** | 不離開 VS Code，即可瀏覽 SDK 自己的 `docs/` 資料夾。 |

齒輪圖示會開啟 **Settings Panel**。此面板可在同一頁編輯所有 `rafael.*` 設定。

## Build Configuration { #build-configuration }

一個 **build configuration**（編譯設定）包含三個部分：專案、晶片/開發板，以及編譯類型（Debug、Release 或其他類型）。狀態列會隨時顯示這三個部分：

```
[icon] helloworld | RT582-EVB | Release     Build     Download     Serial
```

按一下此狀態列項目即可開啟選擇器。您也可以執行
**Rafael: Select Project / Chip / Build Type**。選擇器分為三個步驟：
專案、晶片/開發板，然後是編譯類型。extension 會自動尋找專案。`examples/` 或 `user_project/` 底下任何包含 `default-<chip>-<board>.config` 檔案的資料夾，都會被視為一個專案。

當您選擇晶片時，extension 會將該晶片的 defconfig 複製並覆蓋 SDK 根目錄的 `.config` 檔案。若您保持在**同一個**專案，您對 Kconfig 的變更會保留。若您切換到**不同的**專案，extension 會先請您確認。
這項切換會以新專案自己的 defconfig 覆蓋 `.config`。

## Build { #build }

- 按一下 **Build**。您可以在狀態列與側邊欄中找到此按鈕。您也可以執行
  **Rafael: Build**。這個步驟會在需要時執行 CMake
  configure 步驟，然後執行 Ninja。
- 錯誤與警告會顯示在 **Problems panel** 中。按一下其中一項即可跳到
  該行程式碼。狀態列會以百分比顯示編譯進度。
- 編譯會將輸出檔案寫入
  `<project>/build/<name>_<CHIP>.{elf,bin,hex,map}`。每次編譯成功後，側邊欄的 **Output** 列會顯示 Flash 與 RAM 使用量。
- **Rebuild** 會從頭執行乾淨編譯。**Clean** 會刪除編譯輸出目錄。
- 展開您專案下的 **Sources** 列。此列會列出目前設定實際編譯了哪些原始碼檔案。extension 是從 `compile_commands.json` 讀取這份清單。按一下檔案即可開啟。此列會在您第一次編譯或 configure 步驟之後出現。
- 同一時間只能執行一個編譯。整個 SDK 共用同一個 `.config` 檔案。
- 編譯輸出面板會印出它所執行的確切 `cmake` 與 `ninja` 指令。您可以複製這些指令，在一般終端機或 CI 中重現相同的編譯。在那裡還需要兩個額外步驟：先將專案的 defconfig 複製到 `<sdk>/.config`，並將 SDK 的 `toolchain/` `bin` 資料夾加入 `PATH`。
- 您也可以在 `tasks.json` 中，將一個 build configuration 儲存為 VS Code task：
  ```json
  { "type": "rafael-build", "project": "examples/helloworld",
    "defconfig": "RT582-EVB", "buildType": "Release",
    "problemMatcher": "$rafael-gcc" }
  ```

## Kconfig 編輯器 { #the-kconfig-editor }

執行 **Rafael: Open Kconfig Editor**。您也可以從側邊欄的 **Project** 區域開啟。

編輯器有三個部分：左側是類別清單，右側是該類別的選項，底部是詳細資訊面板。詳細資訊面板會顯示說明文字、選項的類型、目前的值，以及某個選項為何啟用或停用。

| 檔案 | 說明 |
|---|---|
| `<sdk>/.config` | 您的工作設定檔。**Save** 會寫入此檔案。SDK 只會從此檔案編譯。 |
| `<project>/default-<chip>-<board>.config` | 範本檔案。當您切換專案或晶片時，extension 會將此檔案複製並覆蓋 `.config`。除非您要求，否則編輯器不會寫入此檔案。 |

一般的 **Save** 只會在您編譯*同一個*專案時保留您的變更。若您切換專案或晶片，extension 會重新套用該專案的 defconfig，您的變更就會遺失。若要讓變更永久生效，請使用
**Save ▾ → "Save as this example's default"**。此指令會在請您確認後，將您的變更寫回該範例自己的 `default-*.config` 檔案。

若編輯器開啟時，編譯變更了 defconfig，編輯器會自動重新載入。若您有尚未儲存的編輯，編輯器會改為發出警告，不會捨棄您的工作。

編輯器有兩種模式。工具列中的標記會隨時顯示目前的模式：

- **`menuconfig`** — 完整編輯器。它會即時檢查選項的相依性、將無法使用的選項反灰，並顯示說明文字。此模式需要
  `python` 與 `pip install kconfiglib`。
- **`text mode (limited)`** — 備援模式。當編輯器找不到 Python 或 `kconfiglib` 時會使用此模式。此模式只顯示 `.config` 中已存在的選項，不檢查相依性，也沒有說明文字。若 Python 已安裝但找不到，請將 `rafael.kconfig.pythonPath` 設為其完整路徑，然後按一下 **Reload**。

## 建立新專案 { #create-a-new-project }

執行 **Rafael: Create / Copy Project (template or example)**。這會開啟一個三步驟精靈：名稱、基底，然後是晶片。基底可選擇空白範本（`examples/template/application`）或任何現有範例的複本。

extension 會在 `user_project/<name>` 底下建立專案。這是自訂專案唯一支援的位置。extension 會自動設定 defconfig。新專案會立即成為您目前的編譯設定。

## 韌體戳記（SHA256） { #firmware-stamping-sha256 }

每次編譯成功之後，extension 會將映像檔大小與整個映像檔的 SHA256 checksum 寫入 `.bin` 與 `.hex` 檔案。此步驟是自動執行的。

它只會寫入已預留空白 `BUILD_INFO` 空間來存放這兩個值的映像檔。沒有 `Version_Information` 的專案不會被處理。已經蓋過戳記的映像檔也不會被處理。

請在 Output 面板中查看 `SHA256 stamped: <digest>` 這一行。若只有 `.bin` 檔案能夠蓋上戳記，或您嘗試下載一個從未蓋過戳記的 `.hex` 檔案（Download 預設使用 `.hex` 檔案），您會看到警告。

## Download（燒錄開發板） { #download-flash-the-board }

- 按一下 **Download**。這個步驟會將目前編譯設定的韌體燒錄到開發板。進度會經過三個階段：erase（清除）、
  program（寫入）與 verify（驗證）。
- 使用 **Set Download Target Binary** 來選擇要燒錄的其他檔案。
- Download 與 Erase 會在 **Rafael Download** 工作中執行。此工作會重複使用同一個終端機分頁。Build 則使用自己的 **Rafael Build** 分頁。

**extension 使用哪一個探針。** 側邊欄的 **Debug Probe** 列一律會標示
extension 將使用的探針。這可能是您所選擇的探針，或是 extension 找到的第一個探針（例如
`COM106 (auto)`）。執行 **Rafael: Select Debug Probe**，或按一下此列，即可選擇探針。
此選擇僅在目前的 VS Code 視窗中有效。選擇器一律提供 **Auto** 選項，讓您清除選擇。

只有在連接了兩個以上的探針時，所選的探針才有意義。若您拔除了所選的探針，且只剩下一個探針，extension 會使用那一個，此列也會告訴您（例如
`COM9 (pinned ABC123 not attached)`）。若仍連接著兩個以上的探針，Download 與 Debug 會停止，此列會變成警告。請按一下此列重新選擇。若要在 VS Code 重新啟動後仍保留選擇，請手動設定 `rafael.debug.probeSerial`。

此 extension 支援兩種探針類型：**CMSIS-DAP** 與 **SEGGER
J-Link**。CMSIS-DAP 可搭配 SDK 已內附的 OpenOCD 工具使用，不需要額外安裝。若使用 J-Link 探針，請安裝 SEGGER 的 J-Link
Software Pack。若 extension 沒有偵測到它，請將
`rafael.tools.jlinkPath` 設為安裝**資料夾**。在 Windows 上，您必須
安裝 J-Link Software Pack。沒有它的話，SEGGER 自己的驅動程式會阻止
OpenOCD 存取探針。在 Linux 上，J-Link Software Pack 是選用的。沒有它時，將改由 SDK 內附的 OpenOCD 驅動 J-Link 探針。若 extension 找不到任何探針，請執行 **Rafael: Probe Diagnostics** 來檢查您的電腦能看到什麼。

**若您沒有 debug 探針，請使用 ISP Lite。** ISP Lite 是內建的 UART
下載工具，不需要外部工具。執行
**Rafael: Download via UART (ISP Lite)**：

1. 選取連接埠，然後按一下 **Connect**。之後請將開發板重新上電（power-cycle）。ISP 模式在重設之後只會維持開啟約 50 毫秒，所以請在重設開發板之前先連線。extension 連線成功後，狀態圓點會變成綠色，面板會顯示 flash 大小、晶片 ID 與晶片系列。
2. 按一下 **Download**。執行期間請勿重設開發板。一次 **Connect** 工作階段可支援多次下載。

在您連線之前，**Download** 與 **Erase Chip…** 按鈕會保持停用。若您按下 **Disconnect**、關閉面板，或某項操作失敗，連線就會結束。若要再次連線，請再次將開發板重新上電。

**Application image** 列預設使用您目前的編譯結果。**Bootloader image** 列是選用的，預設為空白。錯誤的 bootloader 會讓開發板無法啟動，所以 extension 絕不會替您填入這一列。`.bin` 檔案需要位址（`.hex` 檔案已內建位址）。extension 會根據您的 build configuration 或所連接的晶片猜測此位址，您可以變更它。

若所連接的晶片與您的 build configuration 不符，面板會顯示警告與 `⚠ Connected`，但仍允許您繼續。

**Erase whole area**（一個核取方塊）：

| 核取方塊 | 會清除的內容 |
|---|---|
| 關閉（預設） | 僅清除您的映像檔實際使用到的 flash sector |
| 開啟 | 整個應用程式區域 |
| 開啟，並搭配 bootloader 映像檔 | bootloader 區域與應用程式區域 |

以上任何一種都不會清除 MP calibration sector。**Erase Chip…** 是另一個獨立的動作。它只會清除，不會寫入任何內容。

## Debug { #debug }

按一下側邊欄中的 **Debug**。您也可以執行 **Rafael: Start Debug**：

1. extension 會自動偵測已連接的探針。**Debug** 區域開啟期間，它每 3 秒會再檢查一次。
2. OpenOCD 會啟動並作為 GDB server。若使用 J-Link 探針，則改為啟動 SEGGER 自己的 J-Link
   GDB Server。`cortex-debug` extension 會連線到這個
   server，並使用您編譯產生的 ELF 檔案與晶片的 SVD 檔案。
3. 您可以使用 breakpoint、單步執行、變數檢視，以及周邊暫存器的即時檢視。

工作階段執行時，除錯工具列有以下按鈕：

| 按鈕 | 功能 | 快捷鍵 |
|---|---|---|
| Reset Device | 重設程式 | |
| Continue | 繼續執行 | F5 |
| Step Over | 執行目前這一行，停在此函式的下一行 | F10 |
| Step Into | 進入被呼叫的函式 | F11 |
| Step Out | 執行到目前函式返回為止 | Shift+F11 |
| Restart | 重新啟動除錯工作階段 | Ctrl+Shift+F5 |
| Stop | 停止除錯工作階段 | Shift+F5 |

**Run and Debug** 檢視會顯示以下面板：

- **Variables** — 目前範圍內變數的值。您可以修改它們。
- **Watch** — 您選擇追蹤的變數或運算式。
- **Call Stack** — 目前的函式呼叫序列。
- **Breakpoints** — 所有 breakpoint。您可以逐一啟用或停用。
- **XPeripherals** — 晶片的周邊暫存器，以名稱顯示，名稱取自 SVD 檔案。
- **Debug Console** — debugger 指令與程式輸出。例如 `-exec x/10x <addr>` 會印出 10 個 word 的記憶體。若需要完整的 hex 記憶體檢視，請另外安裝 `mcu-debug.memory-view` extension。

`cortex-debug` 是必要的。若您已將它移除，**Start Debug** 會告知您，並提供一個按鈕讓您重新安裝。

按下 `F5` 也會啟動 debug 工作階段。這會使用一個範本
`.vscode/launch.json` 檔案，SDK 會在每次 configure 步驟時重新產生它。`F5` 不會選擇特定的探針。若連接了多個探針，請改用側邊欄的 **Start Debug**，而不要按 `F5`。

## Serial Monitor { #serial-monitor }

按一下狀態列中的 **Serial**。您也可以執行
**Rafael: Open Serial Monitor**。先選擇連接埠，再選擇鮑率。監視器會以終端機分頁開啟。您可以分割此分頁，也可以同時開啟多個連接埠。

- Enter 鍵會傳送行結尾字元，由 `rafael.serial.lineEnding` 控制使用哪一種。預設為 CR。
- 若裝置不會回傳您輸入的字元，請開啟 `rafael.serial.localEcho` 以在畫面上看到它們。
- **Disconnect** 會釋放連接埠，面板仍保持開啟。**Reconnect**
  會再次開啟連接埠。拔除再重新插上開發板之後，也請使用 **Reconnect**。
- **Break** 會傳送序列 break 訊號。
- **Clear** 只會清除畫面。連線與任何記錄功能會繼續執行。
- 按一下 **Log**（或執行 **Rafael: Serial Monitor: Start/Stop Logging**），即可將收到的資料寫入檔名含有時間戳記的檔案。您可以在記錄期間開啟此檔案閱讀。記錄進行中，請勿從編輯器**儲存**該檔案，因為儲存會取代檔案中已有的內容。

## SDK Manager { #sdk-manager }

**SDK Manager** 側邊欄檢視會列出來自 GitHub 的 SDK 版本。您可以從這裡安裝某個版本、更新其 submodule、將它作為工作區開啟，或移除它。安裝位置來自 **Settings Panel** 中的 *SDK Install Path*。

若要切換版本，請開啟**不同的資料夾**。請在某個版本上按一下滑鼠右鍵，然後選擇
**Open as Workspace**（會開啟新視窗）或 **Open SDK Folder in
Explorer**。每個視窗會記住自己的 build configuration。

`user_project/` 資料夾**不會**自行移到新的 SDK 版本。若您希望在較新的 SDK 版本上使用相同的自訂專案，請手動複製它們。

## 文件瀏覽器 { #documentation-browser }

**Documentation** 側邊欄檢視會以兩層清單顯示 SDK 自己的 `docs/` 資料夾。按一下檔案即可在 VS Code 的 Markdown 預覽中開啟。在您開啟 SDK 資料夾之前，此檢視是空的。當 `docs/` 變更時，它會自行更新。

## 工具、Toolchain Manager 與設定 { #tools-toolchain-manager-and-settings }

**Tools**（位於 **Tools & SDK** 之下）會列出所有使用中的工具：ARM GCC、CMake、
Ninja、OpenOCD 與 SEGGER J-Link。每一列會顯示版本與來源
（**SDK bundled**、**from settings** 或 **from PATH**）。在列上按一下滑鼠右鍵：

- **Change path…** 會指定某一個特定的安裝。此選擇一律優先於 SDK 自己內附的 toolchain。
- **Reset to auto** 會移除您的選擇。extension 會恢復自動尋找該工具。

若某一列沒有顯示版本，表示 extension 找不到該工具。請自行安裝 ARM
GCC、CMake 與 Ninja，並將每一個加入 PATH。請參閱
[設定指南，「Install the ARM toolchain」](sdk_setup.md#3-install-the-arm-toolchain-and-add-it-to-the-path)。
若只是 CMake 與 Ninja，另一種方式是執行
**Rafael: Install / Manage Toolchain**。這會透過您系統自己的套件管理員（winget、Homebrew、apt、dnf、pacman 或
zypper）安裝它們。此指令不會安裝 ARM GCC。

**CMake 必須是 3.24 至 3.31 版。** CMake 4.x 會破壞 SDK 內建的 mbedTLS。toolchain manager 只會提供支援的版本。若您已安裝過新的 CMake，manager 會發出警告。請使用 **Set CMake Path…** 來修正。

**Settings Panel** 可在同一頁編輯所有 `rafael.*` 設定。請從側邊欄的齒輪圖示開啟，或執行 **Rafael: Open Settings Panel**。

## 設定參考（`rafael.*`） { #settings-reference-rafael }

| 設定 | 說明 |
|---|---|
| `sdk.path` | 手動設定的 SDK root 資料夾。保持空白則由 extension 自行尋找。 |
| `kconfig.pythonPath` | Kconfig 編輯器的 menuconfig 模式所使用的 Python 程式（需要 `kconfiglib`）。保持空白則使用 `PATH` 中的 `python3` 或 `python`。 |
| `tools.gccPath` / `cmakePath` / `ninjaPath` / `openocdPath` | 手動設定的工具路徑。extension 依此順序檢查：此設定、SDK 內附的副本，然後是 `PATH`。 |
| `tools.jlinkPath` | SEGGER J-Link 的安裝**資料夾**（不是程式檔案本身）。只有使用 J-Link 探針時才需要。保持空白則自動偵測找到的最新安裝。 |
| `build.configureOnSelect` | 在您選擇專案、晶片或編譯類型之後，執行一次快速的 CMake configure 步驟（約 1 秒）。這會立即填入 **Sources** 清單。若您手動編輯 `.vscode/launch.json`，請將此項關閉，因為 configure 步驟會重寫該檔案。 |
| `flash.openocdArgs` | 加在 Download 或 Erase 指令之前的額外參數。 |
| `serial.baudRate` | **僅限 Serial Monitor** 的預設鮑率。ISP Lite 會忽略此設定。有效範圍：1200 至 4000000。 |
| `serial.lineEnding` / `localEcho` | Serial Monitor 的行為，說明於 [Serial Monitor](#serial-monitor)。 |
| `debug.gdbPath` | 預設值為 `arm-none-eabi-gdb`，意思是：使用已解析出的 ARM GCC 旁邊的 `gdb` 程式；若找不到，則使用 `PATH`。任何其他值都會原樣使用。 |
| `debug.svdPath` | 覆蓋 extension 自動選取的 SVD 檔案。 |
| `debug.openocdArgs` | debug 工作階段的 OpenOCD 額外參數（與 `flash.openocdArgs` 分開）。 |
| `debug.interfaceCfg` / `gdbPort` / `adapterSpeed` | OpenOCD debug 工作階段的選項。`adapterSpeed` 設定 SWD 時脈速度，這同樣適用於 J-Link。設為 `0` 則由 target script 決定。`gdbPort` 接受 1024 至 65535 的值。 |
| `debug.probeSerial` | 以序號指定、可在重新啟動後保留的探針選擇。保持空白則使用找到的第一個探針。**Rafael: Select Debug Probe** **不會**變更此設定。該指令的選擇僅在單一視窗內有效，且在該視窗開啟期間會覆蓋此設定。 |

extension 仍會讀取舊的 `mcuBuild.*` 名稱下的舊設定（來自 extension 更名之前）。

## 疑難排解 { #troubleshooting }

| 問題 | 解決方式 |
|---|---|
| 執行會進入睡眠的韌體後，開發板沒有回應（`Error connecting DP: cannot read IDR`） | 深度睡眠也會關閉 debug port。Download、Erase 與 Debug 會以 reset-and-connect 步驟自動重試。請在 Output 面板中尋找 `woke the target on attempt 1`。若問題持續，請按一下（不要按住）開發板的 **RESET** 按鈕，然後立即重試，或使用完全不使用 debug port 的 **ISP Lite**。Erase 仍需要 debug port。J-Link 使用者不受影響。 |
| 「No Rafael IoT SDK detected」 | 您的工作區資料夾內需要有 `cmake/entry.cmake` 檔案。或手動設定 `rafael.sdk.path`。 |
| 因缺少工具而編譯失敗，或 **Tools** 沒有顯示 ARM GCC、CMake 或 Ninja 的版本 | 請自行安裝該工具並加入 PATH。請參閱[設定指南，「Install the ARM toolchain」](sdk_setup.md#3-install-the-arm-toolchain-and-add-it-to-the-path)。若只是 CMake 與 Ninja，您也可以改為執行 **Rafael: Install / Manage Toolchain**。 |
| 工具版本錯誤，或您想使用不同的編譯器 | 在 **Tools** 中對工具按一下滑鼠右鍵，然後選擇 **Change path…** 或 **Reset to auto**。 |
| 「The .config does not select any example」 | 在 Kconfig 編輯器的 **Select Application** 之下，選擇一個特定範例。只選擇類別（Bluetooth、Zigbee 等）是不夠的。 |
| 編譯錯誤沒有顯示在 Problems panel 中 | 請確認編譯是透過 extension 或 `rafael-build` task 執行，而不是透過一般終端機。 |
| 開啟資料夾時出現「Select a Configure Preset」或「Select a Kit」彈出視窗 | 此彈出視窗來自 **CMake Tools** extension。請在 SDK 資料夾的工作區設定中加入 `"cmake.configureOnOpen": false` 來停止它。 |
| Kconfig 編輯器的標記顯示「text mode (limited)」 | 請安裝 Python 3，然後執行 `pip install kconfiglib`。或手動設定 `rafael.kconfig.pythonPath`，然後按一下 **Reload**。 |
| 「我儲存了變更，但它消失了」 | **Save** 會寫入 `.config`，下次切換專案或晶片時會被覆蓋。請使用 **Save ▾ → "Save as this example's default"**（請參閱 [Kconfig 編輯器](#the-kconfig-editor)）。 |
| Download 顯示「No OpenOCD target script known」 | defconfig 的 `CONFIG_CHIP` 值不是 extension 所認得的值。extension 預期的是 RT58x、RT584 或 RF1301。 |
| extension 找不到 J-Link，或使用 J-Link 時 Download/Debug 失敗 | 請確認已安裝 J-Link Software Pack。若它不在一般位置，請將 `rafael.tools.jlinkPath` 設為其安裝**資料夾**。執行 **Rafael: Probe Diagnostics**。 |
| 公司防火牆或 proxy 封鎖 SDK 下載 | 版本清單會退而使用 `git ls-remote`，它使用 git 自己的 proxy 與憑證設定。請設定 `git config --global http.proxy`（若 proxy 會攔截 HTTPS，也請設定 `http.sslCAInfo`）。若仍然失敗，請手動安裝 SDK，然後使用 **Open Folder**。 |
| 「SDK is incomplete: its components/ submodule failed to download」 | 請在該訊息上按一下 **Retry Submodules**。或在 **SDK Manager** 中對該版本按一下滑鼠右鍵，然後選擇 **Update Submodules**。 |
| 序列埠忙碌中 | 同一時間只有一個程式可以使用 COM port。若 Serial Monitor 正在使用它，請先按一下 **Disconnect**。 |
| 在 Linux 上：開啟連接埠時出現「Permission denied」，或 OpenOCD 看不到探針 | 您的 `udev` 規則或 `dialout` 群組尚未設定。請參閱 [WSL 設定](sdk-wsl-setup.md)。 |
| Multi-root 工作區 | SDK 資料夾不必是您工作區中的第一個資料夾。extension 一律會將 `.vscode/launch.json` 與 `c_cpp_properties.json` 寫入實際存放 SDK 的資料夾。 |
