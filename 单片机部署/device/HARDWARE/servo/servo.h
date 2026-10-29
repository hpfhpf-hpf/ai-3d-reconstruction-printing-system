#ifndef __BSP_SERVO_H
#define __BSP_SERVO_H

#include "stm32f10x.h"

// 舵机引脚和定时器配置宏，可根据需要修改
#define SERVO_TIM                  TIM2
#define SERVO_TIM_CLK              RCC_APB1Periph_TIM2
#define SERVO_TIM_APBxClock_Func   RCC_APB1PeriphClockCmd

#define SERVO_GPIO_PORT            GPIOA
#define SERVO_GPIO_PIN             GPIO_Pin_0
#define SERVO_GPIO_CLK             RCC_APB2Periph_GPIOA
#define SERVO_GPIO_APBxClock_Func  RCC_APB2PeriphClockCmd

// 舵机PWM通道配置（修改部分）
#define SERVO_TIM_OCInit           TIM_OC1Init
#define SERVO_TIM_SetCompare       TIM_SetCompare1
#define SERVO_TIM_PERIOD_US    20000   // PWM周期：20ms（20000微秒）
#define SERVO_MIN_PULSE_US     500     // 最小脉冲：0.5ms（对应0度）
#define SERVO_MAX_PULSE_US     2500    // 最大脉冲：2.5ms（对应180度）
#define SERVO_MIN_ANGLE        0       // 最小角度
#define SERVO_MAX_ANGLE        180     // 最大角度


// 舵机控制宏定义
#define SERVO_OPEN(state)          ((state == 1) ? Servo_Run(0) : Servo_Run(100))

// 函数声明
void PWM_Init(void);
void Servo_Run(uint16_t angle);

#endif /* __BSP_SERVO_H */