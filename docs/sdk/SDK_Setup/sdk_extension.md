# Rafael Extension

The extension adds a full workbench for Rafael Micro **RT58x / RT584 /
RF1301** chips to VS Code. Pick an example. Build it. Flash it to your
board. Debug it. Watch its UART output. You do this from the sidebar. You do
not type build commands.

## Contents

- [Install](#install)
- [Key Words](#key-words)
- [Sidebar Overview](#sidebar-overview)
- [Build Configuration](#build-configuration)
- [Build](#build)
- [The Kconfig Editor](#the-kconfig-editor)
- [Create a New Project](#create-a-new-project)
- [Firmware Stamping (SHA256)](#firmware-stamping-sha256)
- [Download (Flash the Board)](#download-flash-the-board)
- [Debug](#debug)
- [Serial Monitor](#serial-monitor)
- [SDK Manager](#sdk-manager)
- [Documentation Browser](#documentation-browser)
- [Tools, Toolchain Manager, and Settings](#tools-toolchain-manager-and-settings)
- [Settings Reference](#settings-reference-rafael)
- [Troubleshooting](#troubleshooting)

## Install

1. Find the `.vsix` file in the SDK checkout, at
   `tools/rafael_extension/rafael-iot-<version>.vsix`.
2. Run this command from the SDK root, to install the file:
   ```sh
   code --install-extension tools/rafael_extension/rafael-iot-<version>.vsix
   ```
3. VS Code installs the `cortex-debug` debugger extension at the same time.
   This happens automatically. You do not need a separate step.
4. Open your `Rafael-IoT-SDK` checkout as the VS Code workspace folder
   (**File > Open Folder…**). The extension finds the file
   `cmake/entry.cmake` at the workspace root and activates itself. Its icon
   then appears in the Activity Bar, the strip of icons on the left side of
   the window.
5. Open the **Tools & SDK** area and check the **Tools** list. If ARM GCC,
   CMake, or Ninja shows no version, install it yourself before you build.
   See [Tools, Toolchain Manager, and Settings](#tools-toolchain-manager-and-settings).

If you are new to the extension, open **Help > Welcome > Walkthroughs**, then
select **Get started with Rafael IoT SDK**. This walkthrough shows the same
steps, with a checklist.

## Key Words

| Word | Meaning |
|---|---|
| **SDK root** | The main folder of your `Rafael-IoT-SDK` copy. You open this folder in VS Code. |
| **`.config`** | One file, at the SDK root. It stores your current build settings: the example, the chip, every option. The SDK builds firmware from this one file only. |
| **defconfig** | A ready-made settings file for one chip and board. Example: `default-RT582-EVB.config`. When you pick a chip, the extension copies its defconfig into `.config`. |
| **Build configuration** | Three choices, together: a project, a chip/board, and a build type (Debug or Release). |
| **Kconfig** | The SDK's settings system. Use the [Kconfig editor](#the-kconfig-editor) to view and change settings. Do not edit `.config` by hand. |
| **Debug probe** | A USB adapter that connects your PC to the board: **CMSIS-DAP** or **SEGGER J-Link**. |
| **ELF file** | Your compiled firmware, with debug information inside. |
| **SVD file** | A map of the chip's registers. The debugger uses it to show register names, not just numbers. |

## Sidebar Overview

The Rafael icon in the Activity Bar opens a sidebar. The sidebar has these
areas:

| Sidebar area | What it does |
|---|---|
| **Project** | Pick an example or your own project. Choose the chip and board. See which source files your build compiles, under **Sources**. |
| **Build & Download** | Build, Rebuild, Clean, and Download (flash) the current build configuration. |
| **Debug** | Start a debug session with the connected probe. |
| **Serial Monitor** | Open a terminal for the board's UART console. |
| **Tools & SDK** | See which versions of the compiler, CMake, Ninja, OpenOCD, and J-Link are in use, and where each one comes from. Install missing tools. |
| **SDK Manager** | Download, update, and switch between versions of the Rafael IoT SDK. |
| **Documentation** | Browse the SDK's own `docs/` folder without leaving VS Code. |

A gear icon opens the **Settings Panel**. This panel edits every `rafael.*`
setting on one page.

## Build Configuration

A **build configuration** has three parts: a project, a chip/board, and a
build type (Debug, Release, or another type). The status bar shows all
three parts at all times:

```
[icon] helloworld | RT582-EVB | Release     Build     Download     Serial
```

Click this status bar entry to open a picker. You can also run
**Rafael: Select Project / Chip / Build Type**. The picker has three steps:
project, then chip/board, then build type. The extension finds projects
automatically. Any folder under `examples/` or `user_project/` that contains
a `default-<chip>-<board>.config` file counts as a project.

When you select a chip, the extension copies that chip's defconfig over the
SDK's root `.config` file. Your Kconfig changes stay in place if you keep the
**same** project. If you switch to a **different** project, the extension
asks you to confirm first. The switch overwrites `.config` with that new
project's own defconfig.

## Build

- Click **Build**. You find this button in the status bar and in the
  sidebar. You can also run **Rafael: Build**. This step runs a CMake
  configure step when needed, then runs Ninja.
- Errors and warnings appear in the **Problems panel**. Click one to jump to
  that line of code. The status bar shows build progress as a percentage.
- The build writes output files to
  `<project>/build/<name>_<CHIP>.{elf,bin,hex,map}`. After each successful
  build, the sidebar's **Output** row shows Flash and RAM usage.
- **Rebuild** runs a clean build from scratch. **Clean** deletes the build
  output directory.
- Expand the **Sources** row under your project. This row lists exactly
  which source files the current configuration compiles. The extension
  reads this list from `compile_commands.json`. Click a file to open it.
  This row appears after your first build or configure step.
- Only one build can run at a time. The whole SDK shares one `.config` file.
- The build output panel prints the exact `cmake` and `ninja` commands it
  ran. Copy these commands to reproduce the same build in a plain terminal
  or in CI. Two extra steps are needed there: copy the project's defconfig
  onto `<sdk>/.config` first, and add the SDK's `toolchain/` `bin` folders
  to `PATH`.
- You can also save one build configuration as a VS Code task, in
  `tasks.json`:
  ```json
  { "type": "rafael-build", "project": "examples/helloworld",
    "defconfig": "RT582-EVB", "buildType": "Release",
    "problemMatcher": "$rafael-gcc" }
  ```

## The Kconfig Editor

Run **Rafael: Open Kconfig Editor**. You can also open it from the
sidebar's **Project** area.

The editor has three parts: a category list on the left, that category's
options on the right, and a details panel at the bottom. The details panel
shows help text, the option's type, its current value, and why an option is
on or off.

| File | What it is |
|---|---|
| `<sdk>/.config` | Your working settings file. **Save** writes to this file. The SDK builds from this file only. |
| `<project>/default-<chip>-<board>.config` | A template file. The extension copies it over `.config` when you switch project or chip. The editor does not write to it unless you ask. |

A plain **Save** keeps your change only while you build the *same* project.
If you switch projects or chips, the extension reapplies that project's
defconfig, and your change is lost. To make a change permanent, use
**Save ▾ → "Save as this example's default"**. This command writes your
change back into that example's own `default-*.config` file, after asking
you to confirm.

If a build changes the defconfig while the editor is open, the editor
reloads automatically. If you have unsaved edits, the editor warns you
instead. It does not discard your work.

The editor has two modes. A badge in the toolbar always shows the current
mode:

- **`menuconfig`** — the full editor. It checks option dependencies live. It
  greys out options you cannot use. It shows help text. This mode needs
  `python` and `pip install kconfiglib`.
- **`text mode (limited)`** — a fallback mode. The editor uses this mode
  when it cannot find Python or `kconfiglib`. This mode shows only options
  already present in `.config`. It does not check dependencies. It has no
  help text. If Python is installed but not found, set
  `rafael.kconfig.pythonPath` to its full path, then click **Reload**.

## Create a New Project

Run **Rafael: Create / Copy Project (template or example)**. This opens a
three-step wizard: name, then base, then chip. For the base, pick a blank
template (`examples/template/application`) or a copy of any existing
example.

The extension creates the project under `user_project/<name>`. This is the
only supported location for custom projects. The extension sets up the
defconfig automatically. The new project becomes your current build
configuration right away.

## Firmware Stamping (SHA256)

After every successful build, the extension writes the image size and a
SHA256 checksum of the whole image into both the `.bin` and the `.hex` file.
This step is automatic.

It only writes to an image that already has an empty `BUILD_INFO` space for
these two values. A project without `Version_Information` is left alone. An
image that is already stamped is left alone too.

Check the Output panel for the line `SHA256 stamped: <digest>`. You see a
warning if only the `.bin` file could be stamped, or if you try to download
a `.hex` file that was never stamped (Download uses the `.hex` file by
default).

## Download (Flash the Board)

- Click **Download**. This step flashes the current build configuration's
  firmware to the board. Progress moves through three stages: erase,
  program, and verify.
- Use **Set Download Target Binary** to pick a different file to flash.
- Download and Erase run inside the **Rafael Download** task. This task
  reuses one terminal tab. Build uses its own **Rafael Build** tab.

**Which probe the extension uses.** The sidebar's **Debug Probe** row always
names the probe the extension will use. This is either the probe you
selected, or the first probe the extension finds (for example,
`COM106 (auto)`). Run **Rafael: Select Debug Probe**, or click this row, to
pick a probe. This choice lasts only for the current VS Code window. The
picker always offers an **Auto** option to clear your choice.

A selected probe only matters when two or more probes are connected. If you
unplug it and only one probe is left, the extension uses that one and the
row says so (for example, `COM9 (pinned ABC123 not attached)`). If two or
more probes are still connected, Download and Debug stop and the row turns
into a warning. Click the row to choose again. For a choice that survives a
VS Code restart, set `rafael.debug.probeSerial` by hand.

The extension supports two probe types: **CMSIS-DAP** and **SEGGER
J-Link**. CMSIS-DAP works with the OpenOCD tool already bundled in the SDK.
It needs no extra install. For a J-Link probe, install SEGGER's J-Link
Software Pack. If the extension does not detect it, set
`rafael.tools.jlinkPath` to the install **folder**. On Windows, you must
install the J-Link Software Pack. Without it, SEGGER's own driver blocks
OpenOCD from reaching the probe. On Linux, the J-Link Software Pack is
optional. Without it, the SDK's bundled OpenOCD drives the J-Link probe
instead. If the extension finds no probe, run **Rafael: Probe Diagnostics**
to check what your computer can see.

**If you have no debug probe, use ISP Lite.** ISP Lite is a built-in UART
downloader. It needs no external tool. Run
**Rafael: Download via UART (ISP Lite)**:

1. Select the port, then click **Connect**. Power-cycle the board after
   this. ISP mode stays open for about 50 milliseconds after a reset, so
   connect before you reset the board. The status dot turns green once the
   extension connects, and the panel shows the flash size, chip ID, and
   chip series.
2. Click **Download**. Do not reset the board while this runs. One
   **Connect** session supports many downloads.

The **Download** and **Erase Chip…** buttons stay off until you connect. The
connection ends if you click **Disconnect**, close the panel, or an
operation fails. To connect again, power-cycle the board again.

The **Application image** row uses your current build by default. The
**Bootloader image** row is optional and empty by default. The extension
never fills it in for you, because a wrong bootloader stops the board from
starting. A `.bin` file needs an address (a `.hex` file already has one).
The extension guesses this address from your build configuration or the
connected chip. You can change it.

If the connected chip does not match your build configuration, the panel
shows a warning and `⚠ Connected`. It still lets you continue.

**Erase whole area** (a checkbox):

| Checkbox | What gets erased |
|---|---|
| Off (default) | Only the flash sectors your image actually uses |
| On | The whole application area |
| On, with a bootloader image | The bootloader area, and the application area |

None of these ever erase the MP calibration sector. **Erase Chip…** is a
separate action. It only erases. It does not write anything.

## Debug

Click **Debug** in the sidebar. You can also run **Rafael: Start Debug**:

1. The extension detects the connected probe automatically. It checks again
   every 3 seconds while the **Debug** area is open.
2. OpenOCD starts as a GDB server. For a J-Link probe, SEGGER's own J-Link
   GDB Server starts instead. The `cortex-debug` extension connects to this
   server. It uses your build's ELF file and the chip's SVD file.
3. You get breakpoints, stepping, variable inspection, and live views of
   peripheral registers.

While a session runs, the debug toolbar has these buttons:

| Button | Function | Shortcut |
|---|---|---|
| Reset Device | Reset the program | |
| Continue | Continue running | F5 |
| Step Over | Run the current line, then stop at the next line in this function | F10 |
| Step Into | Step into the called function | F11 |
| Step Out | Run until the current function returns | Shift+F11 |
| Restart | Restart the debug session | Ctrl+Shift+F5 |
| Stop | Stop the debug session | Shift+F5 |

The **Run and Debug** view shows these panels:

- **Variables** — the values of the variables in scope. You can change them.
- **Watch** — the variables or expressions you choose to track.
- **Call Stack** — the active function calls.
- **Breakpoints** — all breakpoints. You can enable or disable each one.
- **XPeripherals** — the chip's peripheral registers, by name, read from the SVD file.
- **Debug Console** — debugger commands and program output. For example,
  `-exec x/10x <addr>` prints 10 words of memory. For a full hex memory view,
  install the separate `mcu-debug.memory-view` extension.

`cortex-debug` is required. If you removed it, **Start Debug** tells you and
offers a button to install it again.

Pressing `F5` also starts a debug session. This uses a template
`.vscode/launch.json` file that the SDK regenerates on every configure step.
`F5` does not pick a specific probe. If more than one probe is attached, use
**Start Debug** from the sidebar instead of `F5`.

## Serial Monitor

Click **Serial** in the status bar. You can also run
**Rafael: Open Serial Monitor**. Pick a port, then a baud rate. The monitor
opens as a terminal tab. You can split this tab. You can also open more than
one port at the same time.

- The Enter key sends a line ending. `rafael.serial.lineEnding` controls
  which one. The default is CR.
- Turn on `rafael.serial.localEcho` to see your own typed characters, if the
  device does not echo them back.
- **Disconnect** releases the port. The panel stays open. **Reconnect**
  opens the port again. Use **Reconnect** after you unplug and replug the
  board too.
- **Break** sends a serial break signal.
- **Clear** only clears the view. The connection and any logging keep
  running.
- Click **Log** (or run **Rafael: Serial Monitor: Start/Stop Logging**) to
  write incoming data to a file with a timestamp in its name. You can read
  this file while it records. Do not **save** it from an editor while it is
  recording, because saving replaces what the file already holds.

## SDK Manager

The **SDK Manager** sidebar view lists SDK versions from GitHub. From here
you can install a version, update its submodules, open it as a workspace, or
remove it. The install location comes from *SDK Install Path*, in the
**Settings Panel**.

To switch versions, open a **different folder**. Right-click a version, then
choose **Open as Workspace** (opens a new window) or **Open SDK Folder in
Explorer**. Each window remembers its own build configuration.

`user_project/` folders do **not** move to a new SDK version by themselves.
Copy them by hand if you want the same custom project on a newer SDK
version.

## Documentation Browser

The **Documentation** sidebar view shows the SDK's own `docs/` folder as a
two-level list. Click a file to open it in VS Code's Markdown preview. This
view is empty until you open an SDK folder. It updates by itself when
`docs/` changes.

## Tools, Toolchain Manager, and Settings

**Tools** (under **Tools & SDK**) lists every tool in use: ARM GCC, CMake,
Ninja, OpenOCD, and SEGGER J-Link. Each row shows a version and a source
(**SDK bundled**, **from settings**, or **from PATH**). Right-click a row:

- **Change path…** sets one specific install. This choice always wins over
  the SDK's own bundled toolchain.
- **Reset to auto** removes your choice. The extension goes back to finding
  the tool automatically.

If a row shows no version, the extension cannot find that tool. Install ARM
GCC, CMake, and Ninja yourself, and add each one to the PATH. See the
[Setup guide, "Install the ARM toolchain"](sdk_setup.md#3-install-the-arm-toolchain-and-add-it-to-the-path).
As an alternative for CMake and Ninja only, run
**Rafael: Install / Manage Toolchain**. This installs them through your
system's own package manager: winget, Homebrew, apt, dnf, pacman, or
zypper. This command does not install ARM GCC.

**CMake must be version 3.24 through 3.31.** CMake 4.x breaks the SDK's
built-in mbedTLS. The toolchain manager only offers supported versions. If
you already have a too-new CMake installed, the manager warns you. Use
**Set CMake Path…** to fix it.

The **Settings Panel** edits every `rafael.*` setting on one page. Open it
from the gear icon in the sidebar, or run **Rafael: Open Settings Panel**.

## Settings Reference (`rafael.*`)

| Setting | Meaning |
|---|---|
| `sdk.path` | The SDK root folder, set by hand. Leave empty to let the extension find it. |
| `kconfig.pythonPath` | The Python program the Kconfig editor's menuconfig mode uses (needs `kconfiglib`). Leave empty to use `python3` or `python` from `PATH`. |
| `tools.gccPath` / `cmakePath` / `ninjaPath` / `openocdPath` | A tool's path, set by hand. The extension checks in this order: this setting, then the SDK's bundled copy, then `PATH`. |
| `tools.jlinkPath` | The SEGGER J-Link install **folder** (not the program file itself). Only needed for a J-Link probe. Leave empty to auto-detect the newest install found. |
| `build.configureOnSelect` | After you pick a project, chip, or build type, run a quick CMake configure step (about 1 second). This fills in the **Sources** list right away. Turn this off if you edit `.vscode/launch.json` by hand, because a configure step rewrites that file. |
| `flash.openocdArgs` | Extra arguments added before the Download or Erase command. |
| `serial.baudRate` | The default baud rate for the **Serial Monitor only**. ISP Lite ignores this setting. Valid range: 1200 to 4000000. |
| `serial.lineEnding` / `localEcho` | Serial Monitor behavior, described in [Serial Monitor](#serial-monitor). |
| `debug.gdbPath` | The default value is `arm-none-eabi-gdb`, meaning: use the `gdb` program next to the resolved ARM GCC, or `PATH` if none is found. Any other value is used exactly as typed. |
| `debug.svdPath` | Overrides the SVD file the extension picks automatically. |
| `debug.openocdArgs` | Extra arguments for the debug session's OpenOCD (separate from `flash.openocdArgs`). |
| `debug.interfaceCfg` / `gdbPort` / `adapterSpeed` | OpenOCD debug session options. `adapterSpeed` sets the SWD clock speed, and also applies to J-Link. Set it to `0` to let the target script decide. `gdbPort` accepts values from 1024 to 65535. |
| `debug.probeSerial` | A probe choice, by serial number, that survives a restart. Leave empty to use the first probe found. **Rafael: Select Debug Probe** does **not** change this setting. Its choice lasts for one window only and overrides this setting while that window is open. |

The extension still reads old settings under the `mcuBuild.*` name, from
before the extension's rename.

## Troubleshooting

| Problem | Fix |
|---|---|
| Board does not respond after firmware that sleeps (`Error connecting DP: cannot read IDR`) | Deep sleep turns off the debug port too. Download, Erase, and Debug retry automatically with a reset-and-connect step. Look for `woke the target on attempt 1` in the Output panel. If the problem stays, click (do not hold) the board's **RESET** button, then retry right away, or use **ISP Lite**, which never uses the debug port. Erase still needs the debug port. J-Link users are not affected. |
| "No Rafael IoT SDK detected" | Your workspace folder needs a `cmake/entry.cmake` file inside it. Or set `rafael.sdk.path` by hand. |
| Build fails because a tool is missing, or **Tools** shows no version for ARM GCC, CMake, or Ninja | Install that tool yourself and add it to the PATH. See the [Setup guide, "Install the ARM toolchain"](sdk_setup.md#3-install-the-arm-toolchain-and-add-it-to-the-path). For CMake and Ninja only, you can also run **Rafael: Install / Manage Toolchain**. |
| Wrong tool version, or you want a different compiler | In **Tools**, right-click a tool, then choose **Change path…** or **Reset to auto**. |
| "The .config does not select any example" | In the Kconfig editor, under **Select Application**, pick one specific example. Picking only a category (Bluetooth, Zigbee, and so on) is not enough. |
| Build errors do not show in the Problems panel | Check that the build ran through the extension, or through a `rafael-build` task, not through a plain terminal. |
| A "Select a Configure Preset" or "Select a Kit" popup appears when you open the folder | This popup comes from the **CMake Tools** extension. Add `"cmake.configureOnOpen": false` to the SDK folder's workspace settings to stop it. |
| The Kconfig editor badge says "text mode (limited)" | Install Python 3, then run `pip install kconfiglib`. Or set `rafael.kconfig.pythonPath` by hand, then click **Reload**. |
| "I saved my change, but it disappeared" | **Save** writes to `.config`, which the next project or chip switch overwrites. Use **Save ▾ → "Save as this example's default"** (see [The Kconfig Editor](#the-kconfig-editor)). |
| Download shows "No OpenOCD target script known" | The defconfig's `CONFIG_CHIP` value is not one the extension knows. The extension expects RT58x, RT584, or RF1301. |
| The extension cannot find a J-Link, or Download/Debug fails with a J-Link | Check that the J-Link Software Pack is installed. If it is not in the usual place, set `rafael.tools.jlinkPath` to its install **folder**. Run **Rafael: Probe Diagnostics**. |
| A company firewall or proxy blocks SDK downloads | The version list falls back to `git ls-remote`, which uses git's own proxy and certificate settings. Set `git config --global http.proxy` (and `http.sslCAInfo`, if the proxy intercepts HTTPS). If this still fails, install the SDK by hand, then use **Open Folder**. |
| "SDK is incomplete: its components/ submodule failed to download" | Click **Retry Submodules** on the message. Or right-click the version in **SDK Manager**, then choose **Update Submodules**. |
| The serial port is busy | Only one program can use a COM port at a time. If the Serial Monitor is using it, click **Disconnect** first. |
| On Linux: "Permission denied" when you open a port, or OpenOCD cannot see the probe | Your `udev` rule or `dialout` group is not set up yet. See [WSL Setup](sdk-wsl-setup.md). |
| Multi-root workspaces | The SDK folder does not need to be the first folder in your workspace. The extension always writes `.vscode/launch.json` and `c_cpp_properties.json` into the folder that actually holds the SDK. |
