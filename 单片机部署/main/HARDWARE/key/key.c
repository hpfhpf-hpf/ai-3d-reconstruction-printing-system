#include "key.h"
#include "delay.h"

void Key_Init(void)
{
	EXTI_InitTypeDef EXTI_InitStruct;	
	CKCU_PeripClockConfig_TypeDef CKCUClock= {{0}};
	CKCUClock.Bit.PB = 1;  //开启GPIOB时钟
	CKCUClock.Bit.AFIO = 1; 
	CKCUClock.Bit.EXTI = 1;  //开启中断时钟
	CKCU_PeripClockConfig(CKCUClock, ENABLE);
	
	GPIO_InputConfig(KEY_PORT, KEY_PIN, ENABLE);
  GPIO_PullResistorConfig(KEY_PORT, KEY_PIN, KEY_PR);
	
	//GPIOB_0 中断配置
	AFIO_GPxConfig(GPIO_PB, AFIO_PIN_0, KEY_FIFO_MODE);
  AFIO_EXTISourceConfig(AFIO_EXTI_CH_0, AFIO_ESS_PB);//中断来源选择PB3
	EXTI_InitStruct.EXTI_Channel=EXTI_CHANNEL_0;
	EXTI_InitStruct.EXTI_Debounce=EXTI_DEBOUNCE_ENABLE;//决定是否去抖
	EXTI_InitStruct.EXTI_DebounceCnt = 65535;     
	EXTI_InitStruct.EXTI_IntType=EXTI_POSITIVE_EDGE;  //上升沿触发
	EXTI_Init(&EXTI_InitStruct);	
	NVIC_EnableIRQ(EXTI0_1_IRQn);//	
	EXTI_IntConfig(EXTI_CHANNEL_0, ENABLE);//检测中断源状态函数
}







