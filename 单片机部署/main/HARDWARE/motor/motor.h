#ifndef __MOTOR_H__
#define __MOTOR_H__
#include "ht32.h"
#include "ht32f5xxxx_bftm.h"
#include "delay.h"

#define TRUE 1
#define FALSE 0

#define MOTOR_PORT HT_GPIOB
#define MOTOR_PIN_IN1 GPIO_PIN_6  //ÂÌ1
#define MOTOR_PIN_IN2 GPIO_PIN_5  //»Æ2
#define MOTOR_PIN_IN3 GPIO_PIN_4  //³È3
#define MOTOR_PIN_IN4 GPIO_PIN_3  //ºì4
#define MOTOR_PINS (MOTOR_PIN_IN1|MOTOR_PIN_IN2|MOTOR_PIN_IN3|MOTOR_PIN_IN4)


void MOTOR_Init(void);
void step_motor(int go);

#endif
