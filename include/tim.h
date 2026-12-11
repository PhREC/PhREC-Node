#include <Arduino.h>

extern TIM_HandleTypeDef htim3;
extern TIM_HandleTypeDef htim14;

#ifdef __cplusplus
extern "C" {
#endif

void MX_TIM_Init(void);
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim);
void DELAY_Call_us(uint32_t delay_us, void* function);


#ifdef __cplusplus
}
#endif