# Rafael Extension { #rafael-extension }

此 extension 為 VS Code 加入適用於 Rafael Micro **RT58x / RT584 /
RF1301** 晶片的完整工作環境。您可以選擇範例、編譯、燒錄到開發板，並進行 debug。這些都在側邊欄中完成，不需要輸入編譯 command。

## 安裝 { #install }

1. 在 SDK checkout 中找到 `.vsix` 檔案，路徑為
   `tools/rafael_extension/rafael-iot-<version>.vsix`。
2. 在 SDK 根目錄執行以下 command 來安裝該檔案：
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

當您選擇晶片時，extension 會將該晶片的範本設定
（`default-<chip>-<board>.config`）複製並覆蓋 SDK 根目錄的 `.config` 檔案。若您保持在**同一個**專案，您對 Kconfig 的變更會保留。若您切換到**不同的**專案，extension 會先請您確認。
這項切換會以新專案自己的範本覆蓋 `.config`。

## Build { #build }

- 按一下 **Build**。您可以在狀態列與側邊欄中找到此按鈕。您也可以執行
  **Rafael: Build**。這個步驟會在需要時執行 CMake
  configure 步驟，然後執行 Ninja。
- 錯誤與警告會顯示在 **Problems panel** 中。按一下其中一項即可跳到
  該行程式碼。狀態列會以百分比顯示編譯進度。
- 編譯會將輸出檔案寫入
  `<project>/build/<name>_<CHIP>.{elf,bin,hex,map}`。每次編譯成功後，側邊欄的 **Output** 列會顯示 Flash 與 RAM 使用量。
- **Rebuild** 會從頭執行乾淨編譯。**Clean** 會刪除編譯輸出目錄。
- 展開您專案下的 **Sources** 列。此列會列出目前設定實際編譯了哪些原始碼檔案。extension 是從 `compile_commands.json` 讀取這份清單，不會用猜的。按一下檔案即可開啟。此列會在您第一次編譯或 configure 步驟之後出現。
- 編譯輸出面板會印出它所執行的確切 `cmake` 與 `ninja` command。您可以複製這些 command，在一般終端機或 CI 中重現相同的編譯。

## Download (Flash the Board) { #download-flash-the-board }

- 按一下 **Download**。這個步驟會將目前編譯設定的韌體燒錄到開發板。進度會經過三個階段：erase（清除）、
  program（寫入）與 verify（驗證）。
- 使用 **Set Download Target Binary** 來選擇要燒錄的其他檔案。
- Download 與 Erase 會在 **Rafael Download** 工作中執行。此工作會重複使用同一個終端機分頁。Build 則使用自己的 **Rafael Build** 分頁。

**extension 使用哪一個探針。** 側邊欄的 **Debug Probe** 列一律會標示
extension 將使用的探針。這可能是您所選擇的探針，或是 extension 自動找到的第一個探針。執行
**Rafael: Select Debug Probe**，或按一下此列，即可選擇探針。
此選擇僅在目前的 VS Code 視窗中有效。

此 extension 支援兩種探針類型：**CMSIS-DAP** 與 **SEGGER
J-Link**。CMSIS-DAP 可搭配 SDK 已內附的 OpenOCD 工具使用，不需要額外安裝。若使用 J-Link 探針，請安裝 SEGGER 的 J-Link
Software Pack。若 extension 沒有偵測到它，請將
`rafael.tools.jlinkPath` 設為安裝資料夾。在 Windows 上，您必須
安裝 J-Link Software Pack。沒有它的話，SEGGER 自己的驅動程式會阻止
OpenOCD 存取探針。在 Linux 上，J-Link Software Pack 是選用的。沒有它時，將改由 SDK 內附的 OpenOCD 驅動 J-Link 探針。

**若您沒有 debug 探針，請使用 ISP Lite。** ISP Lite 是內建的 UART
下載工具，不需要外部工具。執行
**Rafael: Download via UART (ISP Lite)**：

1. 選取連接埠，然後按一下 **Connect**。之後請將開發板重新上電（power-cycle）。ISP 模式在 reset 之後只會維持開啟約 50 毫秒，所以請在 reset 開發板之前先連線。extension 連線成功後，狀態圓點會變成綠色。
2. 按一下 **Download**。執行期間請勿 reset 開發板。一次 **Connect** 工作階段可支援多次下載。

## Debug { #debug }

按一下側邊欄中的 **Debug**。您也可以執行 **Rafael: Start Debug**：

