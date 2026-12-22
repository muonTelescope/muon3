// Board description for the Pico SDK
#pragma once
pico_board_cmake_set(PICO_PLATFORM, rp2040)
#define PICO_XOSC_STARTUP_DELAY_MULTIPLIER 64
#define PICO_BOOT_STAGE2_CHOOSE_W25Q080 1       // also right for the W25Q128
#define PICO_FLASH_SPI_CLKDIV 2
#ifndef PICO_FLASH_SIZE_BYTES
#define PICO_FLASH_SIZE_BYTES (16 * 1024 * 1024)
#endif
