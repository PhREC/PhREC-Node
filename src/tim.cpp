#include "tim.h"
#include "messages.h"

void MX_TIM_Init(void)
{
    TIM_ClockConfigTypeDef sClockSourceConfig = {0};
    
    //TIM 3 will be our message frame timer
    //which means its period is going to be the time it takes
    //So the period is the time it take to send a message + buffer time
    htim3.Instance = TIM3;
    htim3.Init.Prescaler = 4800 - 1;          // 48 MHz / 4800 = 10 kHz tick
    htim3.Init.CounterMode = TIM_COUNTERMODE_UP;
#ifdef USE_CAN
    int message_size = sizeof(Message::body);
#else
    int message_size = sizeof(Message);
#endif
    htim3.Init.Period = BAUD_RATE * FRAME_SIZE * message_size + BUFFER_OVERHEAD; // Defined in messages.md
    htim3.Init.ClockDivision = TIM_CLOCKDIVISION_DIV1;
    htim3.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;
    HAL_TIM_Base_Init(&htim3);

    sClockSourceConfig.ClockSource = TIM_CLOCKSOURCE_INTERNAL;
    HAL_TIM_ConfigClockSource(&htim3, &sClockSourceConfig);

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
}

void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim){
    uint64_t current_time = 0;

    auto& queue = timer_queues[htim];

    if(htim->Instance == TIM3){
        // This is our message frame timer.
        // This timer will interrupt every time a message frame is sent
        // This lets us determine when this node is allowed to send a message
        // Based on the Node ID and the frame time
        htim3_time++;
        current_time = htim3_time;
        return;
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

void DELAY_CALL(TIM_HandleTypeDef *htim, uint64_t delay, std::function<void()> function){
    auto& queue = timer_queues[htim];
    uint64_t function_time = *current_time[htim] + delay;
    queue->push({function_time, function});
}

void RESET_TIM(TIM_HandleTypeDef *htim){
    if(htim->Instance == TIM3){
        htim3_time = 0;
    }
    
    if(htim->Instance == TIM14){
        htim14_time = 0;
        htim14_delta_last = 0;
    }
}