# Muon3 station firmware (RP2040). Needs the Pico SDK 2.x (PICO_SDK_PATH) with its tinyusb submodule, and arm-none-eabi-gcc.
#   cmake -B build -G Ninja && ninja -C build     -> build/muon3.uf2
# TEST_FAST=ON shortens the minute to 3 s and the settling time to 1 s, for the emulator test only.
cmake_minimum_required(VERSION 3.13)
set(PICO_BOARD muon3)
list(APPEND PICO_BOARD_HEADER_DIRS ${CMAKE_CURRENT_LIST_DIR}/src)
include($ENV{PICO_SDK_PATH}/external/pico_sdk_import.cmake)
project(muon3 C CXX ASM)
set(CMAKE_C_STANDARD 11)
pico_sdk_init()
option(TEST_FAST "3 s minutes, for the emulator" OFF)
add_executable(muon3 src/main.c src/core.c src/count.c src/analog.c src/sensors.c src/flashlog.c src/usb.c)
pico_generate_pio_header(muon3 ${CMAKE_CURRENT_LIST_DIR}/coinc.pio)
target_include_directories(muon3 PRIVATE src)
target_compile_options(muon3 PRIVATE -Wall -Wextra)
if(TEST_FAST)
  target_compile_definitions(muon3 PRIVATE MINUTE_MS=3000u SETTLE_MS=1000u)
endif()
# A missing value is NaN: without these the ROM floating point turns NaN / 100 into infinity
target_compile_definitions(muon3 PRIVATE PICO_FLOAT_PROPAGATE_NANS=1 PICO_DOUBLE_PROPAGATE_NANS=1)
target_link_libraries(muon3 pico_stdlib pico_unique_id pico_rand hardware_pio hardware_dma hardware_pwm hardware_adc hardware_i2c hardware_flash hardware_watchdog tinyusb_device tinyusb_host)
pico_set_program_name(muon3 "Muon3 station")
pico_add_extra_outputs(muon3)
