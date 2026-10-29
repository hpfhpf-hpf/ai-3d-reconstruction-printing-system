#include "bs_exti.h"
#include "bsp_led.h"
#include "bsp_systick.h"

void NVIC_Config(void){//设置优先级
	NVIC_InitTypeDef NVIC_InitStruct;
	NVIC_PriorityGroupConfig(NVIC_PriorityGroup_1);
	NVIC_InitStruct.NVIC_IRQChannel = EXTI2_IRQn;
	NVIC_InitStruct.NVIC_IRQChannelPreemptionPriority = 1;
	NVIC_InitStruct.NVIC_IRQChannelSubPriority = 2;
	NVIC_InitStruct.NVIC_IRQChannelCmd = ENABLE;
	NVIC_Init(&NVIC_InitStruct);

}
void EXIT_Key_Config(void){//外部中断和按钮的设置
	// 实验一
	NVIC_InitTypeDef NVIC_InitStructure;
	EXTI_InitTypeDef EXTI_InitStruct;
	
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_AFIO, ENABLE);

	GPIO_EXTILineConfig(GPIO_PortSourceGPIOE, GPIO_PinSource2); //选择线路
		GPIO_EXTILineConfig(GPIO_PortSourceGPIOE,GPIO_PinSource5);
	
	
	EXTI_InitStruct.EXTI_Line = EXTI_Line2;
	EXTI_InitStruct.EXTI_Mode = EXTI_Mode_Interrupt;
	EXTI_InitStruct.EXTI_Trigger = EXTI_Trigger_Rising; // 上升沿
	EXTI_InitStruct.EXTI_LineCmd = ENABLE;
	EXTI_Init(&EXTI_InitStruct);
	
	// 第二题
	EXTI_InitStruct.EXTI_Line = EXTI_Line5;
	EXTI_InitStruct.EXTI_Mode = EXTI_Mode_Interrupt;
	EXTI_InitStruct.EXTI_Trigger = EXTI_Trigger_Falling;//下降沿
	EXTI_InitStruct.EXTI_LineCmd = ENABLE;
	EXTI_Init(&EXTI_InitStruct);
	
	//优先级设置
	NVIC_InitStructure.NVIC_IRQChannel =EXTI9_5_IRQn;
    NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority = 2;
    NVIC_InitStructure.NVIC_IRQChannelSubPriority= 1;
    NVIC_InitStructure.NVIC_IRQChannelCmd =ENABLE;
    NVIC_Init(&NVIC_InitStructure);
	}

	
void EXTI2_IRQHandler(void){ // 修改为 EXTI Line 2 对应的中断处理函数
    if(EXTI_GetITStatus(EXTI_Line2) != RESET){
        sysTick_delay_ms(100);
        if(EXTI_GetITStatus(EXTI_Line2) != RESET){
            for(int i = 0; i < 3; i++){
                LED_flash(1);
            }
            EXTI_ClearITPendingBit(EXTI_Line2);
        }
    }
}

void EXTI9_5_IRQHandler(void){
	if(EXTI_GetITStatus(EXTI_Line5) != RESET){
        sysTick_delay_ms(100);
        if(EXTI_GetITStatus(EXTI_Line5) != RESET){
						LED_TOGGLE(2);
            EXTI_ClearITPendingBit(EXTI_Line5);
        }
    }
}
