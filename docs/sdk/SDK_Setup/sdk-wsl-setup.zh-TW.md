# Windows WSL（Windows Subsystem for Linux）設定 { #windows-wsl-windows-subsystem-for-linux-setup }

本指南說明如何在 Windows 上設定更快速的編譯環境。它會在 WSL（Windows Subsystem for Linux）內執行 toolchain，而 VS Code 本身仍留在 Windows 上。請勿在 WSL 內另外安裝一份 VS Code。VS Code 內建的 **Remote - WSL** 功能會將您的 Windows VS Code 視窗連線到 Ubuntu 的檔案系統與 shell，之後 Rafael extension 便透過這個 WSL 連線執行。

請先在 Windows 上安裝 VS Code。請參閱[設定指南](sdk_setup.md)的步驟 1。然後改在此處執行該指南的步驟 3 與步驟 4。請將 ARM toolchain 與 Rafael extension 安裝在 WSL 內，而不是 Windows 上。

## Windows 版本需求 { #windows-version-requirements }

- Windows 10 version 2004（Build 19041）或更新版本
- Windows 11

## 1. 開啟命令提示字元 { #1-open-command-prompt }

1. 按下 **Win + R**。這會開啟「執行」對話方塊。
2. 在文字欄位中輸入 `cmd`。
3. 按下 **Enter**，或按一下 **OK**。命令提示字元視窗便會開啟。

<img src="../SDK_Setup/picture/wsl/wsl-win-r.jpg" alt="drawing" style="width:200px  height=200"/>

## 2. 檢查您的 WSL 版本 { #2-check-your-wsl-version }

執行以下 command：

```
wsl --version
```

<img src="../SDK_Setup/picture/wsl/wsl-version.jpg" alt="drawing" style="width:200px  height=200"/>

## 3. 安裝 Linux 發行版 { #3-install-a-linux-distribution }

列出可用的發行版：

```
wsl --list --online
```

<img src="../SDK_Setup/picture/wsl/wsl-list-online.jpg" alt="drawing" style="width:200px  height=200"/>

安裝 Ubuntu：

```
wsl --install -d Ubuntu-22.04
```

<img src="../SDK_Setup/picture/wsl/wsl-install.jpg" alt="drawing" style="width:200px  height=200"/>

## 4. 在 VS Code 中安裝 WSL extension { #4-install-the-wsl-extension-in-vs-code }

1. 按一下 Extensions 圖示。
2. 搜尋「WSL」。
3. 安裝 WSL extension。

<img src="../SDK_Setup/picture/wsl/wsl-vscode-install-wsl1.jpg" alt="drawing" style="width:200px  height=200"/>
<img src="../SDK_Setup/picture/wsl/wsl-remote-explorer.jpg" alt="drawing" style="width:200px  height=200"/>

## 5. 在 WSL 中開啟 SDK 資料夾 { #5-open-the-sdk-folder-in-wsl }

1. 按下 **Ctrl+Shift+P**。
2. 選取 **WSL: Open Folder in WSL**。
3. 選取 SDK 資料夾。

<img src="../SDK_Setup/picture/wsl/wsl-open-folder-wsl.jpg" alt="drawing" style="width:200px  height=200"/>

## 6. 安裝 Rafael extension { #6-install-the-rafael-extension }

執行以下 command：

```sh
code --install-extension tools/rafael_extension/rafael-iot-<version>.vsix
```

<img src="../SDK_Setup/picture/wsl/wsl-install-rafael-extension-v2.jpg" alt="drawing" style="width:200px  height=200"/>

若看到錯誤訊息，請先執行 `sudo apt update`，然後再執行一次安裝 command。

<img src="../SDK_Setup/picture/wsl/wsl-install-rafaelextension-error.jpg" alt="drawing" style="width:200px  height=200"/>

## 7. 在 Ubuntu 中安裝套件 { #7-install-packages-in-ubuntu }

```sh
sudo apt update
sudo apt install -y python3 python3-pip
```

<img src="../SDK_Setup/picture/wsl/wsl-sudo-update.jpg" alt="drawing" style="width:200px  height=200"/>

## 8. 安裝 ARM toolchain 並加入 PATH { #8-install-the-arm-toolchain-and-add-it-to-the-path }

WSL 有自己的 PATH，與 Windows 的 PATH 是分開的。若您將 toolchain 安裝在 Windows 端，WSL 內將看不到它。

請下載 ARM GNU Toolchain、CMake 與 Ninja。下載連結請參閱 [toolchain/README.md](https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main/toolchain/README.md)。請將它們安裝在您的 WSL 檔案系統內，並將每個工具的 `bin` 目錄加入 PATH，例如加入 `~/.bashrc` 中。

要確認安裝是否成功，請執行以下 command：

```sh
arm-none-eabi-gcc --version
cmake --version
ninja --version
```

## 9. 選用：安裝 Kconfig menuconfig 支援 { #9-optional-install-kconfig-menuconfig-support }

此步驟為選用。只有在使用 Kconfig 編輯器的完整 `menuconfig` 模式時才需要。沒有它，較簡易的文字模式仍可運作。

```sh
sudo apt install python3-tk python3-kconfiglib
```

<img src="../SDK_Setup/picture/wsl/wsl-sudo-python3-kconfiglib.jpg" alt="drawing" style="width:200px  height=200"/>
<img src="../SDK_Setup/picture/wsl/wsl-sudo-python3-tk.jpg" alt="drawing" style="width:200px  height=200"/>

## 下一步 { #next-step }

如何編譯、燒錄與 debug，請參閱 [Rafael Extension](sdk_extension.md)。
