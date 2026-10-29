#ifndef _LED_H
#define _LED_H
 
#include "ht32f5xxxx_01.h"
 
#define LED_GPIO_GROUP             (GPIO_PC)
#define LED1_PIN                   (GPIO_PIN_14)
#define LED2_PIN                   (GPIO_PIN_15)
#define LED_AFIO_MODE              (AFIO_FUN_GPIO)	
void LED_Init(void);

#endif

