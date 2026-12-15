#include <Arduino.h>
#include <queue>
#include <functional>

extern TIM_HandleTypeDef htim3;
extern TIM_HandleTypeDef htim14;

uint64_t htim3_time;
uint64_t htim14_time;
uint64_t htim14_delta_last;

std::unordered_map<TIM_HandleTypeDef*, uint64_t*> current_time = {
    {&htim3, &htim3_time},
    {&htim14, &htim14_time}
};

using htim3_time_pair = std::pair<uint64_t, std::function<void()>>;
std::priority_queue<htim3_time_pair, std::vector<htim3_time_pair>, std::greater<htim3_time_pair>> htim3_queue;

using htim14_time_pair = std::pair<uint64_t, std::function<void()>>;
std::priority_queue<htim14_time_pair, std::vector<htim14_time_pair>, std::greater<htim14_time_pair>> htim14_queue;

std::unordered_map<TIM_HandleTypeDef*, decltype(htim3_queue)*> timer_queues = {
    {&htim3, &htim3_queue},
    {&htim14, &htim14_queue}
};

// Delay on htim3 is in frame time increments (defined in messages.h or messages.md)
// Each time the HTIM3 timer interrupts out frame time increments by 1
// And it resets when a message is received
// Delay on htim14 is in microseconds increments
void DELAY_CALL(TIM_HandleTypeDef *htim, uint32_t delay, std::function<void()> function);


#ifdef __cplusplus
extern "C" {
#endif

void MX_TIM_Init(void);
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim);
void DELAY_CALL(TIM_HandleTypeDef *htim, uint64_t delay_us, void* function);
void RESET_TIM(TIM_HandleTypeDef *htim);

#ifdef __cplusplus
}
#endif
    