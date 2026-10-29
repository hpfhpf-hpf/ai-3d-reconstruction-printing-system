#include "servo.h"
#include "delay.h"


int32_t compare = 196;
void PWM_Init(void)
{

    TM_TimeBaseInitTypeDef TimeBaseIniture;   //结构体
    TM_OutputInitTypeDef   OutIniture;

    CKCU_PeripClockConfig_TypeDef CKCUClock = {{0}};
    CKCUClock.Bit.PC        = 1;       //GPIOC时钟打开
    CKCUClock.Bit.AFIO       = 1;       //复用时钟
    CKCUClock.Bit.GPTM0      = 1;
    CKCU_PeripClockConfig(CKCUClock, ENABLE);      //时钟使能
    AFIO_GPxConfig(GPIO_PC, SERVO_PIN, AFIO_MODE_4); //开启复用功能
    GPIO_DirectionConfig(SERVO_PORT, SERVO_PIN, GPIO_DIR_OUT);
    TM_ClearFlag(SERVO_GPTM, TM_FLAG_UEV);  //清除更新中断标志
    TM_OutputStructInit(&OutIniture);    //填写每个变量的默认值

    //定时器时基以及计数方式初始化

    TimeBaseIniture.CounterMode = TM_CNT_MODE_UP;            //边沿对齐向上模式
    TimeBaseIniture.CounterReload = 200-1;                       //计数重装载计数器
    TimeBaseIniture.Prescaler = 4800 -1;                           //预分频系数
    TimeBaseIniture.PSCReloadTime=TM_PSC_RLD_IMMEDIATE;    //立即重装载
    TM_TimeBaseInit(SERVO_GPTM, &TimeBaseIniture);


    //  2通道输出 PC8
    OutIniture.Channel=SERVO_CH;
    OutIniture.Control=TM_CHCTL_ENABLE;         //GPTM通道使能
    OutIniture.OutputMode=TM_OM_PWM1;          //GPTM 通道 PWM1输出模式  PWM2模式翻转
    OutIniture.Polarity=TM_CHP_INVERTED;    //GPTM 通道极性是低电平或下降沿
    //OutIniture.Compare=200;                      // 这个是配置占空比的
    TM_OutputModeConfig(SERVO_GPTM, SERVO_CH, TM_OM_PWM1);
    TM_OutputInit(SERVO_GPTM, &OutIniture);


    TM_Cmd(SERVO_GPTM, ENABLE); //使能计数
    Servo_Run(0);
}

void Servo_Run(uint16_t angle)
{
    switch(angle)
    {
		case 180 :TM_SetCaptureCompare(SERVO_GPTM,SERVO_CH,175); break;//对应180度
		case 135 :TM_SetCaptureCompare(SERVO_GPTM,SERVO_CH,180); break;//对应135度
		case 90  :TM_SetCaptureCompare(SERVO_GPTM,SERVO_CH,185); break;//对应90度
		case 45  :TM_SetCaptureCompare(SERVO_GPTM,SERVO_CH,190); break;//对应45度
		case 0   :TM_SetCaptureCompare(SERVO_GPTM,SERVO_CH,195); break;//对应0度
    }
}