# 編譯流程（Rafael CMake） { #compiler-flow-rafael-cmake }
CMake 是一套多用途的跨平台建置系統產生器，能以不依賴特定編譯器的方式，簡化專案建置流程的管理。它支援多種編譯器與作業系統，對於必須在不同平台上維持一致建置環境的開發人員而言，是不可或缺的工具。使用 CMake 的主要優點之一，是它能產生原生的建置工具檔案（例如 Ninja 或 Makefile），再用來執行高效率的建置。這樣的彈性讓開發人員可以選擇最適合自己工作流程的工具。

IoT SDK 以 CMake 作為主要的建置工具，並特別針對 Rafael Micro 的編譯環境進行調整。此設定包含一系列 CMake 函式與巨集，以及特定的編譯流程，可有效率地建置 IoT SDK 韌體。透過 CMake，開發人員可以輕鬆產生 makefile 與專案檔案，確保跨多個平台都有順暢且一致的編譯體驗，進而提升應用程式的可攜性與穩健性，更容易管理複雜的建置設定與相依關係。

此外，IoT SDK 提供建議的範例與元件作為範本，讓開發人員能快速開始他們的專案。這些範例與元件旨在展示最佳實務與典型的使用情境，協助開發人員瞭解並善用 SDK 的完整功能。憑藉 CMake 強大的建置管理，以及針對 Rafael Micro 環境量身打造的支援，開發人員可以簡化開發流程、縮短設定時間，並更專注於打造創新的 IoT 解決方案。

本指南分為兩個主要部分：建立應用程式範例的說明，以及在 IoT SDK 中開發元件的詳細步驟。

---
# SDK CMake API { #sdk-cmake-api }
本文件概述 Rafael IoT SDK 中所使用的自訂 CMake 函式與巨集，用於管理元件標記（component tagging）、建立函式庫、新增原始檔案，以及其他各種與建置相關的工作

## 專案基本 API { #project-basic-apis }
專案基本（Project Basic）類別包含用於設定與管理專案的必要函式與巨集，其中包括產生元件標記、建立函式庫，以及定義主要原始檔案。

### sdk_generate_component_tag { #sdk_generate_component_tag }
為目前的目錄或指定的元件名稱產生元件標記。

範例： 
```CMake
sdk_generate_component_tag()
sdk_generate_component_tag($<component_name>)
```

### sdk_generate_library { #sdk_generate_library }
為目前的目錄或指定的函式庫名稱產生靜態函式庫。

範例： 
```CMake
sdk_generate_library()
sdk_generate_library($<library_name>)
```

### sdk_set_main_file { #sdk_set_main_file }
設定專案的主檔案。

範例： 
```CMake
sdk_set_main_file(${CMAKE_CURRENT_LIST_DIR}/main.c)
```

### setup_project { #setup_project }
以指定的設定來設定專案，並將其連結到 SDK 介面函式庫。

範例： 
```CMake
setup_project($<project_name>)
```

### sdk_use_app_lib { #sdk_use_app_lib }
新增應用程式函式庫，並將其連結到 SDK 介面函式庫。

範例： 
```CMake
sdk_use_app_lib()
```

### 公用 API { #public-apis }
Public 類別包含用於新增原始檔、引入目錄，以及編譯定義的函式，這些項目在整個 SDK 中皆可存取。這些函式有助於管理對外公開的元件與相依關係。

### sdk_ifndef { #sdk_ifndef }
若變數尚未定義，則為其設定預設值。

範例： 
```CMake
sdk_ifndef(CONFIG_SAMPLE false)
```

### sdk_add_compile_definitions { #sdk_add_compile_definitions }
將編譯定義新增到 SDK 介面函式庫。

範例： 
```CMake
sdk_add_compile_definitions(-DSIMPLE=1)
```

### sdk_add_compile_definitions_ifdef { #sdk_add_compile_definitions_ifdef }
若指定的功能已啟用，則將編譯定義新增到 SDK 介面函式庫。

範例： 
```CMake
sdk_add_compile_definitions(CONFIG_SAMPLE -DSIMPLE=1)
```

### sdk_library_add_sources { #sdk_library_add_sources }
將原始檔案新增到目前的靜態函式庫。

範例： 
```CMake
sdk_library_add_sources(src/main.c)
```

### sdk_library_add_sources_ifdef { #sdk_library_add_sources_ifdef }
若指定的功能已啟用，則將原始檔案新增到目前的靜態函式庫

範例： 
```CMake
sdk_library_add_sources_ifdef(CONFIG_SAMPLE src/main.c)
```

### sdk_add_include_directories { #sdk_add_include_directories }
將 include 目錄新增到 SDK 介面函式庫。

範例： 
```CMake
sdk_add_include_directories(inc)
```

### sdk_add_system_include_directories { #sdk_add_system_include_directories }
將系統 include 目錄新增到 SDK 介面函式庫。

