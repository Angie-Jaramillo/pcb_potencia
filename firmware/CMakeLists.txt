cmake_minimum_required(VERSION 3.13)

# Requiere el Pico SDK. Defina PICO_SDK_PATH o abra la carpeta con la
# extensión "Raspberry Pi Pico" de VS Code.
set(PICO_BOARD pico CACHE STRING "Placa: Raspberry Pi Pico (RP2040)")
include($ENV{PICO_SDK_PATH}/external/pico_sdk_import.cmake)

project(modulacion C CXX ASM)
set(CMAKE_C_STANDARD 11)
pico_sdk_init()

add_executable(modulacion Modulacion.c)
target_link_libraries(modulacion pico_stdlib hardware_pwm hardware_irq)

# Comandos por el puerto USB
pico_enable_stdio_usb(modulacion 1)
pico_enable_stdio_uart(modulacion 0)
pico_add_extra_outputs(modulacion)
