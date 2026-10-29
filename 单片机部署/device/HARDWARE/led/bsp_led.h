#ifndef __BSP_LED_H
#define __BSP_LED_H
#include "stm32f10x.h"
#define LED_D3_GPIO_PIN              GPIO_Pin_8
#define LED_D3_GPIO_PORT             GPIOB
#define LED_D3_GPIO_CLK              RCC_APB2Periph_GPIOB

#define LED_D1_GPIO_PIN              GPIO_Pin_6
#define LED_D1_GPIO_PORT             GPIOG
#define LED_D1_GPIO_CLK              RCC_APB2Periph_GPIOG

#define LED_D2_GPIO_PIN              GPIO_Pin_8
#define LED_D2_GPIO_PORT             GPIOA
#define LED_D2_GPIO_CLK              RCC_APB2Periph_GPIOA

#define LED_D4_GPIO_PIN              GPIO_Pin_9
#define LED_D4_GPIO_PORT             GPIOB
#define LED_D4_GPIO_CLK              RCC_APB2Periph_GPIOB

#define    ON        1
#define    OFF       0

// \  C语言里面叫续行符，后面不能有任何的东西

#define   LED_D3(a)   if(a) \
	                       GPIO_ResetBits(LED_D3_GPIO_PORT, LED_D3_GPIO_PIN); \
                     else  GPIO_SetBits(LED_D3_GPIO_PORT, LED_D3_GPIO_PIN);

#define   LED_D1(a)   if(a) \
	                       GPIO_ResetBits(LED_D1_GPIO_PORT, LED_D1_GPIO_PIN); \
                     else  GPIO_SetBits(LED_D1_GPIO_PORT, LED_D1_GPIO_PIN);

#define   LED_D2(a)   if(a) \
	                       GPIO_ResetBits(LED_D2_GPIO_PORT, LED_D2_GPIO_PIN); \
                     else  GPIO_SetBits(LED_D2_GPIO_PORT, LED_D2_GPIO_PIN);

#define   LED_D4(a)   if(a) \
	                       GPIO_ResetBits(LED_D4_GPIO_PORT, LED_D4_GPIO_PIN); \
                     else  GPIO_SetBits(LED_D4_GPIO_PORT, LED_D4_GPIO_PIN);

void LED_Init(void);
void LED_flash(unsigned int i);
void Led_Start(void);
void Led_End(void);
void LED_TOGGLE(unsigned int i);
u8 LED_Step(unsigned int i, unsigned int j);
#endif /* __BSP_LED_H */

