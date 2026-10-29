#include "led.h"
 
static void LED_CKCU_Config()  //配置时钟
{
	CKCU_PeripClockConfig_TypeDef CCLOCK = {{0}};//不开启外设时钟相应功能无法使用
		HT_GPIO_TypeDef* GPIOgroup; 
	CCLOCK.Bit.PC    = 1;//开启PC时钟
	CCLOCK.Bit.AFIO  = 1;//开启复用功能时钟
	CKCU_PeripClockConfig(CCLOCK, ENABLE);//使能时钟
	

	GPIOgroup = HT_GPIOC;  
	
	AFIO_GPxConfig(LED_GPIO_GROUP, LED1_PIN|LED2_PIN, LED_AFIO_MODE); //配置GPIO模式：AFIO_MODE_DEFAULT 默认，AFIO_MODE_1~15模式1~15
  GPIO_DirectionConfig(GPIOgroup,LED1_PIN|LED2_PIN, GPIO_DIR_OUT); //配置GPIO引脚的方向：GPIO_DIR_OUT输出orGPIO_DIR_IN输入                                                                              */
	GPIO_PullResistorConfig(GPIOgroup,LED1_PIN|LED2_PIN, GPIO_PR_DISABLE);//配置指定GPIO引脚的上下拉电阻。GPIO_PR_UP 带内部上拉电阻的引脚GPIO_PR_DOWN 带内部上拉电阻的引脚 GPIO_PR_DISABLE 没有拉电阻的引脚。 
	GPIO_DriveConfig(GPIOgroup,LED1_PIN|LED2_PIN, GPIO_DV_8MA);    //选择指定GPIO引脚的驱动电流，可选GPIO_DV_4/8/12/16MA 

}
 
void LED_Init() //led初始化函数
{
	LED_CKCU_Config();
}


