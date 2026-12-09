# Rafael IoT SDK Extension — 使用者指南 { #rafael-iot-sdk-extension-user-guide }

Rafael IoT SDK Extension 是一個在 VS Code 內執行的工具。

這個工具可協助您完成四件事：

1. 為 Rafael 晶片編譯韌體。
2. 將韌體傳送到開發板。
3. 在開發板上 debug 韌體。
4. 監看來自開發板的訊息。

您不需要輸入編譯 command，只要在 VS Code 中按一下按鈕即可。

## 目錄 { #contents }

1. [關鍵詞彙](#1-key-words)
2. [Build configuration](#2-build-configuration)
3. [編譯](#3-building)
4. [Kconfig 編輯器](#4-the-kconfig-editor)
5. [建立新專案](#5-creating-new-projects)
6. [韌體戳記（SHA256）](#6-firmware-stamping-sha256)
7. [Download（燒錄開發板）](#7-downloading-programming-the-board)
8. [Debug](#8-debugging)
9. [Serial monitor](#9-serial-monitor)
10. [SDK manager](#10-sdk-manager)
11. [文件瀏覽器](#11-documentation-browser)
12. [工具、toolchain manager 與 Settings panel](#12-tools-toolchain-manager-and-settings-panel)
13. [設定參考](#13-settings-reference-rafael)
14. [疑難排解](#14-troubleshooting)

---

## 1. 關鍵詞彙 { #1-key-words }

此表格說明本指南中使用的詞彙。請先閱讀此表格。

| 詞彙 | 簡單說明 |
|---|---|
| **SDK root** | 您的 `Rafael-IoT-SDK` 副本的主資料夾。您會在 VS Code 中開啟這個資料夾。 |
| **`.config`** | 位於 SDK root 的單一檔案。它儲存您目前的編譯設定：範例、晶片以及每一個選項。SDK 只會從這一個檔案編譯韌體。 |
| **defconfig** | 針對某一款晶片與開發板預先準備好的設定檔。例如：`default-RT582-EVB.config`。當您選擇晶片時，extension 會將其 defconfig 複製到 `.config`。 |
| **Build configuration** | 三個選擇的組合：專案、晶片/開發板，以及編譯類型（Debug 或 Release）。您隨時可以在狀態列中看到這三個選擇。 |
| **Kconfig** | SDK 的設定系統。Linux 與 Zephyr 使用相同的系統。請使用 Kconfig 編輯器（第 4 節）檢視與變更設定。請勿手動編輯 `.config`。 |
| **Debug probe** | 一個小型 USB 轉接器，用來連接您的電腦與開發板。有兩種：**CMSIS-DAP**（搭配 SDK 內已有的工具使用）與 **SEGGER J-Link**（搭配 SEGGER 自己的工具使用）。 |
| **ELF file** | 您編譯完成的韌體，內含 debug 資訊。 |
| **SVD file** | 晶片暫存器的對應表。debugger 使用此檔案來顯示暫存器名稱，而不只是數字。 |

---

## 2. Build configuration { #2-build-configuration }

一個 **build configuration**（編譯設定）由三個選擇組成：專案、晶片/開發板，以及編譯類型。您可以在視窗底部的狀態列看到這三個選擇：

```
[icon] helloworld | RT582-EVB | Release     Build     Download     Serial
```

- 按一下此狀態列項目，或執行 **Rafael: Select Project / Chip / Build
  Type**。選擇器會開啟。先選擇專案，再選擇晶片/開發板，然後選擇編譯類型。
- extension 會為您尋找專案。`examples/` 或
  `user_project/` 底下任何含有 `default-<chip>-<board>.config` 檔案的資料夾都是一個專案。
- 當您選擇晶片時，extension 會將該晶片的 defconfig 複製並覆蓋
  `.config`。
  - 若您保持在**同一個**專案，您對 Kconfig 的編輯會保留。
  - 若您切換到**不同的**專案，extension 會先詢問您。
    這項切換會以新專案自己的 defconfig 取代 `.config`。

## 3. 編譯 { #3-building }

- 按一下 **Build**。您可以在狀態列與側邊欄中找到此按鈕。或執行 **Rafael: Build**。這個步驟會先執行 CMake，再執行 Ninja。
- 錯誤與警告會顯示在 **Problems panel** 中。按一下錯誤即可跳到
  該行程式碼。狀態列會以百分比顯示編譯進度。
- 編譯會建立以下檔案：`<project>/build/<name>_<CHIP>.elf`、
  `.bin`、`.hex` 與 `.map`。每次編譯之後，側邊欄的 **Output** 列
  會顯示韌體使用了多少 Flash 與 RAM。
- **Rebuild** 會先刪除舊的編譯檔案，再從頭重新編譯。
- **Clean** 只會刪除編譯輸出資料夾。
- 展開您專案下的 **Sources** 列。此列會列出目前編譯所使用的每一個原始碼檔案。按一下檔案即可開啟。此列會在您第一次編譯之後出現。
- 同一時間只能執行一個編譯。整個 SDK 共用同一個 `.config` 檔案。
- 編譯輸出面板會印出它所使用的確切 `cmake` 與 `ninja` command。您可以複製這些 command，在一般終端機或 CI 系統中執行相同的編譯。在那裡還需要兩個額外步驟：先將專案的 defconfig 複製到 `<sdk>/.config`，並將 SDK 的 `toolchain/` `bin` 資料夾加入 `PATH`。
- 您也可以在 `tasks.json` 中，將一個 build configuration 儲存為 VS Code task：
  ```json
  { "type": "rafael-build", "project": "examples/helloworld",
    "defconfig": "RT582-EVB", "buildType": "Release",
    "problemMatcher": "$rafael-gcc" }
  ```

---

## 4. Kconfig 編輯器 { #4-the-kconfig-editor }

執行 **Rafael: Open Kconfig Editor**。您也可以從側邊欄的 **Project** 群組開啟。

編輯器有三個部分：左側是類別清單，右側是該類別的選項，底部是詳細資訊面板。詳細資訊面板會顯示說明文字、選項的類型、目前的值，以及某個選項為何啟用或停用。

**編輯器會變更的檔案：**

| 檔案 | 說明 |
|---|---|
| `<sdk>/.config` | 您的工作設定檔。**Save** 會寫入此檔案。SDK 只會從此檔案編譯。 |
| `<project>/default-<chip>-<board>.config` | **唯讀**的範本檔案。當您切換專案或晶片時，extension 會將此檔案複製並覆蓋 `.config`。除非您要求，否則編輯器不會寫入此檔案。 |

一般的 **Save** 不會永久有效。若您切換專案或晶片，extension 會再次將範本複製並覆蓋 `.config`，您的編輯就會消失。

**若要讓編輯永久生效**，請使用 **Save ▾ → "Save as this example's
default"**。此 command 會將 `.config` 複製回該範例自己的
`default-*.config` 檔案。編輯器會先請您確認。此檔案由 SDK 的 git 歷史記錄追蹤。

若編輯器開啟時，編譯變更了 defconfig，編輯器會自動重新載入。若您有尚未儲存的編輯，編輯器會改為發出警告，不會捨棄您的工作。

**兩種模式。** 工具列中的標記會隨時顯示目前的模式。

- **`menuconfig`**。這是完整編輯器。它會即時檢查選項的相依性、將無法使用的選項反灰，並顯示說明文字。此模式需要 `python` 與 `pip install kconfiglib`。
- **`text mode (limited)`**。這是簡易的備援模式。當編輯器找不到 Python 或 `kconfiglib` 時會使用此模式。此模式只顯示 `.config` 中已有的選項，不檢查相依性，也沒有說明文字。
  若 Python 已安裝但找不到，請將 `rafael.kconfig.pythonPath` 設為
  其完整路徑，然後按一下 **Reload**。

## 5. 建立新專案 { #5-creating-new-projects }

執行 **Rafael: Create / Copy Project (template or example)**。會開啟一個包含三個步驟的精靈：

1. 為您的專案輸入名稱。
2. 選擇起點：空白範本
   （`examples/template/application`），或任何現有範例的複本。
3. 選擇晶片。

extension 會在 `user_project/<name>` 底下建立您的專案。這是編譯系統針對您自己的專案唯一支援的資料夾。extension 會為您設定 defconfig。您的新專案會立即成為作用中的 build configuration。

## 6. 韌體戳記（SHA256） { #6-firmware-stamping-sha256 }

每次編譯成功之後，extension 會在韌體映像檔中寫入兩個值：映像檔大小，以及整個映像檔的 SHA256 checksum。`.bin` 檔案與 `.hex` 檔案都會寫入這些值。此步驟是自動執行的，您不需要將它開啟。

此步驟是安全的。它只會寫入已預留空白 `BUILD_INFO` 空間來存放這兩個值的映像檔。沒有 `Version_Information` 的專案不會被處理。已經蓋過戳記的映像檔也不會被處理。

請在 Output 面板中查看 `SHA256 stamped: <digest>` 這一行。此行確認該步驟已執行。若只有 `.bin` 檔案能夠蓋上戳記，或您嘗試下載一個從未蓋過戳記的 `.hex` 檔案（Download 預設使用 `.hex` 檔案），您會看到警告。

---

## 7. Downloading (programming the board) { #7-downloading-programming-the-board }

- 按一下 **Download**。這個步驟會將韌體傳送到開發板。它會依序顯示三個階段：erase（清除）、program（寫入）、verify（驗證）。
- **Set Download Target Binary** 讓您選擇要傳送的其他檔案。
- Download 與 Erase 會在 **Rafael Download** 工作中執行。此工作會重複使用同一個終端機分頁。Build 則使用自己的 **Rafael Build** 分頁。

**extension 使用哪一個探針。** 側邊欄的 **Debug Probe** 列一律會標示
extension 將使用的探針。這可能是您選擇的探針，或是 extension 找到的第一個探針（例如
`COM106 (auto)`）。執行 **Rafael: Select Debug Probe**，或按一下此列，即可自行選擇探針。此選擇僅在目前的 VS Code
視窗中有效。當您關閉視窗時，VS Code 會忘記這個選擇。選擇器一律提供 **Auto** 選項，因此您隨時可以清除您的選擇。

只有在連接了兩個以上的探針時，所選的探針才有意義。若您拔除了所選的探針，且只剩下一個探針，extension 會使用那唯一的探針。此列會告訴您發生了這種情況（例如
`COM9 (pinned ABC123 not attached)`）。因為沒有第二塊開發板，所以不會誤傳韌體。若仍連接著兩個以上的探針，
extension 無法猜測您指的是哪一個。Download 與 Debug 會停止，此列會變成警告。請按一下此列重新選擇。

若您想要在 VS Code 重新啟動後仍保留探針選擇，請在 Settings 中手動設定
`rafael.debug.probeSerial`。您在某個視窗中做的選擇會覆蓋此設定，直到您重新載入視窗為止。

**CMSIS-DAP 與 SEGGER J-Link。** CMSIS-DAP 可搭配 SDK 內已有的工具
（OpenOCD）使用。您不需要安裝任何額外項目。若使用 J-Link
探針，請安裝 SEGGER 的 J-Link Software Pack。若 extension 找不到它，請將 `rafael.tools.jlinkPath` 設為**安裝資料夾**。在 Windows 上，
您必須安裝 J-Link pack。沒有它的話，SEGGER 自己的驅動程式會阻止另一個工具存取探針。在 Linux 上，J-Link pack 是選用的。
沒有它時，將改由 SDK 內附的 OpenOCD 驅動 J-Link 探針。若
extension 找不到任何探針，請執行 **Rafael: Probe Diagnostics** 來檢查您的電腦能看到什麼。

**若您沒有 debug 探針，請使用 ISP Lite。** ISP Lite 會透過開發板的 USB 轉序列（UART）連線傳送韌體。您不需要額外的工具。
執行 **Rafael: Download via UART (ISP Lite)**。這包含兩個步驟：

1. 選擇連接埠。按一下 **Connect**。然後將開發板重新上電（power-cycle）：先關閉電源，再重新開啟。ISP 模式在開發板 reset 之後只會開啟約 50 毫秒。狀態圓點會變成綠色。面板會顯示 flash 大小、晶片 ID 與晶片系列。
2. 按一下 **Download**。執行期間請勿 reset 開發板。一次 **Connect** 步驟就能讓您多次按下 **Download**。

在您連線之前，**Download** 與 **Erase Chip…** 按鈕會保持停用。若您按下 **Disconnect**、關閉面板，或某項操作失敗，連線就會結束。若要再次連線，請再次將開發板重新上電。**Application image** 列預設使用您目前的編譯結果。**Bootloader image** 列是選用的，預設為空白。寫入新的 bootloader 會取代讓開發板得以啟動的唯一關鍵程式，所以 extension 絕不會替您填入這一列。`.bin` 檔案需要位址（`.hex` 檔案已內建位址）。extension 會根據您的 build configuration 或所連接的晶片猜測此位址。您可以變更它。

若所連接開發板的晶片與您的 build configuration 不符，面板會顯示警告與 `⚠ Connected`。它仍然允許您繼續。您的韌體是針對所設定的晶片編譯的。請將此警告視為檢查插著哪一塊開發板的提醒。

**Erase whole area**（一個核取方塊）：

| 核取方塊 | 會清除的內容 |
|---|---|
| 關閉（預設） | 僅清除您的映像檔實際使用到的 flash sector |
| 開啟 | 整個應用程式區域 |
| 開啟，並搭配 bootloader 映像檔 | bootloader 區域與應用程式區域 |

以上任何一種都不會清除 MP calibration sector。**Erase Chip…** 是另一個獨立的動作。它只會清除，不會寫入任何內容。

---

## 8. Debugging { #8-debugging }

按一下側邊欄中的 **Debug**。或執行 **Rafael: Start Debug**。

1. extension 會自動尋找您所連接的探針。**Debug** 群組開啟期間，它每 3 秒會再檢查一次。
2. OpenOCD 會啟動（若為 J-Link 探針，則啟動 SEGGER 的 J-Link GDB Server）。這個程式扮演 GDB server 的角色。`cortex-debug` extension 會連線到它，並使用您編譯產生的 ELF 檔案與晶片的 SVD 檔案。這就是您能看到暫存器名稱，而不只是數字的原因。
3. `cortex-debug` 是必要的。它會隨此 extension 一起自動安裝。若您已將它移除，**Start Debug** 會告知您，並提供一個按鈕讓您重新安裝。

`F5` 鍵也會啟動 debug 工作階段。它使用 SDK 自動寫入的範本檔案 `.vscode/launch.json`。但是 `F5` 不會選擇特定的探針。**若連接了多個探針，請使用側邊欄的 Start Debug**，而不要按 `F5`。

## 9. Serial monitor { #9-serial-monitor }

按一下狀態列中的 **Serial**。或執行 **Rafael: Open Serial Monitor**。
先選擇連接埠，再選擇鮑率。會開啟一個終端機分頁。您可以分割此分頁，或同時開啟多個連接埠。

- Enter 鍵會傳送行結尾字元，由設定 `rafael.serial.lineEnding` 控制使用哪一種。預設為 CR。
- 開啟 `rafael.serial.localEcho` 即可在畫面上看到您自己輸入的字元。若您的裝置不會回傳這些字元，請使用此設定。
- **Disconnect** 會關閉連接埠，面板仍保持開啟。**Reconnect** 會再次開啟連接埠。在您拔除再重新插上開發板之後，也請使用 **Reconnect**。
- **Break** 會傳送序列 break 訊號。
- **Clear** 只會清除畫面。連線與任何檔案記錄功能會繼續執行。
- 按一下 **Log**（或執行 **Rafael: Serial Monitor: Start/Stop Logging**），即可將開發板傳送的所有內容寫入檔名含有時間戳記的檔案。您可以在記錄期間開啟此檔案閱讀。記錄進行中，請勿從編輯器**儲存**該檔案。儲存會取代檔案中已有的所有內容。

## 10. SDK manager { #10-sdk-manager }

**SDK Manager** 側邊欄檢視會列出來自 GitHub 的 SDK 版本。您可以從這裡安裝某個版本、更新其 submodule、將它作為工作區開啟，或移除它。安裝位置來自 **Rafael Settings** 中的 *SDK Install Path*。

若要切換版本，請開啟**不同的資料夾**。沒有任何按鈕可以就地變更目前的資料夾。請在某個版本上按一下滑鼠右鍵，然後選擇
**Open as Workspace**（會開啟新視窗）或 **Open SDK Folder in
Explorer**。每個視窗會記住自己的 build configuration。

`user_project/` 資料夾**不會**自行移到新的 SDK 版本。若您希望在較新的 SDK 版本上使用相同的自訂專案，請手動複製它們。

## 11. Documentation browser { #11-documentation-browser }

**Documentation** 側邊欄檢視會以兩層清單顯示 SDK 自己的 `docs/` 資料夾。此資料夾包含設定指南，以及 BLE、Zigbee 與周邊驅動程式的指南。按一下檔案即可在 VS Code 的 Markdown 預覽中開啟。在您開啟 SDK 資料夾之前，此檢視是空的。當 `docs/` 變更時，它會自行更新。

## 12. Tools, toolchain manager, and Settings panel { #12-tools-toolchain-manager-and-settings-panel }

**Tools**（位於 **Tools & SDK** 內）會列出所有使用中的工具：ARM GCC、CMake、
Ninja、OpenOCD 與 SEGGER J-Link。每一列會顯示版本與來源
（**SDK bundled**、**from settings** 或 **from PATH**）。在列上按一下滑鼠右鍵：

- **Change path…** 會指定某一個特定的安裝。此選擇一律優先於 SDK 自己內附的 toolchain。
- **Reset to auto** 會移除您的選擇。extension 會恢復自動尋找該工具。

若某一列沒有顯示版本，表示 extension 找不到該工具。請自行安裝
ARM GCC、CMake 與 Ninja，並將每一個加入 PATH。請參閱
[設定指南，「Install the ARM toolchain」](sdk_setup.md#3-install-the-arm-toolchain-and-add-it-to-the-path)。
這在所有平台上都是最可靠的解決方式。

若只是 CMake 與 Ninja，另一種方式是執行
**Rafael: Install / Manage Toolchain**。這會透過您電腦自己的套件管理員（winget、Homebrew、apt、dnf、pacman 或
zypper）安裝它們。此 command 不會安裝 ARM GCC。**CMake 必須是 3.24 至 3.31 版。** CMake 4.x 會破壞 SDK 內建的 mbedTLS。toolchain manager 只會提供支援的版本。若您已安裝過新的 CMake，manager 會發出警告。請使用 **Set CMake Path…** 來修正。

**Settings panel** 可在同一頁編輯第 13 節的所有設定。請從 **Rafael SDK** 側邊欄群組中的齒輪圖示開啟，或執行
**Rafael: Open Settings Panel**。

---

## 13. Settings reference (`rafael.*`) { #13-settings-reference-rafael }

| 設定 | 說明 |
|---|---|
| `sdk.path` | 手動設定的 SDK root 資料夾。保持空白則由 extension 自行尋找。 |
| `kconfig.pythonPath` | Kconfig 編輯器的 menuconfig 模式所使用的 Python 程式（需要 `kconfiglib`）。保持空白則使用 `PATH` 中的 `python3` 或 `python`。 |
| `tools.gccPath` / `cmakePath` / `ninjaPath` / `openocdPath` | 手動設定的工具路徑。extension 依此順序檢查：此設定、SDK 內附的副本，然後是 `PATH`。 |
| `tools.jlinkPath` | SEGGER J-Link 的安裝**資料夾**（不是程式檔案本身）。只有使用 J-Link 探針時才需要。CMSIS-DAP 不需要安裝任何東西。保持空白則自動偵測找到的最新安裝。 |
| `build.configureOnSelect` | 在您選擇專案、晶片或編譯類型之後，執行一次快速的 CMake configure 步驟（約 1 秒）。這會立即填入 **Sources** 清單。若您手動編輯 `.vscode/launch.json`，請將此項關閉。configure 步驟會重寫該檔案。 |
| `flash.openocdArgs` | 加在 Download 或 Erase command 之前的額外參數。 |
| `serial.baudRate` | **僅限 Serial Monitor** 的預設鮑率。ISP Lite 會忽略此設定，其 bootloader 一律使用固定的速率。有效範圍：1200 至 4000000。 |
| `serial.lineEnding` / `localEcho` | Serial Monitor 的行為，說明於第 9 節。 |
| `debug.gdbPath` | 預設值為 `arm-none-eabi-gdb`，意思是：使用已解析出的 ARM GCC 旁邊的 `gdb` 程式；若找不到，則使用 `PATH`。任何其他值都會原樣使用。 |
| `debug.svdPath` | 覆蓋 extension 自動選取的 SVD 檔案。 |
| `debug.openocdArgs` | debug 工作階段的 OpenOCD 額外參數（與 `flash.openocdArgs` 分開）。 |
| `debug.interfaceCfg` / `gdbPort` / `adapterSpeed` | OpenOCD debug 工作階段的選項。`adapterSpeed` 設定 SWD 時脈速度，這同樣適用於 J-Link。設為 `0` 則由 target script 決定。`gdbPort` 接受 1024 至 65535 的值。 |
| `debug.probeSerial` | 以序號指定、可在重新啟動後保留的探針選擇。適用於總是使用相同探針的工作台。保持空白則使用找到的第一個探針。**Rafael: Select Debug Probe** **不會**變更此設定。該 command 的選擇僅在單一視窗內有效，且在該視窗開啟期間會覆蓋此設定。 |

**Settings panel**（第 12 節）可在同一頁編輯所有這些設定。extension 仍會讀取舊的 `mcuBuild.*` 名稱下的舊設定（來自 extension 更名之前）。舊設定仍可繼續運作。

---

## 14. Troubleshooting { #14-troubleshooting }

| 問題 | 解決方式 |
|---|---|
| 執行會進入睡眠的韌體後，開發板沒有回應（`Error connecting DP: cannot read IDR`） | 深度睡眠也會關閉 debug port，只有 reset 才能恢復。Download、Erase 與 Debug 會以 reset-and-connect 步驟自動重試。請在 Output 面板中尋找 `woke the target on attempt 1`。在多數情況下，您不需要做任何事。若問題持續，請按一下（不要按住）開發板的 **RESET** 按鈕，然後立即重試。另一個選擇是使用 **ISP Lite**，它完全不使用 debug port。Erase 仍需要 debug port，因此在該動作上 ISP Lite 無法取代。**此問題不影響 J-Link 使用者。** SEGGER 自己的工具無需這個變通方式，就能存取處於睡眠中的開發板。 |
| 「No Rafael IoT SDK detected」 | 您的工作區資料夾內需要有 `cmake/entry.cmake` 檔案。或手動設定 `rafael.sdk.path`。 |
| 因缺少工具而編譯失敗，或 **Tools** 區段（第 12 節）沒有顯示 ARM GCC、CMake 或 Ninja 的版本 | 請自行安裝該工具並加入 PATH。請參閱[設定指南，「Install the ARM toolchain」](sdk_setup.md#3-install-the-arm-toolchain-and-add-it-to-the-path)。若只是 CMake 與 Ninja，您也可以改為執行 **Rafael: Install / Manage Toolchain**。 |
| 工具版本錯誤，或您想使用不同的編譯器 | 開啟 **Tools** 區段（第 12 節）。它會顯示每個工具的版本與來源。在工具上按一下滑鼠右鍵，然後選擇 **Change path…** 或 **Reset to auto**。 |
| 「The .config does not select any example」 | 尚未選取任何特定範例。在 Kconfig 編輯器的 **Select Application** 之下，選擇一個特定範例。只選擇類別（Bluetooth、Zigbee 等）是不夠的。 |
| 編譯錯誤沒有顯示在 Problems panel 中 | 請確認編譯是透過 extension 或 `rafael-build` task 執行，而不是透過一般終端機。 |
| 開啟資料夾時出現「Select a Configure Preset」或「Select a Kit」彈出視窗 | 此彈出視窗來自另一個 extension，**CMake Tools**。它是對 SDK 的 `CMakeLists.txt` 檔案做出反應。請在 SDK 資料夾的工作區設定中加入 `"cmake.configureOnOpen": false` 來停止它。 |
| Kconfig 編輯器的標記顯示「text mode (limited)」 | extension 找不到可用的 Python，或找不到 `kconfiglib`。請安裝 Python 3，然後執行 `pip install kconfiglib`。或手動設定 `rafael.kconfig.pythonPath`，然後按一下 **Reload**。 |
| 「我儲存了變更，但它消失了」 | **Save** 會寫入 `.config`。下次您切換專案或晶片時，範例自己的 `default-*.config` 檔案會再次覆蓋 `.config`。請使用 **Save ▾ → "Save as this example's default"** 來保留您的變更（請參閱第 4 節）。 |
| Download 顯示「No OpenOCD target script known」 | defconfig 的 `CONFIG_CHIP` 值不是 extension 所認得的值。extension 預期的是 RT58x、RT584 或 RF1301。 |
| extension 找不到 J-Link，或使用 J-Link 時 Download/Debug 失敗 | 請確認已安裝 J-Link Software Pack。若它不在一般位置，請將 `rafael.tools.jlinkPath` 設為指向其安裝**資料夾**。執行 **Rafael: Probe Diagnostics** 來檢查您的電腦能看到什麼。 |
| 公司防火牆或 proxy 封鎖 SDK 下載 | 版本清單會退而使用 `git ls-remote` command，它使用 git 自己的 proxy 與憑證設定。請設定 `git config --global http.proxy`（若公司的 proxy 會攔截 HTTPS，也請設定 `http.sslCAInfo`）。若仍然失敗，請手動安裝 SDK，然後使用 **Open Folder**。 |
| 「SDK is incomplete: its components/ submodule failed to download」 | 請在該訊息上按一下 **Retry Submodules**。或在 **SDK Manager** 中對該版本按一下滑鼠右鍵，然後選擇 **Update Submodules**。 |
| 序列埠忙碌中 | 同一時間只有一個程式可以使用 COM port。若此 extension 的 Serial Monitor 正在使用它，請先按一下 **Disconnect**。 |
| 在 Linux 上：開啟連接埠時出現「Permission denied」，或 OpenOCD 看不到探針 | 您的 `udev` 規則或 `dialout` 群組尚未設定。請參閱 SDK 的 Linux 設定指南，或詢問已設定過的同事。 |
| Multi-root 工作區 | SDK 資料夾不必是您工作區中的第一個資料夾。extension 一律會將 `.vscode/launch.json` 與 `c_cpp_properties.json` 寫入實際存放 SDK 的資料夾。 |
