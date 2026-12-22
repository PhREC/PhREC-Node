#pragma once

#include <stdint.h>
#include "utils/crc.h"
#include "messages_definitions.h"

#ifdef __cplusplus
#include <set>

inline std::set<uint16_t> hw_ids = {};
inline bool lock_node_id = true;
#endif

inline uint16_t hw_id = 0;
inline uint8_t node_id = 0;

#ifndef BAUD_RATE
#define BAUD_RATE 580000
#endif
#define FRAME_SIZE 10

// Size of buffer after message
#define BUFFER_OVERHEAD 1

#define FRAME_TIME ((FRAME_SIZE + BUFFER_OVERHEAD) / BAUD_RATE)

#if defined(USE_CAN) && (USE_CAN + 0 != 0)
#undef USE_RS485
#undef USE_CAN
#define USE_CAN 1
#define USE_RS485 0
#elif defined(USE_RS485) && (USE_RS485 + 0 != 0)
#undef USE_RS485
#undef USE_CAN
#define USE_RS485 1
#define USE_CAN 0
#else
#define USE_RS485 1
#define USE_CAN 0
#endif
