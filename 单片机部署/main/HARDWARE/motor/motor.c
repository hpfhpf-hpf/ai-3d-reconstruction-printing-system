#include "motor.h"


unsigned char seq[8][4] = {
    {1, 0, 0, 0}, {1, 1, 0, 0}, {0, 1, 0, 0}, {0, 1, 1, 0},
    {0, 0, 1, 0}, {0, 0, 1, 1}, {0, 0, 0, 1}, {1, 0, 0, 1}
};

unsigned char current_step = 0;
int32_t current_angle = 0;


void MOTOR_Init(void) {
    CKCU_PeripClockConfig_TypeDef CKCUClock = {{ 0 }};
    CKCUClock.Bit.PB    = 1;
    CKCU_PeripClockConfig(CKCUClock, ENABLE);
    GPIO_ClearOutBits(MOTOR_PORT, MOTOR_PINS);         // 初始低电平
    GPIO_DirectionConfig(MOTOR_PORT, MOTOR_PINS, GPIO_DIR_OUT);     // 输入输出方向 @arg GPIO_DIR_IN  @arg GPIO_DIR_OUT
    GPIO_PullResistorConfig(MOTOR_PORT, MOTOR_PINS, GPIO_PR_DISABLE);  //上拉下拉电阻 @arg GPIO_PR_UP @arg GPIO_PR_DOWN @arg GPIO_PR_DISABLE
    GPIO_DriveConfig(MOTOR_PORT, MOTOR_PINS, GPIO_DV_8MA);         //输出电流大小 4,8,12,16
	
}

void reset_motor(){
		int b = current_angle/9;  // 归零需要后退的步数
		int g = (3600-current_angle)/9;  // 归零需要前进的步数
		int8_t direction = (g > b) ? -1 : 1;
		step_motor(direction * (g > b ? b:g));
};

void step_motor(int step_num) {
    int8_t direction = (step_num > 0) ? 1 : -1;
    int step = abs(step_num);
		unsigned char *current_phase;
    int i = 0;
    for (; i < step; i++) {
        // 步进电机相位更新（0-7循环）
        current_step = (current_step + direction + 8) % 8;
        // 角度更新（确保非负且360°循环）
        current_angle += 9 * direction;
        current_angle = (current_angle + 3600) % 3600; 
        // 驱动电机相位
        current_phase = seq[current_step];
        GPIO_WriteOutBits(MOTOR_PORT, MOTOR_PIN_IN1, current_phase[0]);
        GPIO_WriteOutBits(MOTOR_PORT, MOTOR_PIN_IN2, current_phase[1]);
        GPIO_WriteOutBits(MOTOR_PORT, MOTOR_PIN_IN3, current_phase[2]);
        GPIO_WriteOutBits(MOTOR_PORT, MOTOR_PIN_IN4, current_phase[3]);
        
        delay_ms(2);
    }
}