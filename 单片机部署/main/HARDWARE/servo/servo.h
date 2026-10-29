#ifndef _SERVO_H_
#define _SERVO_H_
#include "ht32f5xxxx_bftm.h"

#define SERVO_PORT    HT_GPIOC
#define SERVO_PIN 		GPIO_PIN_8
#define SERVO_GPTM    HT_GPTM0
#define SERVO_CH			TM_CH_2
#define TRUE 					1
#define FALSE 				0
#define SERVO_OPEN(state)	((state==1) ? Servo_Run(135):\
																				Servo_Run(0))
void PWM_Init(void);
void Servo_Run(uint16_t angle);
#endif
