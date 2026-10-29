#include "stm32f10x.h"
#include "motor.h"
#include "bsp_usart.h"
#include "servo.h"
#include "func.h"
#include <string.h>  // 用于 strstr
#include <stdlib.h>  // 新增：包含atoi函数声明

// 设置C口的pin1为激光输出
extern u8 USART_RX_BUF[USART_REC_LEN];
extern u8 flag;
extern u16 USART_RX_STA;
extern int32_t current_angle;

void hand(void) {
    if(flag != 1) {
        return;
    }

    // 将u8*转换为const char*以匹配strstr的参数类型
    if(strstr((const char*)USART_RX_BUF, "door") != NULL) {
        char* door_state = strstr((const char*)USART_RX_BUF, "door:") + 5;
        if(door_state != NULL) {
            int door_open = atoi(door_state);
            SERVO_OPEN(door_open);
            printf("door:%d\r\n", door_open);
        }
    }
    
    if(strstr((const char*)USART_RX_BUF, "motor") != NULL) {
        char* motor_step = strstr((const char*)USART_RX_BUF, "motor:") + 6;
        if(motor_step != NULL) {
            int step = atoi(motor_step);
            if(step == 0)
                reset_motor();
            else
                step_motor(step);
            printf("angle:%.1f\r\n", (float)current_angle / 10.0f);
        }
    }

    if(strstr((const char*)USART_RX_BUF, "laser") != NULL) {
        char* laser_state = strstr((const char*)USART_RX_BUF, "laser:") + 6;
        if(laser_state != NULL) {
            int laser = atoi(laser_state);
            Laser_Open(laser);
            printf("laser:%d\r\n", laser);
        }
    }
    RXBUFClear();
}


int main(void)
{		
		SystemInit();
	  SysTick_Init(SystemCoreClock / 1000000);
    Laser_Init();
    MOTOR_Init();
    Voice_Init();
    PWM_Init();
    Key_Init();
    USART1_Configuration();//串口初始化
    Usart_SendStr(USART1, (char *)"------STM32 OK-------\r\n");
    while(1)
    {
        hand();
				delay_ms(5);
    }	
}

// 外部中断0服务函数（STM32F1中EXTI0的中断服务函数名固定为EXTI0_IRQHandler）
void EXTI0_IRQHandler(void)
{
    // 检查是否是EXTI0线的中断请求，且为下降沿触发
    if(EXTI_GetITStatus(EXTI_Line0) != RESET)
    {
        // 00,01 门开关 10 开始扫描 11 发送文件
        u8 state = Voice_Scan();
        switch(state)
        {
            case 0:
            case 1:
                SERVO_OPEN(state);
                printf("door:%d\r\n", state);
                break;
            case 2:
                printf("scan:1\r\n");
                break;
            case 3:
                printf("send:1\r\n");
                break;
            default: // 异常处理
                printf("error:引脚错误%d\r\n", state);
        }
        delay_s(1);
        
        // 清除EXTI0线的中断标志位（必须操作，否则会重复触发中断）
        EXTI_ClearITPendingBit(EXTI_Line0);
    }
}
