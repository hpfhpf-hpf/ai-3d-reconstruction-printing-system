#include "fire.h"
#include "buzzer.h"


void Init_Fire(void)
{
		CKCU_PeripClockConfig_TypeDef FIRELOCK ={{0}};
		FIRELOCK.Bit.PC = 1; //使用PC
		
		CKCU_PeripClockConfig(FIRELOCK,ENABLE); //使能时钟
		
		GPIO_DirectionConfig(HT_GPIO_PORT,HT_GPIO_FIRE_PIN,GPIO_DIR_IN); //配置PD1/2/3为输入模式	
		GPIO_PullResistorConfig(HT_GPIO_PORT,HT_GPIO_FIRE_PIN,GPIO_PR_DOWN); //下拉
		GPIO_InputConfig(HT_GPIO_PORT,HT_GPIO_FIRE_PIN,ENABLE);	
		
}





//火焰检测 
void Fire_Test(void)
{
	//火焰传感器1
	if(GPIO_Read_Stat1() == RESET)
	{
		//LED1_ON();
		//printf("has fire\n"); //测试提示
		Buzzer_Running();
		//delay_ms(1000);
	}
	else{
		
		//LED1_OFF();
		//printf("has no fire\n"); //测试提示
		//delay_ms(1000);
		Buzzer_OFF();
	}
	//火焰传感器2
	if(GPIO_Read_Stat2() == RESET)
	{
		//LED2_ON();
		//printf("has fire2\n");
		Buzzer_Running();
		//delay_ms(500);
	}
	else{
		
		//LED2_OFF();
		//printf("has no fire2\n"); //测试提示
		Buzzer_OFF();
		//delay_ms(1000);
	}
	//火焰传感器3
	
	if(GPIO_Read_Stat3() == RESET)
	{
		//LED2_ON();
		//printf("has fire3\n"); //测试提示
		Buzzer_Running();
		//delay_ms(500);
	}
	else{
		
		//LED2_OFF();
		//printf("has no fire3\n"); // 测试提示
		//delay_ms(1000);	
		Buzzer_OFF();
	}
	//火焰传感器4
	if(GPIO_Read_Stat4() == RESET)
	{
		//LED2_ON();
		//printf("has fire4\n"); //测试提示
		Buzzer_Running();
		//delay_ms(500);
	}
	else{
		
		//LED2_OFF();
		//printf("has no fire4\n"); //测试提示
		//delay_ms(1000);		
		Buzzer_OFF();
	}	
}



