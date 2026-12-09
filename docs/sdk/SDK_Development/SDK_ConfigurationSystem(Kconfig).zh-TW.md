# 設定系統（Kconfig） { #configuration-system-kconfig }

## 簡介 { #introduction }

Rafael IoT SDK 的應用程式與核心元件，可在編譯過程中依特定的應用與平台需求進行客製化。此客製化是透過 Kconfig 達成，Kconfig 與 Linux 核心所使用的是同一套功能強大的設定系統。其主要目標是讓使用者在不需直接修改任何原始碼的情況下，就能進行大量的設定，使開發流程更有效率且更具彈性。

設定選項（稱為 symbol）定義於 Kconfig 檔案中。這些 symbol 可代表各種設定與功能，可依應用程式的需求開啟或關閉。Kconfig 檔案同時也描述不同 symbol 之間的相依關係，確保只套用有效的設定，藉此避免衝突，並確保所有相依關係都被妥善管理。

Symbol 可以歸入 menu 與 sub-menu，有助於維持井然有序且對使用者友善的設定介面。這種結構化的方式讓開發人員能輕鬆瀏覽各種設定選項，依需求直接地啟用或停用功能。透過 Kconfig，開發人員可以快速讓 Rafael IoT SDK 適應各種硬體平台與應用需求，確保最佳的效能與功能。

---

## 使用 Kconfig 介面 { #using-kconfig-interfaces }

有兩種互動式設定介面可用來瀏覽 Kconfig 選項並進行暫時性的變更：menuconfig 與 guiconfig。menuconfig 是以終端機為基礎、使用 curses 的介面，而 guiconfig 則提供圖形化的設定介面。

> :grey_exclamation: 若要在 WSL 上使用 guiconfig，您需要安裝 Linux GUI 應用程式。詳細資訊請參閱[此指南](https://learn.microsoft.com/zh-tw/windows/wsl/tutorials/gui-apps)。

您也可以手動編輯專案根目錄中的 .config 檔案來變更設定。不過，使用其中一種設定介面通常更為方便，因為它們會妥善管理設定 symbol 之間的相依關係。

如果您嘗試在 ```.config``` 中啟用一個相依條件未滿足的 symbol，該指定會被忽略，並在重新設定時被覆寫。

---

## KConfig 安裝 { #kconfig-install }

1. 安裝 [Python on Windows](https://www.python.org/downloads/windows/)
2. 在終端機中安裝 "kconfiglib"

    ```powershell
    pip install kconfiglib==14.1.0
    ```

3. 使用 KConfig（在 SDK 根目錄）

    - Command line UI

    ```powershell
    python3 -m menuconfig
    ```

    - GUI

    ```powershell
    python3 -m guiconfig
    ```

---

## KConfig 基本使用 { #kconfig-basic-using }

menuconfig 與 guiconfig 介面是在開發期間設定應用程式的多功能工具，可用來嘗試各種設定。本教學旨在詳述如何讓這些設定成為永久且可靠的設定，以確保開發環境的一致性與穩定性。您可以在此進一步瞭解 Kconfig 語言及其功能。瞭解這些介面能增進您依需求精準調整應用程式的能力，並促進有效率且有成效的開發實務。

menuconfig 與 guiconfig 介面可用於在應用程式開發期間嘗試各種設定。本指南說明如何讓這些設定成為永久設定。（<https://www.kernel.org/doc/html/latest/kbuild/kconfig-language.html>）

- Basic Config：此關鍵字用來定義一個新的設定選項

    ``` kconfig
    config  <config_name>
        <config_type>  <prompt>
        default <default_value/default_section>
        <depends_section>
        <select_section>
        help
            <help_message>
    ```

    範例

    ``` kconfig
    config FPU
        bool "Support floating point operations"
        depends on HAS_FPU
    ```

    在 menuconfig 中，會顯示如下：

    ``` kconfig
    [ ] Support floating point operations
    ```

- comment：定義在設定過程中顯示給使用者的註解，該註解同時也會寫入輸出檔案。

    ``` kconfig
    # This is comment
    ```

- menu/endmenu：定義一個 menu，所有相依於它的選項皆為其子選項。

    ``` kconfig
    menu "MENU_A"
    endmenu
    ```

- choice/endchoice：定義一組選項。

    ``` kconfig
    choice
        prompt "EXAMPLE_CHOICE"
        default VAL_DEFAULT
    config VAL_DEFAULT
        int 0
    config VAL_1
        int 1
    config VAL_2
        int 2
    endchoice
    ```

- if/endif：定義 if 結構。

    ``` kconfig
    if VAL_1
    endif # VAL_1
    ```

- source：引入其他 Kconfig。

    ``` kconfig
    source "<path>/Kconfig"
    ```

- config dependence：加入設定相依關係（B、C 相依於 A）

    ```
    config A
        bool "A"
        default 1
        select B
        select C

    config B
        bool "B"
        depends on A
        default 0

    config C
        bool "C"
        depends on A
        default 0
    ```

---

## Rafal IoT SDK 中的 KConfig { #kconfig-in-rafal-iot-sdk }

重要的設定項目控制下列來源的編譯：

- 裝置設定：config/devices.config</br>管理 CHIP_TYPE 與 BOARD_TYPE。
- 元件設定：config/components.config</br>管理元件是否啟用。
- 專案設定：config/example.config</br>選擇要編譯的範例。

詳細的元件與專案設定值，需在元件或專案的 Kconfig 中設定（例如：components/cpc/Kconfig）
