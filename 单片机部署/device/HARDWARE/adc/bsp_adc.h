#ifndef __BSP_ADC_H
#define __BSP_ADC_H

#include "stm32f10x.h"

/* ADC通道定义 */
#define ADC_CHANNEL_GPIO_PORT    GPIOA
#define ADC_CHANNEL_GPIO_PIN     GPIO_Pin_1
#define ADC_CHANNEL_GPIO_CLK     RCC_APB2Periph_GPIOA

#define ADCx                     ADC1
#define ADCx_CLK                 RCC_APB2Periph_ADC1

/* ADC采样时间定义 */
#define ADC_SAMPLE_TIME          ADC_SampleTime_55Cycles5
#define   ADC_CHANNEL            ADC_Channel_1	// ADC 通道宏定义
/* 函数声明 */
void ADC1_Init(void);
uint16_t ADC_GetVoltage(void);
float ADC_GetMMP(void);
#endif /* __BSP_ADC_H */
    