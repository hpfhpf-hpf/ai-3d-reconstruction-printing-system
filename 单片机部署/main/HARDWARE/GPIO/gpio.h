#ifndef __GPIO__H
#define __GPIO__H
#include "ht32f5xxxx_01.h"

#define LASER_PORT HT_GPIOC
#define LASER_PIN GPIO_PIN_9

#define FUNC_PORT1 HT_GPIOD
#define FUNC_PIN1 GPIO_PIN_1
#define FUNC_PORT2 HT_GPIOD
#define FUNC_PIN2 GPIO_PIN_2


void Laser_Init(void);
void Laser_Open(u8 state);
void Voice_Init(void);
u8 Voice_Scan(void);
#endif
