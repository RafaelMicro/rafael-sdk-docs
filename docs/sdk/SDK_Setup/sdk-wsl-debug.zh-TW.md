# WSL + OpenOCD + VS Code Debug 指南 { #wsl-openocd-vs-code-debugging-guide }

**適用於 RT58x（RT58x/RT584x）晶片與 Rafael-IOT-SDK 開發**

---

## 快速開始 { #quick-start }

若您已熟悉基本流程，請依照以下步驟快速開始：

```bash
# 1. Windows: Attach debugger to WSL
usbipd attach --wsl --busid <BUSID>

# 2. WSL: Verify device
lsusb | grep "0d28:0204"

# 3. Start OpenOCD
cd /path/to/Rafael-IoT-SDK/tools/Debugger/OpenOCD/script
./openocd_rt58x.sh

# 4. VS Code: Press F5 to start debugging
```

⚠️ **第一次使用？** 請完整閱讀本文件，特別是第 2-4 節。

---

## 目錄 { #table-of-contents }

1. [系統架構](#1-system-architecture)
2. [先決條件檢查](#2-prerequisites-check)
3. [Windows 設定](#3-windows-configuration)
4. [WSL 設定](#4-wsl-configuration)
5. [Rafael-IoT-SDK 設定](#5-rafael-iot-sdk-setup)
6. [韌體燒錄](#6-firmware-flashing)
7. [啟動 OpenOCD](#7-openocd-startup)
8. [OpenOCD 設定最佳化](#8-openocd-configuration-optimization)
9. [VS Code Debug 設定](#9-vs-code-debug-configuration)
10. [Python 環境設定](#10-python-environment-setup)
11. [Debug 工作流程](#11-debugging-workflow)
12. [疑難排解](#12-troubleshooting)
13. [常見錯誤速查表](#13-common-errors-quick-reference)
14. [附錄](#14-appendix)

---

## 1. 系統架構 { #1-system-architecture }

### 1.1 整體架構 { #11-overall-architecture }

```
┌────────────────────────────────────────────────────────────┐
│                        Windows Host                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │ CMSIS-DAP    │  │ usbipd-win   │  │ VS Code          │  │
│  │ Debugger     │─▶│ USB Forward  │  │ (Frontend UI)    │  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
└───────────────────────────┬────────────────────────────────┘
                            │ USB-over-IP
┌───────────────────────────▼─────────────────────────────────┐
│                    WSL2 (Ubuntu 22.04)                      │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ OpenOCD                                              │   │
│  │ - CMSIS-DAP Driver                                   │   │
│  │ - GDB Server (Port 50000)                            │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ ARM Toolchain                                        │   │
│  │ - arm-none-eabi-gdb (Debugger)                       │   │
│  │ - arm-none-eabi-objdump (Disassembler)               │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Rafael-IoT-SDK                                       │   │
│  │ - Source Code                                        │   │
│  │ - Build Output (.elf, .bin)                          │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ VS Code cortex-debug Extension                       │   │
│  │ - Connect to GDB                                     │   │
│  │ - Source-level Debug Interface                       │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### 1.2 工作流程 { #12-workflow }

1. **USB 轉發**：Windows 上的 CMSIS-DAP 透過 usbipd 轉發到 WSL2
2. **OpenOCD 連線**：WSL2 中的 OpenOCD 連接到 CMSIS-DAP，並建立 GDB Server
3. **GDB Debug**：arm-none-eabi-gdb 透過連接埠 50000 連接到 GDB Server
4. **VS Code 前端**：cortex-debug extension 提供圖形化的 debug 介面

---

## 2. 先決條件檢查 { #2-prerequisites-check }

### 2.1 硬體需求 { #21-hardware-requirements }

- [ ] 相容 CMSIS-DAP 的 debugger（例如 DAPLink）
- [ ] RT58x/RT584x 開發板
- [ ] USB 線（請確認是資料線，而非僅供充電的線）
- [ ] 正確的 SWD 接線：
  - VTref（目標參考電壓）
  - SWDIO（資料線）
  - SWCLK（時脈線）
  - GND（接地）

### 2.2 軟體需求 { #22-software-requirements }

#### Windows 端 { #windows-side }
- [ ] Windows 10（版本 1903 以上）或 Windows 11
- [ ] 已啟用 WSL2
- [ ] Ubuntu 22.04 LTS（建議）
- [ ] 已安裝 usbipd-win
- [ ] 已安裝 VS Code

#### WSL 端 { #wsl-side }
- [ ] OpenOCD（SDK/tools/Debugger/OpenOCD）
- [ ] ARM Toolchain（SDK/toolchain）
- [ ] libusb 及相關相依套件
- [ ] Python 3.8+

### 2.3 權限需求 { #23-permission-requirements }

- [ ] Windows：系統管理員權限（用於 usbipd）
- [ ] WSL：sudo 權限（用於安裝套件）

---

## 3. Windows 設定 { #3-windows-configuration }

### 3.1 啟用 WSL2 { #31-enable-wsl2 }

若尚未啟用 WSL2，請在具有系統管理員權限的 PowerShell 中執行：

```powershell
# Enable WSL
wsl --install

# Set WSL 2 as default version
wsl --set-default-version 2

# Install Ubuntu 22.04
wsl --install -d Ubuntu-22.04
```

重新啟動電腦後，請完成 Ubuntu 的初始設定（建立使用者名稱與密碼）。

### 3.2 安裝 usbipd-win { #32-install-usbipd-win }

#### 方法 1：使用 winget（建議） { #method-1-using-winget-recommended }

```powershell
# Execute in PowerShell with administrator privileges
winget install usbipd
```

#### 方法 2：手動下載 { #method-2-manual-download }

1. 前往官方專案：https://github.com/dorssel/usbipd-win/releases
2. 下載最新的 `.msi` 安裝程式
3. 以系統管理員身分執行安裝程式

安裝完成後，請**重新啟動 PowerShell** 讓 command 生效。

### 3.3 設定 USB 裝置共用 { #33-configure-usb-device-sharing }

#### 3.3.1 列出 USB 裝置 { #331-list-usb-devices }

在具有系統管理員權限的 PowerShell 中執行：

```powershell
usbipd list
```

**預期輸出範例：**

```
BUSID  VID:PID    DEVICE                                                        STATE
1-1    17ef:608d  USB Input Device                                              Not shared
1-2    0461:0010  USB Input Device                                              Not shared
1-5    0bda:0153  Realtek USB 2.0 Card Reader                                   Not shared
1-8    0403:6015  USB Serial Converter                                          Not shared
1-9    0d28:0204  USB Mass Storage Device, USB Serial Device (COM5), USB Input Not shared
```

🔍 **找到您的 CMSIS-DAP 裝置**：
- 尋找 `VID:PID` 為 `0d28:0204` 的裝置
- 記下對應的 `BUSID`（範例中為 `1-9`）

#### 3.3.2 Bind 裝置 { #332-bind-device }

```powershell
# Set device as shareable (only need to execute once)
usbipd bind --busid 1-9
```

**預期輸出：**

```
usbipd: info: Device with busid '1-9' was already shared.
```

或是第一次執行時：

```
usbipd: info: Device with busid '1-9' successfully shared.
```

#### 3.3.3 將裝置 Attach 到 WSL { #333-attach-device-to-wsl }

```powershell
# Attach device to WSL (need to execute after each unplug)
usbipd attach --wsl --busid 1-9
```

**預期輸出：**

```
usbipd: info: Using WSL distribution 'Ubuntu-22.04' to attach; the device will be available in all WSL 2 distributions.
usbipd: info: Detected networking mode 'nat'.
usbipd: info: Using IP address 172.25.176.1 to reach the host.
```

⚠️ **重要提醒**：
- **每次拔插 USB 裝置之後**，都必須重新執行 `usbipd attach`
- 裝置斷電或重新啟動後，也需要重新 attach
- 若看到錯誤，請先嘗試 `usbipd detach --busid 1-9`，然後再重新 attach

### 3.4 確認裝置連線 { #34-verify-device-connection }

開啟 WSL 終端機並執行：

```bash
lsusb
```

**預期輸出應包含：**

```
Bus 001 Device 002: ID 0d28:0204 NXP ARM mbed
```

✅ 若您看到這一行，表示裝置已成功 attach 到 WSL。

❌ 若沒有看到，請檢查：
1. 是否已在 Windows 上執行 `usbipd attach`
2. USB 線是否正確連接
3. 裝置是否有供電

---

## 4. WSL 設定 { #4-wsl-configuration }

### 4.1 更新系統 { #41-update-system }

```bash
sudo apt update
sudo apt upgrade -y
```

### 4.2 安裝 OpenOCD 相依套件 { #42-install-openocd-dependencies }

⚠️ **此步驟至關重要**。缺少這些函式庫會導致 OpenOCD 失敗，或顯示難以診斷的錯誤。

```bash
sudo apt install -y \
  libusb-1.0-0 \
  libusb-1.0-0-dev \
  libhidapi-hidraw0 \
  libhidapi-dev \
  libjaylink0 \
  libgpiod2 \
  libftdi1-2 \
  libcapstone4
```

### 4.3 確認安裝 { #43-verify-installation }

```bash
# Check if critical libraries are installed
dpkg -l | grep -E "libusb|libhidapi|libjaylink"
```

**預期輸出應包含：**

```
ii  libhidapi-hidraw0:amd64  0.11.0-1  amd64  ...
ii  libjaylink0:amd64        0.2.0-1   amd64  ...
ii  libusb-1.0-0:amd64       2:1.0.26  amd64  ...
```

---

## 5. Rafael-IoT-SDK 設定 { #5-rafael-iot-sdk-setup }


### 5.1 必要檔案清單 { #51-required-files-checklist }

您需要從 **Rafael-IoT-SDK** 複製以下目錄：

```
Rafael-IoT-SDK/tools/
├── Debugger/OpenOCD/
│   ├── bin/
│   │   └── linux/
│   │       └── openocd          # OpenOCD executable
│   └── script/
│       ├── interface/
│       │   └── cmsis-dap.cfg    # CMSIS-DAP interface config
│       └── target/
│           └── rt58x.cfg         # RT58x chip config
└── toolchain/arm/
    └── Linux/
        └── bin/
            ├── arm-none-eabi-gdb       # GDB debugger
            ├── arm-none-eabi-objdump   # Disassembly tool
            ├── arm-none-eabi-nm        # Symbol table tool
            └── ... (other toolchain files)
```

### 5.2 測試 OpenOCD { #52-test-openocd }

```bash
# Test if OpenOCD can execute normally
./tools/Debugger/OpenOCD/bin/linux/openocd --version
```

**預期輸出：**

```
Open On-Chip Debugger 0.12.0
Licensed under GNU GPL v2
...
```

❌ **若發生錯誤**：
- `cannot execute binary file`：架構不符，請確認使用的是 Linux 版本
- `error while loading shared libraries`：缺少相依函式庫，請回到 4.2 節重新安裝

---

## 6. 韌體燒錄 { #6-firmware-flashing }

### 6.1 燒錄 command { #61-flash-command }

在 Rafael-IoT-SDK 目錄中執行：

```bash
./tools/Debugger/OpenOCD/bin/linux/openocd \
  -f ./tools/Debugger/OpenOCD/script/interface/cmsis-dap.cfg \
  -f ./tools/Debugger/OpenOCD/script/target/rt58x.cfg \
  -s ./tools/Debugger/OpenOCD/script \
  -c "program ./build/helloworld_RT582.elf 0x8000" \
  -c "reset run" \
  -c "shutdown"
```

### 6.2 Command 說明 { #62-command-explanation }

| 參數                         | 說明                                |
| ---------------------------- | ----------------------------------- |
| `-f interface/cmsis-dap.cfg` | 指定 debugger 介面設定              |
| `-f target/rt58x.cfg`        | 指定目標晶片設定                    |
| `-s <path>`                  | 腳本搜尋路徑                        |
| `-c "program <file> <addr>"` | 將韌體燒錄到指定位址                |
| `-c "reset run"`             | Reset 並執行                          |
| `-c "shutdown"`              | 燒錄完成後關閉 OpenOCD              |

### 6.3 常見的燒錄位址 { #63-common-flash-addresses }

| 晶片型號   | 韌體位址         | Bootloader 位址    |
| ---------- | ---------------- | ------------------ |
| RT58x      | 0x00008000       | 0x00000000         |
| RT584x     | 0x10010000       | 0x10000000         |

### 6.4 燒錄輸出範例 { #64-flash-output-example }

**燒錄成功的輸出：**

```
Open On-Chip Debugger 0.12.0
...
Info : CMSIS-DAP: Interface ready
Info : clock speed 100 kHz
Info : SWD DPIDR 0x0bc11477
Info : [rt58x.cpu] Cortex-M0 r0p0 processor detected
Info : [rt58x.cpu] target has 4 breakpoints, 2 watchpoints
...
** Programming Started **
Info : Padding image section 0 at 0x00008000 with 256 bytes
** Programming Finished **
** Verify Started **
** Verified OK **
** Resetting Target **
shutdown command invoked
```

✅ 若您看到 `Verified OK`，表示燒錄成功。

❌ **常見錯誤**：
- `Error: init mode failed`：請參閱第 12 節疑難排解
- `Error: timed out while waiting for target halted`：時脈速度太快，需要降低

---

## 7. 啟動 OpenOCD { #7-openocd-startup }


### 7.1 設定執行權限 { #71-set-execute-permission }

```bash
chmod +x ./tools/Debugger/OpenOCD/bin/linux/oepnocd
chmod +x ./tools/Debugger/OpenOCD/script/openocd_rt58x.sh
```

### 7.2 啟動 OpenOCD { #72-start-openocd }

```bash
# Method 1: Execute script directly
/tools/Debugger/OpenOCD/script/openocd_rt58x.sh (rt581/rt582/rt583/rt584h/rt584l/rt584ha4/rf1301)

```

### 7.3 確認 OpenOCD 成功啟動 { #73-verify-openocd-started-successfully }

**成功的輸出範例：**

```
Open On-Chip Debugger 0.12.0
Licensed under GNU GPL v2
...
Info : Listening on port 50001 for tcl connections
Info : Listening on port 50002 for telnet connections
Info : CMSIS-DAP: Interface ready
Info : clock speed 100 kHz
Info : SWD DPIDR 0x0bc11477
Info : [rt58x.cpu] Cortex-M0 r0p0 processor detected
Info : [rt58x.cpu] target has 4 breakpoints, 2 watchpoints
Info : starting gdb server for rt58x.cpu on 50000
Info : Listening on port 50000 for gdb connections
```

✅ 若您看到 `Listening on port 50000 for gdb connections`，表示 GDB server 已就緒。

⚠️ **請保持此終端機開啟。** debug 工作階段期間，OpenOCD 必須持續執行。

### 7.4 停止 OpenOCD { #74-stop-openocd }

按下 `Ctrl + C` 即可停止 OpenOCD。

---

## 8. OpenOCD 設定最佳化 { #8-openocd-configuration-optimization }

### 8.1 SWD 時脈速度調整（重要） { #81-swd-clock-speed-adjustment-important }

**問題現象：**

```
Error: Error connecting DP: cannot read IDR
```

**根本原因：**

RT58x 晶片的 SWD 介面對時脈速度很敏感。預設速度 1000 kHz 可能太快，這可能導致通訊失敗。


### 8.2 速度建議 { #82-speed-recommendations }

| 速度 (kHz) | 使用情境                                   | 穩定性                     |
| ---------- | ------------------------------------------ | -------------------------- |
| 1000       | 理想條件（短線、良好的電源）               | ⚠️ 不穩定                   |
| 500        | 一般條件                                   | ⚠️ 可能不穩定               |
| 100        | **建議值**（適用於大多數情況）             | ✅ 穩定                     |
| 50         | 長線、雜訊環境                             | ✅ 非常穩定（但較慢）       |

### 8.3 依環境調整 { #83-adjust-based-on-environment }

若 100 kHz 仍然不穩定，您可以再進一步降低：

```tcl
adapter speed 50
```

### 8.5 其他可能的最佳化 { #85-other-possible-optimizations }

若問題持續，請檢查以下因素：

1. **VTref 電壓**：
   ```tcl
   # Add to rt58x.cfg (if supported)
   adapter_nsrst_delay 100
   jtag_ntrst_delay 100
   ```

2. **Reset 設定**：
   ```tcl
   # Ensure correct reset configuration
   reset_config srst_only srst_nogate
   ```

3. **硬體檢查**：
   - 杜邦線長度 < 20cm
   - 使用屏蔽線（若可能）
   - 確保接地良好

---

## 9. VS Code Debug 設定 { #9-vs-code-debug-configuration }

### 9.1 安裝 Cortex-Debug Extension { #91-install-cortex-debug-extension }

1. 開啟 VS Code
2. 按下 `Ctrl + Shift + X` 開啟 Extensions 面板
3. 搜尋 `Cortex-Debug`
4. 安裝 **marus25.cortex-debug**

### 9.2 設定說明 { #92-configuration-explanation }

| 設定項目                 | 說明                                          |
| ------------------------ | --------------------------------------------- |
| `gdbTarget`              | OpenOCD 的 GDB 連接埠（預設 50000）           |
| `gdbPath`                | arm-none-eabi-gdb 的完整路徑                  |
| `executable`             | 含有 debug 符號的 .out 檔案                   |
| `servertype: "external"` | 使用外部 GDB Server（OpenOCD）                |
| `postAttachCommands`     | 連線後自動執行的 GDB command                     |

### 9.3 開始 Debug { #93-start-debugging }

1. **確認 OpenOCD 正在另一個終端機中執行**（請參閱第 7 節）
2. 在 VS Code 中，按下 `F5` 或按一下 debug 面板中的啟動按鈕
3. 選擇專案與開發板
4. debugger 會連線到目標並停在 `main` 函式

### 9.4 Debug 操作 { #94-debug-operations }

| 操作      | 快速鍵              | 說明                                     |
| --------- | ------------------- | ---------------------------------------- |
| Continue  | `F5`                | 繼續執行程式                             |
| Step Over | `F10`               | 執行下一行，不會進入被呼叫的函式。       |
| Step Into | `F11`               | 進入函式                                 |
| Step Out  | `Shift + F11`       | 離開目前的函式                           |
| Restart   | `Ctrl + Shift + F5` | 重新開始 debug                           |
| Stop      | `Shift + F5`        | 停止 debug                               |

### 9.5 設定 Breakpoint { #95-setting-breakpoints }

- **行 breakpoint**：按一下行號左側
- **條件式 breakpoint**：在 breakpoint 上按一下滑鼠右鍵 → Edit Breakpoint → 輸入條件運算式
- **Logpoint**：在 breakpoint 上按一下滑鼠右鍵 → Add Logpoint → 輸入訊息

---

## 10. Python 環境設定 { #10-python-environment-setup }

Rafael-IoT-SDK 中的某些工具需要 Python 環境。

### 10.1 安裝 Python 與基本工具 { #101-install-python-and-basic-tools }

```bash
sudo apt update
sudo apt install -y \
  python3 \
  python3-pip \
  python3-venv \
  python3-setuptools \
  python3-wheel
```

### 10.2 安裝 Matter 所需的 Python 套件 { #102-install-required-python-packages-for-matter }

```bash
# Use --user flag to install to user directory
pip3 install --user \
  click \
  pyserial \
  cryptography \
  cbor2 \
  coloredlogs \
  construct
```

### 10.3 確認安裝 { #103-verify-installation }

```bash
# Check Python version
python3 --version

# Check installed packages
pip3 list | grep -E "click|pyserial|cryptography"
```

**預期輸出：**

```
Python 3.10.12
click          8.1.7
cryptography   41.0.5
pyserial       3.5
```

---

## 11. Debug 工作流程 { #11-debugging-workflow }

### 11.1 完整的 Debug 流程 { #111-complete-debug-flow }

```
┌─────────────────────────────────────────────────────────┐
│ 1. Connect Hardware                                     │
│    - Connect CMSIS-DAP to PC                            │
│    - Connect CMSIS-DAP to RT58x board (SWD interface)   │
│    - Power on the board                                 │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│ 2. Windows: Forward USB to WSL                          │
│    PowerShell (Admin):                                  │
│    > usbipd list                                        │
│    > usbipd attach --wsl --busid 1-9                    │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│ 3. WSL: Verify device                                   │
│    $ lsusb                                              │
│    Should see: ID 0d28:0204 NXP ARM mbed                │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│ 4. Start OpenOCD                                        │
│    $ cd ~/Rafael-IoT-SDK                                │
│    $ ./openocd_rt58x.sh rt58x                           │
│     **Keep this terminal open                           │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│ 5. VS Code: Start debugging                             │
│    - Open Rafael-IoT-SDK workspace                       │
│    - Press F5 to start debugging                        │
│    - Select project and board                           │
│    - Debugger halts at main                             │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│ 6. Debug                                                │
│    - Set breakpoints                                    │
│    - Step through code                                  │
│    - Inspect variables                                  │
│    - View call stack                                    │
└─────────────────────────────────────────────────────────┘
```

### 11.2 Debug 工作階段管理 { #112-debug-session-management }

#### 開始新的 Debug 工作階段 { #start-new-debug-session }

```bash
# Terminal 1: Start OpenOCD (if not already running)
./openocd_rt58x.sh rt58x

# VS Code: Press F5 to start debugging
```

#### 結束 Debug 工作階段 { #end-debug-session }

```bash
# VS Code: Shift + F5 to stop debugging
# Terminal 1: Ctrl + C to stop OpenOCD (if needed)
```

#### 重新連線 Debugger { #reconnect-debugger }

若 debugger 中斷連線：

1. 停止 VS Code debug（`Shift + F5`）
2. 停止 OpenOCD（`Ctrl + C`）
3. 重新啟動 OpenOCD（`./openocd_rt58x.sh`）
4. 重新啟動 VS Code debug（`F5`）

### 11.3 常見的 Debug 工作 { #113-common-debug-tasks }

#### 檢視變數值 { #view-variable-values }

```gdb
# In VS Code's Debug Console
-exec print variable_name
-exec p variable_name

# View struct
-exec p *struct_ptr

# View array
-exec p array[0]@10    # View first 10 elements
```

#### 檢視記憶體 { #view-memory }

```gdb
-exec x/10x 0x20000000    # View 10 words in hex
-exec x/10c 0x20000000    # View 10 bytes as characters
```

#### 檢視暫存器 { #view-registers }

```gdb
-exec info registers      # View all registers
-exec p $r0              # View specific register
```

#### 檢視呼叫堆疊 { #view-call-stack }

```gdb
-exec bt                 # Show backtrace
-exec frame 2            # Switch to frame 2
```

---

## 12. 疑難排解 { #12-troubleshooting }

### 12.1 USB 裝置問題 { #121-usb-device-issues }

#### 問題：WSL 中看不到 CMSIS-DAP { #issue-cmsis-dap-not-visible-in-wsl }

**現象：**

```bash
$ lsusb
# Device 0d28:0204 is missing from the output
```

**解決方式：**

1. **檢查 Windows 是否已 attach：**
   ```powershell
   # PowerShell (Admin)
   usbipd list
   # Confirm device state is "Attached - Ubuntu-22.04"
   ```

2. **若狀態為「Not shared」或「Not attached」：**
   ```powershell
   usbipd bind --busid 1-9
   usbipd attach --wsl --busid 1-9
   ```

3. **若問題持續：**
   ```powershell
   # Try detach then attach
   usbipd detach --busid 1-9
   usbipd attach --wsl --busid 1-9
   ```

4. **最後手段：重新插拔 USB 裝置：**
   - 拔除 CMSIS-DAP
   - 等待 5 秒
   - 重新插上
   - 執行 `usbipd attach --wsl --busid 1-9`

### 12.2 OpenOCD 連線問題 { #122-openocd-connection-issues }

#### 問題：Error connecting DP: cannot read IDR { #issue-error-connecting-dp-cannot-read-idr }

**現象：**

```
Error: Error connecting DP: cannot read IDR
```

**根本原因：**
- SWD 時脈速度太快
- VTref 電壓不足
- 接線問題

**解決方式：**

1. **降低 SWD 時脈速度（最常見的解決方式）：**
   ```bash
   # Edit rt58x.cfg
   nano tools/Debugger/OpenOCD/script/target/rt58x.cfg

   # Change adapter speed to 100 or lower
   adapter speed 100
   ```

2. **檢查硬體連接：**
   - 確認 VTref 腳位已連接
   - 使用三用電表量測 VTref 電壓（應為 3.3V）
   - 檢查 SWDIO、SWCLK、GND 的連接

3. **檢查目標板電源：**
   - 確認目標板已開機
   - 檢查 LED 指示燈是否亮起

4. **嘗試 reset：**
   ```bash
   # While OpenOCD is running, execute in another terminal
   telnet localhost 50002
   > reset halt
   > exit
   ```

#### 問題：timed out while waiting for target halted { #issue-timed-out-while-waiting-for-target-halted }

**現象：**

```
Error: timed out while waiting for target halted
```

**解決方式：**

1. **降低時脈速度：**
   ```tcl
   adapter speed 50
   ```

2. **增加逾時時間：**
   加入 `rt58x.cfg`：
   ```tcl
   adapter speed 100
   jtag configure rt58x.cpu -event examine-end {
       targets rt58x.cpu
       halt
       wait_halt 2000
   }
   ```

3. **檢查目標板狀態：**
   - 目標板可能處於低功耗模式
   - 嘗試手動 reset 目標板

### 12.3 GDB 連線問題 { #123-gdb-connection-issues }

#### 問題：Connection refused (port 50000) { #issue-connection-refused-port-50000 }

**現象：**

```
Error: Unable to connect to GDB server at localhost:50000
Connection refused
```

**根本原因：**
OpenOCD 未執行，或 GDB Server 未啟動

**解決方式：**

1. **檢查 OpenOCD 是否正在執行：**
   ```bash
   ps aux | grep openocd
   ```

2. **檢查連接埠是否正在監聽：**
   ```bash
   netstat -tuln | grep 50000
   # or
   ss -tuln | grep 50000
   ```

3. **重新啟動 OpenOCD：**
   ```bash
   # Stop existing OpenOCD
   sudo killall openocd

   # Restart
   ./openocd_rt58x.sh rt584h
   ```

4. **檢查防火牆設定：**
   ```bash
   sudo ufw status
   # If enabled, allow port 50000
   sudo ufw allow 50000/tcp
   ```

#### 問題：GDB encodings error { #issue-gdb-encodings-error }

**現象：**

```
Python Exception <class 'LookupError'> unknown encoding: ANSI_X3.4-1968
```

**根本原因：**
Python 環境的編碼設定問題

**解決方式：**

```bash
# Add to ~/.bashrc
echo 'export LC_ALL=C.UTF-8' >> ~/.bashrc
echo 'export LANG=C.UTF-8' >> ~/.bashrc

# Reload configuration
source ~/.bashrc

# Restart VS Code and WSL
```

### 12.4 VS Code Debug 問題 { #124-vs-code-debug-issues }

#### 問題：找不到可執行檔 { #issue-executable-file-not-found }

**現象：**

```
Error: Unable to find executable file at ./build/<project name>_<chip>.elf
```

**解決方式：**

1. **確認檔案路徑正確：**
   ```bash
   ls -lh ./build/<project name>_<chip>.elf
   ```

#### 問題：無法設定 Breakpoint { #issue-breakpoint-cannot-be-set }

**現象：**
Breakpoint 顯示為灰色圓圈或警告符號

**解決方式：**

1. **確認編譯時包含 debug 符號：**
   ```bash
   # Check if compilation options include -g
   # Ensure using debug mode when recompiling
   ```

2. **檢查原始碼檔案路徑是否相符：**
   - 在 VS Code 中開啟的檔案路徑必須與編譯時使用的路徑一致

3. **使用 `set breakpoint pending on`：**
   此 command 已包含在 `launch.json` 的 `postAttachCommands` 中

### 12.5 Rafael-IoT SDK 特有問題 { #125-rafael-iot-sdk-specific-issues }


#### 問題：缺少 Python 相依套件 { #issue-python-dependencies-missing }

**現象：**

```
ModuleNotFoundError: No module named 'click'
```

**解決方式：**

重新安裝 Python 相依套件（請參閱第 10 節）：

```bash
pip3 install --user click pyserial cryptography cbor2 coloredlogs
```

---

## 13. 常見錯誤速查表 { #13-common-errors-quick-reference }

| 錯誤訊息                               | 可能原因                                        | 解決方式                                  | 參考章節          |
| -------------------------------------- | ----------------------------------------------- | ----------------------------------------- | ----------------- |
| `cannot read IDR`                      | SWD 時脈太快 / VTref 問題 / 接線錯誤            | 將 adapter speed 降低到 100 或 50         | 8.2, 12.2         |
| `timed out while waiting`              | 目標未就緒 / 時脈太快                           | 降低時脈速度 / 增加逾時時間               | 12.2              |
| `CMSIS-DAP not found`                  | 未執行 usbipd attach                            | 重新執行 attach command                      | 3.3.3, 12.1       |
| `Connection refused (50000)`           | OpenOCD 未執行                                  | 啟動 OpenOCD                              | 7.3, 12.3         |
| `GDB encodings error`                  | Python 編碼設定問題                             | 設定 LC_ALL 與 LANG 環境變數              | 12.3              |
| `No such file openocd`                 | 未複製 OpenOCD 或權限不足                       | 重新複製並設定執行權限                    | 5.3, 12.5         |
| `error while loading shared libraries` | 缺少相依函式庫                                  | 安裝 OpenOCD 相依套件                     | 4.2               |
| `Unable to find executable file`       | 檔案路徑錯誤 / 尚未編譯                         | 檢查路徑或重新編譯                        | 12.4              |
| `Breakpoint cannot be set`             | 缺少 debug 符號 / 路徑不符                      | 以 debug 模式編譯 / 檢查路徑              | 12.4              |
| `ModuleNotFoundError`                  | 缺少 Python 相依套件                            | 安裝所需的 Python 套件                    | 10.2, 12.5        |

---

## 14. 附錄 { #14-appendix }

### 14.1 參考資源 { #141-reference-resources }

#### 官方文件 { #official-documentation }
- **usbipd-win 專案**：https://github.com/dorssel/usbipd-win
- **OpenOCD 官方文件**：http://openocd.org/documentation/
- **ARM Cortex-M 開發指南**：https://developer.arm.com/documentation/

#### Rafael IoT SDK { #rafael-iot-sdk }
- **程式碼儲存庫**：https://github.com/RafaelMicro/Rafael-IoT-SDK

#### VS Code Extensions { #vs-code-extensions }
- **Cortex-Debug**：https://marketplace.visualstudio.com/items?itemName=marus25.cortex-debug

### 14.2 連接埠使用 { #142-port-usage }

| 連接埠 | 通訊協定 | 用途          | 備註                          |
| ------ | -------- | ------------- | ----------------------------- |
| 50000  | TCP      | GDB Server    | GDB 連線連接埠                |
| 50001  | TCP      | TCL Server    | OpenOCD 腳本介面              |
| 50002  | TCP      | Telnet Server | 互動式 command 介面                |

### 14.3 檔案路徑速查 { #143-file-path-quick-reference }

```
Rafael-IoT-SDK/
├── .vscode/
│   └── launch.json                    # VS Code debug configuration
├── tools/
│   ├── Debugger/
│   │   └── OpenOCD/
│   │       ├── bin/linux/openocd      # OpenOCD executable
│   │       └── script/
│   │           ├── interface/
│   │           │   └── cmsis-dap.cfg  # CMSIS-DAP configuration
│   │           │── target/
│   │           │   └── rt58x.cfg      # RT58x chip configuration
│   │           └── openocd_rt58x.sh   # OpenOCD startup script
│   └── toolchain/
│       └── arm/Linux/bin/
│           └── arm-none-eabi-gdb      # GDB debugger
├── build/
│   └── <project>-<chip>.elf  # Debug symbols file
│
└──
```

### 14.4 常用 command 速查 { #144-common-commands-quick-reference }

#### Windows（PowerShell，系統管理員） { #windows-powershell-administrator }

```powershell
# List USB devices
usbipd list

# Bind device
usbipd bind --busid 1-9

# Attach to WSL
usbipd attach --wsl --busid 1-9

# Detach
usbipd detach --busid 1-9
```

#### WSL { #wsl }

```bash
# Verify USB device
lsusb | grep "0d28:0204"

# Start OpenOCD
./openocd_rt58x.sh

# Stop all OpenOCD processes
sudo killall openocd

# Check if OpenOCD is running
ps aux | grep openocd

# Check port listening
netstat -tuln | grep 5000
```

#### OpenOCD Telnet command { #openocd-telnet-commands }

```bash
# Connect to OpenOCD
telnet localhost 50002

# Common commands
> halt                 # Halt target
> resume               # Resume execution
> reset halt           # Reset and halt
> reset run            # Reset and run
> reg                  # View registers
> mdw 0x20000000 10    # View memory (10 words)
> exit                 # Exit telnet
```

### 14.5 硬體接線參考 { #145-hardware-wiring-reference }

#### CMSIS-DAP 連接 RT58x 開發板 { #cmsis-dap-to-rt58x-board }

| CMSIS-DAP 腳位   | RT58x 腳位   | 說明                                                 |
| ---------------- | ------------ | ---------------------------------------------------- |
| VTref            | VDD / 3V3    | 目標參考電壓（僅用於偵測，不是供電）                 |
| SWDIO            | SWDIO        | 資料線                                               |
| SWCLK            | SWCLK        | 時脈線                                               |
| GND              | GND          | 接地（必須連接）                                     |
| RESET (optional) | RESET / nRST | 硬體 reset（建議連接）                                 |

⚠️ **重要注意事項：**
- VTref 僅用於電壓偵測。請勿用它來為開發板供電。
- 請檢查 GND 連接。GND 連接不良是常見的問題原因。
- 請讓杜邦線保持在 20 cm 以內。較長的線會造成干擾。
- RESET 線是選用的，但它能讓 debug 更穩定。

### 14.6 版本相容性 { #146-version-compatibility }

| 元件      | 建議版本    | 最低版本   | 備註                                |
| --------- | ----------- | ---------- | ----------------------------------- |
| Windows   | 11          | 10 (1903+) | 必須支援 WSL2                       |
| WSL       | 2           | 2          | WSL1 不支援 USB 轉發                |
| Ubuntu    | 22.04 LTS   | 20.04 LTS  | 建議使用 LTS 版本                   |
| OpenOCD   | 0.12.0      | 0.11.0     | 來自 RT58x SDK                      |
| VS Code   | 最新版      | 1.70.0     | 必須支援 cortex-debug extension     |
| Python    | 3.10+       | 3.8+       | Kconfig 編輯器需要                  |

### 14.7 效能最佳化建議 { #147-performance-optimization-recommendations }

1. **SWD 時脈速度**：
   - 開發 debug：100 kHz（建議）
   - 穩定之後：可嘗試提高到 500 kHz
   - 量產燒錄：1000 kHz（需確保穩定）

2. **GDB 最佳化**：
   加入 `launch.json` 的 `preLaunchCommands`：
   ```jsonc
   "preLaunchCommands": [
     "set mem inaccessible-by-default off",
     "set remotetimeout 60",
     "set print pretty on"
   ]
   ```

3. **OpenOCD 記錄層級**：
   ```bash
   # Reduce log output to improve performance
   sudo ./tools/Debugger/OpenOCD/bin/linux/openocd \
     -s ./tools/Debugger/OpenOCD/script \
     -f interface/cmsis-dap.cfg \
     -f target/rt58x.cfg \
     -c "gdb_port 50000; tcl_port 50001; telnet_port 50002" \
   ```

### 14.8 安全性建議 { #148-security-recommendations }

1. **權限管理**：
   - 僅在必要時使用 sudo
   - 可考慮使用 udev 規則來避免使用 sudo（見下方）

2. **不使用 sudo 存取 USB（選用設定）**：

   建立 udev 規則：
   ```bash
   sudo nano /etc/udev/rules.d/99-cmsis-dap.rules
   ```

   加入內容：
   ```
   # CMSIS-DAP debugger
   SUBSYSTEM=="usb", ATTR{idVendor}=="0d28", ATTR{idProduct}=="0204", MODE="0666", GROUP="plugdev"
   ```

   重新載入規則：
   ```bash
   sudo udevadm control --reload-rules
   sudo udevadm trigger

   # Add current user to plugdev group
   sudo usermod -a -G plugdev $USER

   # Logout and login to apply group changes
   ```

3. **網路安全**：
   - GDB Server 只監聽 127.0.0.1（localhost）
   - 請勿將 50000-50002 連接埠暴露給外部網路

### 14.9 授權資訊 { #149-license-information }

- **OpenOCD**：GPL v2
- **ARM Toolchain**：依 ARM 授權
- **usbipd-win**：GPL v3
- **cortex-debug**：MIT License

### 14.10 貢獻與意見回饋 { #1410-contribution-and-feedback }

若您發現本文件有任何錯誤或有改進建議，請透過以下方式回饋：

1. 向專案儲存庫提交 Issue
2. 寄送電子郵件給技術支援團隊
3. 在團隊會議中提出

---

## 結語 { #conclusion }

本指南涵蓋了在 WSL 環境中使用 OpenOCD debug RT58x 晶片的完整工作流程。完成本文件中的步驟後，您可以：

✅ 成功設定 Windows + WSL2 開發環境
✅ 使用 CMSIS-DAP debugger 連接 RT58x
✅ 透過 VS Code 進行原始碼層級的 debug
✅ 解決常見的連線與設定問題

---

