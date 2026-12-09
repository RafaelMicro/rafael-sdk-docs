# 建置您的第一個範例（Hello World） { #build-your-first-example-hello-world }

本頁說明如何在 RT582 EVB 上編譯並燒錄 `helloworld` 範例。過程使用 Rafael VS Code extension。各按鈕的說明請參閱 [Rafael Extension](sdk_extension.md)。

1. 安裝 VS Code 與 Rafael extension。請參閱[設定指南](sdk_setup.md)。
2. 在 VS Code 中開啟 SDK 資料夾。
3. 按一下狀態列中 extension 的 **Build Configuration** 項目。選取以下值：
   - **Project**：`examples/helloworld`
   - **Chip / Board**：`RT582-EVB`
   - **Build Type**：`Release` 或 `Debug`
4. 按一下 **Build**。第一次編譯時，請改按 **Rebuild**。編譯完成後，側邊欄的 **Output** 列會顯示 Flash 與 RAM 使用量，以及編譯產生的 `.bin` 與 `.hex` 檔案。
5. 將 EVK 的 SWD 排針連接到 CMSIS-DAP 探針或 J-Link 探針。
6. 按一下 **Download** 燒錄開發板。
7. 開啟 **Serial Monitor**。選取開發板的 COM port，並將鮑率（baud rate）設為 115200。
8. Reset 開發板。Hello World 範例會將輸出列印到主控台。

若您沒有 debug 探針，請改用 **Rafael: Download via UART (ISP Lite)**。請參閱 [Rafael Extension，「Download」](sdk_extension.md#download-flash-the-board)。

## 從 command line 編譯 { #building-from-the-command-line }

編譯時不需要 extension 或 VS Code。每次編譯都會執行一般的 CMake configure 步驟。此步驟會讀取一個由 Kconfig 產生的 `.config` 檔案。請使用 `-DCUSTOM_CONFIG_DIR` 選項來選擇這個檔案。每個範例針對每個支援的晶片，在範例自己的資料夾中各有一個 `default-<CHIP>-<BOARD>.config` 檔案。請將 `-DCUSTOM_CONFIG_DIR` 指向該檔案：

```sh
cmake -DCUSTOM_CONFIG_DIR="examples/helloworld/default-RT582-EVB.config" -S . -B build -G Ninja
cmake --build build
```

請確認 `arm-none-eabi-gcc`、`cmake` 與 `ninja` 已在 PATH 中。請參閱[設定指南](sdk_setup.md#3-install-the-arm-toolchain-and-add-it-to-the-path)。編譯會將輸出檔案寫入 build 目錄，檔名為 `<project>_<CHIP>.elf/.bin/.hex/.map`。
