#include "tim.h"


void MX_TIM_Init(void)
{
    TIM_ClockConfigTypeDef sClockSourceConfig = {0};

    htim3.Instance = TIM3;
    htim3.Init.Prescaler = 4800 - 1;          // 48 MHz / 4800 = 10 kHz tick
    htim3.Init.CounterMode = TIM_COUNTERMODE_UP;
    htim3.Init.Period = 10000 - 1;            // 10 kHz / 10000 = 1 Hz (1000 ms)
    htim3.Init.ClockDivision = TIM_CLOCKDIVISION_DIV1;
    htim3.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;
    HAL_TIM_Base_Init(&htim3);

    sClockSourceConfig.ClockSource = TIM_CLOCKSOURCE_INTERNAL;
    HAL_TIM_ConfigClockSource(&htim3, &sClockSourceConfig);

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

void MX_TIM3_Init(void)
{
  }

void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim){

}

void DELAY_Call_us(uint32_t delay_us, void* function){

}