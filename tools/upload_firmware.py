# TODO :: Actually write this lol

# SPEC :: User Input
## User has the following additional options
## --help : prints the help page
## --CAN : Uploads over CAN (Requires a USB to CAN)             
## --RS485 : Uploads over RS485 (Requires USB to RS485)         | Default Option
## --firmware ? : Defines what .bin file to upload to the PhREC
## --COM ? : Defines which COM port to upload the firmware too  | Default First Found
## --BAUD ? : Defines the BAUD to upload firmware at            | Default 115200
## -v : Verbose mode

## Default command usage
## python upload_firmware.py firmware.bin
## expands to
## python upload_firmware.py --RS485 --COM 1 --BAUD 115200 --firmware firmware.bin


# SPEC :: Default behaviour (RS485)
## Sends the firmware upload message from the libPhREC.so or libPhREC.dll
## Split the firmware into 232 byte chuncks
## Run the Reed-Solomon algorithm over each chunk
## Generate a list of all 255 byte