範例： 
```CMake
sdk_add_system_include_directories(inc)
```

### sdk_add_include_directories_ifdef { #sdk_add_include_directories_ifdef }
若指定的功能已啟用，則將 include 目錄新增到 SDK 介面函式庫。

範例： 
```CMake
sdk_add_include_directories_ifdef(CONFIG_SAMPLE inc)
```

## 私有 API { #private-apis }
Private 類別包含處理內部元件的函式，例如私有的 include 目錄與編譯定義。這些函式可確保專案的內部細節維持封裝。

### sdk_add_private_include_directories { #sdk_add_private_include_directories }
將私有 include 目錄新增到目前的靜態函式庫。

範例： 
```CMake
sdk_add_private_include_directories(inc)
```

### sdk_add_private_include_directories_ifdef { #sdk_add_private_include_directories_ifdef }
若指定的功能已啟用，則將私有 include 目錄新增到目前的靜態函式庫。

範例： 
```CMake
sdk_add_private_include_directories_ifdef(CONFIG_SAMPLE inc)
```

### sdk_add_private_compile_definitions { #sdk_add_private_compile_definitions }
將私有編譯定義新增到目前的靜態函式庫。

範例： 
```CMake
sdk_add_private_compile_definitions(-DSIMPLE=1)
```

### sdk_add_private_compile_definitions_ifdef { #sdk_add_private_compile_definitions_ifdef }
若指定的功能已啟用，則將私有編譯定義新增到目前的靜態函式庫。

範例： 
```CMake
sdk_add_private_compile_definitions_ifdef(CONFIG_SAMPLE -DSIMPLE=1)
```

---
# 應用程式範例指南 { #application-example-guide }

- 範例專案

範例：examples/helloworld/CMakeLists.txt
```CMake
sdk_add_include_directories(${CMAKE_CURRENT_LIST_DIR}/helloworld/Include)

sdk_use_app_lib()
target_sources(app PRIVATE
    ${CMAKE_CURRENT_LIST_DIR}/helloworld/app.c
)

sdk_set_main_file(${CMAKE_CURRENT_LIST_DIR}/helloworld/main.c)
setup_project(helloworld)
```


---
# 元件指南 { #components-guide }

- 中層 CMakefile

範例：components/CMakeLists.txt
```CMake
message(STATUS "Apply Component List:")
sdk_add_subdirectory(${CMAKE_CURRENT_LIST_DIR}/libc)
sdk_add_subdirectory(${CMAKE_CURRENT_LIST_DIR}/utility)
sdk_add_subdirectory(${CMAKE_CURRENT_LIST_DIR}/network)
sdk_add_subdirectory_ifdef(CONFIG_BUILD_COMPONENT_CPC ${CMAKE_CURRENT_LIST_DIR}/cpc)
sdk_add_subdirectory(${CMAKE_CURRENT_LIST_DIR}/platform)
```

範例：components/utility/CMakeLists.txt
```CMake
sdk_generate_component_tag()
sdk_add_subdirectory_ifdef(CONFIG_BUILD_COMPONENT_UTILITY ${CMAKE_CURRENT_LIST_DIR}/utility)
sdk_add_subdirectory_ifdef(CONFIG_BUILD_COMPONENT_LOG ${CMAKE_CURRENT_LIST_DIR}/log)
sdk_add_subdirectory_ifdef(CONFIG_BUILD_COMPONENT_UART_STDIO ${CMAKE_CURRENT_LIST_DIR}/uart_stdio)
sdk_add_subdirectory_ifdef(CONFIG_BUILD_COMPONENT_CLI ${CMAKE_CURRENT_LIST_DIR}/cli)
sdk_add_subdirectory_ifdef(CONFIG_BUILD_COMPONENT_ENHANCED_FLASH_DATASET ${CMAKE_CURRENT_LIST_DIR}/EnhancedFlashDataset)
```

- 函式庫 CMakefile

範例：components/utility/log/CMakeLists.txt
```CMake
sdk_generate_library(log)
sdk_add_compile_options(-DLOG_LEVEL=${CONFIG_LOG_LEVEL})
sdk_add_include_directories(.)
sdk_library_add_sources(log.c)
```

範例：components/utility/uart_stdio/CMakeLists.txt
```CMake
sdk_generate_library(uart_stdio)
sdk_add_include_directories(Inc)
sdk_library_add_sources(uart_stdio.c)
```

- 發行用靜態函式庫 CMakefile

範例：components/utility/log/CMakeLists.txt.in
```
sdk_add_static_library(log)
sdk_add_compile_options( -DLOG_LEVEL=${CONFIG_LOG_LEVEL} )
sdk_add_include_directories( . )
```

範例：components/utility/uart_stdio/CMakeLists.txt.in
```CMake
sdk_add_static_library(uart_stdio)
sdk_add_include_directories(Inc)
```
