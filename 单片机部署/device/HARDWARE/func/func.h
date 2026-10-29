
#ifndef __FUNC__H
#define __FUNC__H
#include "stm32f10x.h"  // 根据实际使用的STM32系列修改

// 按键硬件参数定义（保持原引脚PB0，适配STM32F1命名规则）
#define KEY_PORT          GPIOB                   // 按键端口：GPIOB
#define KEY_PIN           GPIO_Pin_0              // 按键引脚：PB0
#define KEY_RCC_CLK       RCC_APB2Periph_GPIOB    // 按键端口时钟：GPIOB时钟
#define KEY_EXTI_PORT_SRC GPIO_PortSourceGPIOB    // EXTI端口源：GPIOB
#define KEY_EXTI_PIN_SRC  GPIO_PinSource0         // EXTI引脚源：PB0
#define KEY_EXTI_LINE     EXTI_Line0              // EXTI中断线：Line0
#define KEY_EXTI_IRQn     EXTI0_IRQn              // 按键中断通道：EXTI0_IRQn

#define LASER_PORT GPIOA
#define LASER_PIN GPIO_Pin_8
#define LASER_PORT_CLK    RCC_APB2Periph_GPIOA  // 激光GPIO组时钟

#define FUNC_PORT1 GPIOB
#define FUNC_PIN1 GPIO_Pin_10
#define FUNC_PORT1_CLK    RCC_APB2Periph_GPIOB  // 引脚1GPIO组时钟


#define FUNC_PORT2 GPIOB
#define FUNC_PIN2 GPIO_Pin_11
#define FUNC_PORT2_CLK    RCC_APB2Periph_GPIOB  // 引脚2GPIO组时钟

// 按键初始化函数声明
void Key_Init(void);
void Laser_Init(void);
void Laser_Open(u8 state);
void Voice_Init(void);
u8 Voice_Scan(void);
#endif
