#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif

enum {
    g_rs_frame_size = 255,
    g_rs_data_size = 223,
    g_rs_parity_size = 32
};

int reed_solomon(uint8_t* data, uint32_t size);

#ifdef __cplusplus
}
#endif