#include "bsp_led.h"
#include "bsp_systick.h"
void LED_Init(void)
{
	GPIO_InitTypeDef  GPIO_InitStruct;
	
	RCC_APB2PeriphClockCmd(LED_D1_GPIO_CLK, ENABLE);
	RCC_APB2PeriphClockCmd(LED_D2_GPIO_CLK, ENABLE);
	RCC_APB2PeriphClockCmd(LED_D4_GPIO_CLK, ENABLE);
	
	GPIO_InitStruct.GPIO_Pin = LED_D3_GPIO_PIN | LED_D4_GPIO_PIN;
	
	GPIO_InitStruct.GPIO_Mode = GPIO_Mode_Out_PP;
	
	GPIO_InitStruct.GPIO_Speed = GPIO_Speed_50MHz;
	
	GPIO_Init(LED_D3_GPIO_PORT, &GPIO_InitStruct);	
	
	
	GPIO_InitStruct.GPIO_Pin = LED_D1_GPIO_PIN ;
		
	GPIO_Init(LED_D1_GPIO_PORT, &GPIO_InitStruct);
	
	
	GPIO_InitStruct.GPIO_Pin = LED_D2_GPIO_PIN ;
		
	GPIO_Init(LED_D2_GPIO_PORT, &GPIO_InitStruct);
	
	Led_End();
}
void Led_End(void){
	LED_D1(OFF);
	LED_D2(OFF);
	LED_D3(OFF);
	LED_D4(OFF);

}
void Led_Start(void){
	LED_D1(ON);
	LED_D2(ON);
	LED_D3(ON);
	LED_D4(ON);
}

void LED_TOGGLE(unsigned int i) {
	switch(i){
		case 1:LED_D1_GPIO_PORT->ODR ^= LED_D1_GPIO_PIN;break;
		case 2:LED_D2_GPIO_PORT->ODR ^= LED_D2_GPIO_PIN;break;
		case 3:LED_D3_GPIO_PORT->ODR ^= LED_D3_GPIO_PIN;break;
		case 4:LED_D4_GPIO_PORT->ODR ^= LED_D4_GPIO_PIN;break;
		
		case 5:LED_D1_GPIO_PORT->ODR ^= LED_D1_GPIO_PIN;LED_D2_GPIO_PORT->ODR ^= LED_D4_GPIO_PIN;break;
		case 6:LED_D2_GPIO_PORT->ODR ^= LED_D2_GPIO_PIN;LED_D3_GPIO_PORT->ODR ^= LED_D4_GPIO_PIN;break;
		case 7:LED_D3_GPIO_PORT->ODR ^= LED_D3_GPIO_PIN;LED_D4_GPIO_PORT->ODR ^= LED_D4_GPIO_PIN;break;
		case 8:LED_D1_GPIO_PORT->ODR ^= LED_D1_GPIO_PIN;LED_D3_GPIO_PORT->ODR ^= LED_D3_GPIO_PIN;LED_D4_GPIO_PORT->ODR ^= LED_D4_GPIO_PIN;break;
		
		case 10:LED_D1_GPIO_PORT->ODR ^= LED_D1_GPIO_PIN;LED_D3_GPIO_PORT->ODR ^= LED_D3_GPIO_PIN;break;
	}
}

void LED_flash(unsigned int i){
	switch(i){
		case 1:LED_D1(ON);delay_ms(1000);LED_D1(OFF);delay_ms(1000);break;
		case 2:LED_D2(ON);delay_ms(1000);LED_D2(OFF);delay_ms(1000);break;
		case 3:LED_D3(ON);delay_ms(1000);LED_D3(OFF);delay_ms(1000);break;
		case 4:LED_D4(ON);delay_ms(1000);LED_D4(OFF);delay_ms(1000);break;
	}
}

u8 LED_Step(unsigned int current_step, unsigned int finish_step){
	if(current_step == finish_step){
		Led_End();
		return current_step;
	}else{
		LED_TOGGLE(current_step);
		return current_step-1;
	}
}