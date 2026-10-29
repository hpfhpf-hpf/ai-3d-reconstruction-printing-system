// 在bsp_systick.h中声明
#ifndef __BSP_SYSTICK_H
#define __BSP_SYSTICK_H
#include "stm32f10x.h"  // 根据实际使用的STM32系列修改

/**
 * @brief  初始化延时函数
 * @param  SYSCLK: 系统时钟频率，单位MHz
 * @retval 无
 */
void SysTick_Init(uint8_t SYSCLK);

/**
 * @brief  毫秒级延时
 * @param  ms: 延时毫秒数，范围0~65535
 * @retval 无
 */
void delay_ms(uint16_t ms);

/**
 * @brief  微秒级延时
 * @param  us: 延时微秒数，范围0~65535
 * @retval 无
 */
void delay_us(uint32_t us);
void delay_s(uint8_t s);
#endif /* __DELAY_H */
