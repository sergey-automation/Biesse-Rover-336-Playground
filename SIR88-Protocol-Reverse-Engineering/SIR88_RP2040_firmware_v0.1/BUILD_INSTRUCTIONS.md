# Сборка и прошивка SIR88_RP2040_firmware_v2.1

## Окружение

Все команды выполняются в **PowerShell 5.1** (не CMD, не bash).

### Пути

| Компонент | Путь |
|---|---|
| Проект | `C:\Pico\sir88_v21` |
| Pico SDK | `C:\Pico\tools\sdk\2.3.1` |
| Toolchain (ARM GCC 15.2) | `C:\Pico\tools\toolchain\15_2_Rel1` |
| CMake | `C:\Pico\tools\cmake\v4.3.4\bin\cmake.exe` |
| Ninja | `C:\Pico\tools\ninja\v1.13.2\ninja.exe` |
| pioasm (готовый) | `C:\Pico\tools\tools\2.3.1\pioasm\pioasm.exe` |
| picotool (готовый) | `C:\Pico\tools\picotool\2.3.1\picotool\picotool.exe` |
| Архив исходников v2.1 | `C:\485_2911\SIR88_RP2040_firmware_v2.1` |

### Исходные файлы

```
C:\Pico\sir88_v21\
├── main.c            — основная программа (Core 0 = USB, Core 1 = RS-485)
├── uart9.pio         — PIO-программы tx9, rx9
├── CMakeLists.txt    — конфигурация сборки
├── tusb_config.h     — настройки TinyUSB
├── usb_descriptors.c — USB дескрипторы (VID 0xCAFE, PID 0x4011)
└── build_local\      — директория сборки (создаётся автоматически)
```

## Команды сборки

Выполнить **все строки подряд в одном вызове PowerShell**:

```powershell
$env:PICO_SDK_PATH = "C:\Pico\tools\sdk\2.3.1"
$env:PICO_TOOLCHAIN_PATH = "C:\Pico\tools\toolchain\15_2_Rel1"
$env:PATH = "C:\Pico\tools\cmake\v4.3.4\bin;C:\Pico\tools\ninja\v1.13.2;C:\Pico\tools\toolchain\15_2_Rel1\bin;C:\Pico\tools\tools\2.3.1\pioasm;C:\Pico\tools\picotool\2.3.1\picotool;$env:PATH"
Set-Location C:\Pico\sir88_v21
cmake -S . -B build_local -G Ninja -DPICO_BOARD=pico -DCMAKE_BUILD_TYPE=Release -Dpioasm_DIR=C:/Pico/tools/tools/2.3.1/pioasm -Dpicotool_DIR=C:/Pico/tools/picotool/2.3.1/picotool
cmake --build build_local
```

> **Важно:** `$env:PATH` задаётся в той же строке команды, что и запуск cmake. Не разделяй установку PATH и запуск cmake на разные вызовы — переменная не сохранится.

## Результат сборки

```
C:\Pico\sir88_v21\build_local\sir88_v2.uf2
```

## Прошивка контроллера

1. Отключи чёрную Pico от USB.
2. Зажми кнопку `BOOTSEL`.
3. Подключи USB Type-C к компьютеру.
4. Отпусти кнопку — появится съёмный диск `D:\` (RPI-RP2).
5. Скопируй UF2:

```powershell
Copy-Item "C:\Pico\sir88_v21\build_local\sir88_v2.uf2" -Destination "D:\" -Force
```

6. Диск `D:\` исчезнет, Pico перезагрузится и начнёт выполнять прошивку.

## Проверка

После прошивки в Диспетчере устройств Windows должно появиться:
- **SIR88-21** (COM-порт, CDC-ACM)

## Критические ошибки (НЕ ДЕЛАЙ ТАК)

| Ошибка | Причина | Правильно |
|---|---|---|
| Использовать `cmd /c` для набора переменных | `cmd` некорректно передаёт PATH вложенным процессам | Использовать PowerShell, одна строка команд |
| Разделять `$env:PATH = ...` и `cmake` на разные вызовы | PATH теряется между вызовами | Всё в одном вызове PowerShell |
| Не указать `-Dpioasm_DIR` и `-Dpicotool_DIR` | CMake пытается собрать pioasm/picotool из исходников и не находит компилятор C++ для Windows | Указать пути к готовым `.exe` |
| Использовать `set_sys_clock_khz(120000, true)` | USB-клиок делится на 6 → 20 МГц вместо 48 МГц, USB не работает | `set_sys_clock_khz(120000, false)` |
| Искать pioasm/picotool в PATH вместо `-D*_DIR` | CMake игнорирует PATH и собирает из Git | Использовать флаги `-Dpioasm_DIR=... -Dpicotool_DIR=...` |

## Пины RS-485

| Пин RP2040 | Функция |
|---|---|
| GP0 | DI — передача |
| GP1 | DE — разрешение передачи |
| GP2 | RE — разрешение приёма |
| GP3 | RO — приём |
| GP25 | Встроенный светодиод |
| 3V3 | Питание ST3485EBDR |
| GND | Общий |

## USB-протокол

Бинарный протокол с CRC32. Команды:

| op | Назначение |
|---|---|
| 1 | Загрузка команд (Settings + Cmd[]) |
| 2 | Старт сканирования RS-485 |
| 3 | Запрос накопленных результатов (Core 1 продолжает работать) |
| 4 | Стоп сканирования |
| 5 | Получить настройки |
| 6 | Получить состояние |