1. extension 會自動偵測已連接的探針。
2. OpenOCD 會啟動並作為 GDB server。若使用 J-Link 探針，則改為啟動 SEGGER 自己的 J-Link
   GDB Server。`cortex-debug` extension 會連線到這個
   server，並使用您編譯產生的 ELF 檔案與晶片的 SVD 檔案。SVD
   檔案提供周邊暫存器的名稱。
3. 您可以使用 breakpoint、單步執行、變數檢視，以及周邊暫存器的即時檢視。

按下 `F5` 也會啟動 debug 工作階段。這會使用一個範本
`launch.json` 檔案，SDK 會在每次 configure 步驟時重新產生它。若連接了多個探針，請改用側邊欄的 **Start Debug**，而不要按 `F5`。**Start Debug** 一律會正確選到所選的探針。

## Serial Monitor { #serial-monitor }

按一下狀態列中的 **Serial**。您也可以執行
**Rafael: Open Serial Monitor**。先選擇連接埠，再選擇鮑率。監視器會以使用 `xterm.js` 的終端機分頁開啟。您可以分割此分頁，也可以同時開啟多個連接埠。

- **Disconnect** 會釋放連接埠，面板仍保持開啟。**Reconnect**
  會再次開啟連接埠。
- **Break** 會傳送序列 break 訊號。
- **Clear** 只會清除畫面。連線與任何記錄功能會繼續執行。
- 按一下 **Log**（或執行 **Rafael: Serial Monitor: Start/Stop Logging**），即可將收到的資料寫入檔名含有時間戳記的檔案。

## Create a New Project { #create-a-new-project }

執行 **Rafael: Create / Copy Project (template or example)**。這會開啟一個三步驟精靈：名稱、基底，然後是晶片。基底可選擇空白範本（`examples/template/application`）或任何現有範例的複本。

extension 會在 `user_project/<name>` 底下建立專案。這是自訂專案唯一支援的位置。extension 會自動設定 defconfig。新專案會立即成為您目前的編譯設定。

## The Kconfig Editor { #the-kconfig-editor }

執行 **Rafael: Open Kconfig Editor**。您也可以從側邊欄的 **Project** 區域開啟。此編輯器會變更 SDK 根目錄的 `.config`
檔案，這是編譯唯一會讀取的檔案。一般的 **Save** 只會在您編譯*同一個*專案時保留您的變更。若您切換專案或晶片，extension 會重新套用該專案的範本，您的變更就會遺失。若要讓變更永久生效，請使用
**Save ▾ → "Save as this example's default"**。此 command 會將您的變更寫回該範例自己的 `default-*.config` 檔案。

編輯器有兩種模式。工具列中的標記會隨時顯示目前的模式：

- **`menuconfig`** — 完整編輯器。它會即時檢查選項的相依性、將無法使用的選項反灰，並顯示說明文字。此模式需要
  `python` 與 `pip install kconfiglib`。
- **`text mode (limited)`** — 備援模式。當編輯器找不到 Python 或 `kconfiglib` 時會使用此模式。此模式只顯示 `.config` 中已存在的選項，不檢查相依性，也沒有說明文字。

## Tools, Toolchain Manager, and Settings { #tools-toolchain-manager-and-settings }

**Tools**（位於 **Tools & SDK** 之下）會列出所有使用中的工具：ARM GCC、CMake、
Ninja、OpenOCD 與 SEGGER J-Link。每一列會顯示版本與來源
（**SDK bundled**、**from settings** 或 **from PATH**）。在列上按一下滑鼠右鍵，
可選擇 **Change path…** 或 **Reset to auto**。

若某一列沒有顯示版本，表示 extension 找不到該工具。請自行安裝 ARM
GCC、CMake 與 Ninja，並將每一個加入 PATH。請參閱
[設定指南，「Install the ARM toolchain」](sdk_setup.md#3-install-the-arm-toolchain-and-add-it-to-the-path)。
若只是 CMake 與 Ninja，另一種方式是執行
**Rafael: Install / Manage Toolchain**。這會透過您系統自己的套件管理員（winget、Homebrew、apt、dnf、pacman 或
zypper）安裝它們。此 command 不會安裝 ARM GCC。

**Settings Panel** 可在同一頁編輯所有 `rafael.*` 設定。請從側邊欄的齒輪圖示開啟，或執行 **Rafael: Open Settings Panel**。

---

完整的設定參考與疑難排解指南，請參閱
[Rafael IoT SDK Extension — 使用者指南](sdk_extension_user_guide.md)。
