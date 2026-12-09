# J-Link 設定指南 { #j-link-setup-guide }

## 建議版本 { #recommended-version }

| 工具 | 版本 | 備註 |
|:-:|:-:|:-:|
| J-Link | v8.18 或更新版本 | 建議使用，用於燒錄 MCU 韌體 |

## 下載並安裝 J-Link { #download-and-install-j-link }

J-Link 網站：https://www.segger.com/downloads/jlink

<img alt="drawing" src="picture/tool/DownloadJLinkPage.jpg" style="width:700px"/>

### 安裝步驟 { #installation-steps }

1. 執行安裝程式。
2. 勾選 **Install J-Link Software and Documentation**。
3. 將 **Adjusting your PATH environment** 設為 **Add J-Link to PATH**。
4. 其他選項皆保持預設值。
5. 按一下 **Install**。

### 確認已安裝的版本（Windows 或 Linux） { #verify-the-installed-version-windows-or-linux }

1. 開啟終端機。在 Windows 上請使用命令提示字元（Command Prompt）；在 Linux 上請使用 Terminal。
2. 執行以下 command：

   ```
   JLinkExe
   ```

   command 會印出以下輸出：

   ```
   SEGGER J-Link Commander Vx.xx (Compiled Sep xx xx:xx:xx)
   ```

### 更新 JLinkDevices.xml { #update-jlinkdevicesxml }

有兩種方式可以將 SDK 的晶片定義加入 J-Link。

**選項 A：取代檔案**

將 SDK 的 `JLinkDevices.xml` 檔案複製並覆蓋現有的 J-Link 檔案：

```
copy "<SDK_PATH>\tools\JLink\JLinkDevices.xml" "C:\Program Files (x86)\SEGGER\JLink\JLinkDevices.xml"
```

警告：請確認 SDK 的檔案已包含您其他 MCU 的定義。若沒有，這項取代動作會移除 J-Link 對那些其他裝置的支援。

**選項 B：手動合併檔案（建議）**

此選項會保留對您所有其他 MCU 的支援。

1. 以文字編輯器開啟現有的 `JLinkDevices.xml`。
2. 以文字編輯器開啟 `<SDK_PATH>\tools\JLink\JLinkDevices.xml`。
3. 從 SDK 的檔案中複製 RT58x 與 RT584 系列的 `<Device>` 項目。
4. 將這些項目貼到現有檔案的 `<Database>` 區段內。
5. 儲存檔案。

這樣會保留您其他的裝置，並加入 RT58x 與 RT584 系列的定義。

<img src="picture/tool/jlink_devicexml.jpg" alt="drawing" style="width:700px"/>

## 在 VS Code 中設定 J-Link 路徑 { #set-the-j-link-path-in-vs-code }

1. 開啟您的 SDK 資料夾。
2. 開啟檔案 `.vscode/settings.json`。
3. 加入以下設定：

```json
{
  "cortex-debug.JLinkGDBServerPath": "C:/Program Files/SEGGER/JLink/JLinkGDBServerCL.exe"
}
```
