#include "ht32.h"
#include "ht32_board.h"
#include "motor.h"
#include "delay.h"
#include "key.h"
#include "usart.h"
#include "servo.h"
#include "gpio.h"
#include <string.h>  // 用于 strstr

extern u8 USART_RX_BUF[USART_REC_LEN];
extern u8 flag;
extern u16 USART_RX_STA;
extern int32_t current_angle;

// 设置C口的pin1为激光输出

void hand(void) {

    if(flag!=1) {
        return;
    }

    if(strstr(USART_RX_BUF, "door") != NULL) {
        char* door_state = strstr(USART_RX_BUF, "door:")+5;
        if(door_state != NULL) {
            int door_open = atoi(door_state);
            SERVO_OPEN(door_open);
            printf("door:%d\r\n", door_open);
        }
    }
    if(strstr(USART_RX_BUF, "motor") != NULL) {
        char* motor_step = strstr(USART_RX_BUF, "motor:")+6;
        if(motor_step != NULL) {
            int step = atoi(motor_step);
            if(step==0)
                reset_motor();
            else
                step_motor(step);
            printf("angle:%.1f\r\n", (float)current_angle / 10.0f);
        }
    }

    if(strstr(USART_RX_BUF, "laser") != NULL) {
        char* laser_state = strstr(USART_RX_BUF, "laser:")+6;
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
    Laser_Init();
    MOTOR_Init();
    Voice_Init();
    PWM_Init();
    Key_Init();
    USART1_Configuration();//串口初始化
    Usart_SendStr(HT_USART1, (char *)"------HT32 OK-------\r\n");
    while(1)
    {
        hand();
				step_motor(1);
				delay_ms(2);
    }
}

void EXTI0_1_IRQHandler(void)
{

    if(EXTI_GetEdgeStatus(EXTI_CHANNEL_0, EXTI_EDGE_NEGATIVE)) {

        // 00,01 门开关 10 开始扫描 11 发送文件
        u8 state = Voice_Scan();
        switch(state) {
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
        EXTI_ClearEdgeFlag(EXTI_CHANNEL_0);

    }
}
