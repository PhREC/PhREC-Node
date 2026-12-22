#include "tim.h"
#include "messages.h"
#include "utils/general.h"

TIM_HandleTypeDef htim3;
TIM_HandleTypeDef htim14;

void MX_TIM_Init(void)
{
    TIM_ClockConfigTypeDef sClockSourceConfig = {0};
    //TIM 14 will be a general use timer for us to use for delays and other things
    htim14.Instance = TIM14;
    htim14.Init.Prescaler = 4800 - 1;          // 48 MHz / 4800 = 10 kHz tick
    htim14.Init.CounterMode = TIM_COUNTERMODE_UP;
    htim14.Init.Period = 10000 - 1;            // 10 kHz / 10000 = 1 Hz (1000 ms)
    htim14.Init.ClockDivision = TIM_CLOCKDIVISION_DIV1;
    htim14.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;
    HAL_TIM_Base_Init(&htim14);
    
    sClockSourceConfig.ClockSource = TIM_CLOCKSOURCE_INTERNAL;
    HAL_TIM_ConfigClockSource(&htim14, &sClockSourceConfig);

    SET_TIM3_Waittime(1, 1);

    HAL_TIM_RegisterCallback(&htim3, HAL_TIM_PERIOD_ELAPSED_CB_ID, TIM_PeriodElapsedCallback);
    HAL_TIM_RegisterCallback(&htim14, HAL_TIM_PERIOD_ELAPSED_CB_ID, TIM_PeriodElapsedCallback);
}

//TIM 3 will be our message frame timer
//So the period is our node_id's wait time
//This is a one shot timer that will reset every time a message is received
void SET_TIM3_Waittime(uint32_t node_id, uint32_t message_count){
    if(HAL_TIM_Base_GetState(&htim3) != HAL_TIM_STATE_RESET){
        HAL_TIM_Base_Stop(&htim3);
        HAL_TIM_Base_DeInit(&htim3);
    }
    
    TIM_ClockConfigTypeDef sClockSourceConfig = {0};
    
    htim3.Instance = TIM3;
    htim3.Init.Prescaler = 4800 - 1;          // 48 MHz / 4800 = 10 kHz tick
    htim3.Init.CounterMode = TIM_COUNTERMODE_UP;
#ifdef USE_CAN
    int message_size = sizeof(Message::body);
#else
    int message_size = sizeof(Message);
#endif
    uint64_t bits = (FRAME_SIZE * message_size * message_count) + BUFFER_OVERHEAD;
    uint64_t ticks = iceil(1000000ULL * bits * node_id, BAUD_RATE);
    htim3.Init.Period = ticks - 1;
    htim3.Init.ClockDivision = TIM_CLOCKDIVISION_DIV1;
    htim3.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;
    HAL_TIM_Base_Init(&htim3);

    sClockSourceConfig.ClockSource = TIM_CLOCKSOURCE_INTERNAL;
    HAL_TIM_ConfigClockSource(&htim3, &sClockSourceConfig);
}

void TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim){
    uint64_t current_time = 0;

    auto& queue = timer_queues[htim];

    if(htim->Instance == TIM3){
        // This is our message frame timer, it fires
        // when it is our turn to send a message.
        // We want to turn off the timer and reset the time to 0
        htim3_time = 0;
        HAL_TIM_Base_Stop(&htim3);

        // We also want to send ALL of the message that are in our queue
        // This should almost always be 1 message, but in certain cases
        // Such as a sensor data response message, we may have multiple messages to send
        
        // That functionality is handled at the end of this function
        // since our htim3_time is reset to 0, it will force all messages
        // in the queue to be sent
    }

    if(htim->Instance == TIM14){
        // This is our general purpose timer
        htim14_time = htim->Instance->CNT - htim14_delta_last;
        htim14_delta_last = htim->Instance->CNT;
        current_time = htim14_time;        
    }

    //Each function in our queue has a time pair associated with it (64bit unsigned time)
    //if the time on our queue is less than or equal to the current time we want to execute it
    //We want to execute all functions that fufull this criteria
    for(;!queue->empty() && queue->top().first <= current_time;){
            auto function = queue->top().second;
            queue->pop();
            function();
        }

}

void DELAY_Call(TIM_HandleTypeDef *htim, uint64_t delay, const std::function<void()> function){
    auto& queue = timer_queues[htim];
    uint64_t function_time = *current_time[htim] + delay;
    queue->push({function_time, function});
}

void RESET_Tim(TIM_HandleTypeDef *htim){
    if(htim->Instance == TIM3){
        htim3_time = 0;
    }
    
    if(htim->Instance == TIM14){
        htim14_time = 0;
        htim14_delta_last = 0;
    }
}