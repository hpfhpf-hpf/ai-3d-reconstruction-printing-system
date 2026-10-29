#ifndef __MOTOR_H__
#define __MOTOR_H__

#include "stm32f10x.h"
#include "bsp_systick.h"
#include <stdlib.h>  // 新增：包含atoi函数声明

#define TRUE 1
#define FALSE 0

#define MOTOR_PORT GPIOB
#define MOTOR_PIN_IN1 GPIO_Pin_12  //绿1
#define MOTOR_PIN_IN2 GPIO_Pin_13  //黄2
#define MOTOR_PIN_IN3 GPIO_Pin_14  //橙3
#define MOTOR_PIN_IN4 GPIO_Pin_15  //红4
#define MOTOR_PINS (MOTOR_PIN_IN1|MOTOR_PIN_IN2|MOTOR_PIN_IN3|MOTOR_PIN_IN4)
// 2. 电机端口时钟（STM32F1 GPIO时钟使能需对应APB2总线）
#define MOTOR_RCC_CLK     RCC_APB2Periph_GPIOB    // 电机端口时钟：GPIOB时钟


void MOTOR_Init(void);
void step_motor(int go);
void reset_motor(void);
#endif
