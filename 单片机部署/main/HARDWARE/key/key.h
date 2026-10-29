#ifndef _KEY_H_
#define _KEY_H_

#include "ht32f5xxxx_ckcu.h"
#include "ht32f5xxxx_gpio.h"
#include "ht32f5xxxx_01.h"

#define KEY_PORT     		HT_GPIOB
#define KEY_PIN   			GPIO_PIN_0
#define KEY_PR          GPIO_PR_DOWN
#define KEY_FIFO_MODE   AFIO_FUN_GPIO

void Key_Init(void);

#endif


