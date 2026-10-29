#ifndef _BSP_KEY_H_
#define _BSP_KEY_H_

// 引入STM32F1标准库头文件（替换HT32头文件）
#include "stm32f10x.h"

// 按键硬件参数定义（保持原引脚PB0，适配STM32F1命名规则）
#define KEY_PORT          GPIOB                   // 按键端口：GPIOB
#define KEY_PIN           GPIO_Pin_0              // 按键引脚：PB0
#define KEY_RCC_CLK       RCC_APB2Periph_GPIOB    // 按键端口时钟：GPIOB时钟
#define KEY_EXTI_PORT_SRC GPIO_PortSourceGPIOB    // EXTI端口源：GPIOB
#define KEY_EXTI_PIN_SRC  GPIO_PinSource0         // EXTI引脚源：PB0
#define KEY_EXTI_LINE     EXTI_Line0              // EXTI中断线：Line0
#define KEY_EXTI_IRQn     EXTI0_IRQn              // 按键中断通道：EXTI0_IRQn

// 按键初始化函数声明
void Key_Init(void);

#endif
