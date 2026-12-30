# PhREC Bootloader

The PhREC bootloader allows for updating the firmware for all PhREC nodes along an RS485 line over UART.

# PhREC V1.0 vs V2.0

The PhREC V1.0 uses a STM32F030C8T6 which does not support CAN, since a majority of this firmware was implemented with that board in mind the blind firmware upload is done purely over UART on the RS485 line. Though once we put the PhREC V2.0 which uses a STM32F103C8T6 through testing we can try and implement firmware uploading over CAN.

# Upload Protocol

Bla bla bla reed solomon