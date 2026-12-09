# VS Code Debug 參考 { #vs-code-debug-reference }

要開始 debug 工作階段，請使用 Rafael extension。請參閱 [Rafael Extension，「Debug」](sdk_extension.md#debug)。本頁列出工作階段執行時會出現的 debug 工具列按鈕與面板。

## Debug 工具列 { #debug-toolbar }

| 按鈕 | 功能 | 快速鍵 |
|---|---|---|
| Reset Device | Reset 程式執行 | |
| Continue | 繼續執行程式 | F5 |
| Step Over | 執行目前這一行，然後停在此函式的下一行 | F10 |
| Step Into | 逐行進入被呼叫的函式 | F11 |
| Step Out | 執行直到目前的函式返回 | Shift+F11 |
| Restart | 重新啟動 debug 工作階段 | Ctrl+Shift+F5 |
| Stop | 停止 debug 工作階段 | Shift+F5 |

## Debug 面板 { #debug-panels }

- **Variables** — 顯示目前範圍內的變數值。程式執行時，您可以檢視或修改這些值。
- **Watch** — 追蹤您所選變數或運算式的值。
- **Call Stack** — 顯示目前作用中的函式呼叫順序。
- **Breakpoints** — 列出所有 breakpoint。您可以啟用或停用每一個 breakpoint。
- **XPeripherals** — 依名稱顯示 MCU 周邊暫存器的值。它會從晶片的 SVD 檔案讀取暫存器名稱。
- **Debug Console** — 用於輸入 debugger command 及檢視程式輸出的互動式主控台。

## 選用的額外工具 { #optional-extras }

這些額外工具並非必要。

- **Memory View** — 十六進位記憶體檢視器。若您需要的功能超出 Debug Console 的 `-exec x/10x <addr>` command，請使用它。它需要另外安裝 `mcu-debug.memory-view` extension。
- 若要使用序列埠主控台，請使用 Rafael extension 內建的 **Serial Monitor**。請參閱 [Rafael Extension，「Serial Monitor」](sdk_extension.md#serial-monitor)。這不需要另外安裝 extension。
