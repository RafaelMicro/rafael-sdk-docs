# Rafael IoT SDK
### 開發環境設定指南 { #development-environment-setup-guide }

以下步驟只需執行一次。之後請使用 Rafael VS Code extension 來編譯、燒錄與 debug。請參閱 [Rafael Extension](sdk_extension.md)。

## 需要安裝的工具 { #what-you-install }

| 工具 | 版本 | 用途 |
|---|---|---|
| VS Code | 1.96 或更新版本 | Rafael extension 執行所在的 IDE |
| Git | 2.39 或更新版本 | 用於 clone SDK |
| ARM GNU Toolchain、CMake、Ninja | 請參閱 [toolchain/README.md](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/toolchain/README.md) | 必要。請將這些工具放在 PATH 中。ARM GCC 必須手動下載。Rafael extension 可以為您安裝 CMake 與 Ninja。請參閱步驟 3。 |
| Python | 3.10 或更新版本 | 選用。只有在使用 Kconfig 編輯器的完整 `menuconfig` 模式時才需要。沒有 Python，較簡易的模式仍可運作。 |

## 1. 安裝 VS Code { #1-install-vs-code }

**網站：** https://code.visualstudio.com/

請下載並執行適用於您作業系統的安裝程式。保持預設選項。預設選項會將 VS Code 加入 PATH，而您需要 VS Code 位於 PATH 中。

<img src="../SDK_Setup/picture/tool/VsCodeDownloadPage.jpg" alt="drawing" style="width:200px  height=200"/>

要確認已安裝的版本，請在終端機中執行以下 command：

```bash
code -v
```

## 2. 安裝 Git 並 clone SDK { #2-install-git-and-clone-the-sdk }

**網站：** https://git-scm.com/downloads

執行安裝程式。保持預設選項。

<img src="../SDK_Setup/picture/tool/GitDownloadPage.jpg" alt="drawing" style="width:200px  height=200"/>

請使用以下 command clone SDK：

```sh
git clone --recursive https://github.com/RafaelMicro/Rafael-IoT-SDK.git
```

若您先前 clone 時沒有加上 `--recursive`，請改為執行：

```sh
git submodule update --init --recursive
```

## 3. 安裝 ARM toolchain 並加入 PATH { #3-install-the-arm-toolchain-and-add-it-to-the-path }

請將這些工具安裝在您機器上一個固定的位置，並且在 SDK checkout 之外。再將該位置加入 PATH。

舊版的指引是要您將工具解壓縮到 SDK 自己的 `toolchain/` 資料夾內。這表示每次全新的 `git clone` 都需要重新複製一份工具。請改為安裝在 PATH 上。如此一來，工具只需設定一次，之後您 clone 的每一份 SDK checkout 都會重複使用同一個安裝。

**ARM GCC** 沒有自動安裝程式，請手動下載。下載連結請參閱 [toolchain/README.md](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/toolchain/README.md)。請將它解壓縮到固定的資料夾，而不是 SDK 資料夾內，並將其 `bin` 目錄加入 PATH。

**CMake 與 Ninja** 有兩種安裝方式。您可以像 ARM GCC 一樣手動下載。或者先安裝 Rafael extension（見下方步驟 4），再執行 **Rafael: Install / Manage Toolchain**。此 command 會透過您系統的套件管理員（winget、Homebrew、apt、dnf、pacman 或 zypper）安裝這兩個工具。這是永久性的、整台機器通用的安裝。我們建議使用自動方式，它所需的設定較少，且在新的 clone 之後不需要重新安裝。

請在每個用來編譯 SDK 的環境中執行此步驟。Windows、原生 Linux 與 WSL 各有獨立的 PATH。若您將 toolchain 安裝在 Windows，WSL 內將看不到它。請分別設定每個環境。

要確認安裝是否成功，請執行以下 command：

```sh
arm-none-eabi-gcc --version
cmake --version
ninja --version
```

變更 PATH 之後，請關閉 VS Code 再重新開啟，extension 才會抓到新的工具。

注意：Rafael extension 的 **Tools** 面板也可以在 SDK 自己的 `toolchain/` 資料夾內尋找 toolchain，這是較舊的、每次 clone 都要處理的方法。面板也可以使用您在其設定中指定的 toolchain 路徑。我們建議使用 PATH 方法，因為它在日後重新 clone 後依然有效。若 extension 仍然找不到某個工具，請在 **Tools** 面板中對該工具按一下滑鼠右鍵，選取 **Change path…**。請參閱 [Rafael Extension](sdk_extension.md)。

## 4. 安裝 Rafael VS Code extension { #4-install-the-rafael-vs-code-extension }

`.vsix` 檔案位於 SDK checkout 中的 `tools/rafael_extension/rafael-iot-<version>.vsix`。請在 SDK 根目錄執行以下 command 來安裝：

```sh
code --install-extension tools/rafael_extension/rafael-iot-<version>.vsix
```

在 VS Code 中開啟已 clone 的 SDK 資料夾。請使用 **File → Open Folder**。

<div style="display: flex; align-items: center; gap: 20px;">
  <div style="text-align: center;">
    <p><strong>VS Code File→Open Folder</strong></p>
   <img src="../SDK_Setup/picture/tool/open-folder.jpg" alt="drawing" style="width:200px  height=200"/>
  </div>
  <div style="text-align: center;">
    <p><strong>開啟 Rafael-IoT-SDK 資料夾</strong></p>
      <img src="../SDK_Setup/picture/tool/open-sdk-folder.jpg" alt="drawing" style="width:200px  height=200"/>
  </div>
</div>

設定至此完成。如何編譯、燒錄與 debug，請參閱 [Rafael Extension](sdk_extension.md)。

## 選用步驟 { #optional-steps }

- 若您使用 J-Link 探針而非 CMSIS-DAP 探針，請參閱 [J-Link 設定](sdk-setup-jlink.md)。
- 若您想在 Windows 上獲得更快的編譯速度，或想從 WSL 進行開發，請參閱 [WSL 設定](sdk-wsl-setup.md)。
