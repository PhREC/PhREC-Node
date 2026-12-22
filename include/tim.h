#pragma once

#ifdef __cplusplus
#include <Arduino.h>
#include <queue>
#include <functional>
#endif

extern TIM_HandleTypeDef htim3;
extern TIM_HandleTypeDef htim14;

uint64_t htim3_time;
uint64_t htim14_time;
uint64_t htim14_delta_last;

#ifdef __cplusplus

bool compare(const std::pair<uint64_t, std::function<void()>>& a, const std::pair<uint64_t, std::function<void()>>& b){
    return a.first > b.first;
}

std::unordered_map<TIM_HandleTypeDef*, uint64_t*> current_time = {
    {&htim3, &htim3_time},
    {&htim14, &htim14_time}
};

using htim3_time_pair = std::pair<uint64_t, std::function<void()>>;
std::priority_queue<htim3_time_pair, std::vector<htim3_time_pair>, decltype(&compare)> htim3_queue(&compare);

using htim14_time_pair = std::pair<uint64_t, std::function<void()>>;
std::priority_queue<htim14_time_pair, std::vector<htim14_time_pair>, decltype(&compare)> htim14_queue(&compare);

std::unordered_map<TIM_HandleTypeDef*, decltype(htim3_queue)*> timer_queues = {
    {&htim3, &htim3_queue},
    {&htim14, &htim14_queue}
};

// Delay on htim3 is in frame time increments (defined in messages.h or messages.md)
// Each time the HTIM3 timer interrupts out frame time increments by 1
// And it resets when a message is received
// Delay on htim14 is in microseconds increments
void DELAY_Call(TIM_HandleTypeDef *htim, uint32_t delay, const std::function<void()> function);


extern "C" {
#endif

void MX_TIM_Init(void);
void SET_TIM3_Waittime(uint32_t node_id, uint32_t message_count);
void TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim);
void DELAY_Call(TIM_HandleTypeDef *htim, uint64_t delay_us, void* function);
void RESET_Tim(TIM_HandleTypeDef *htim);

#ifdef __cplusplus
}
#endif
    