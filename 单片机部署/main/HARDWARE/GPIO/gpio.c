#include "gpio.h"

void Laser_Init(void)
{
    CKCU_PeripClockConfig_TypeDef CKCUClock = {{ 0 }};
    CKCUClock.Bit.PC    = 1;
    CKCU_PeripClockConfig(CKCUClock, ENABLE);

    GPIO_SetOutBits(LASER_PORT, LASER_PIN);          // 初始高电平
    GPIO_DirectionConfig(LASER_PORT, LASER_PIN, GPIO_DIR_OUT);     // 输入输出方向 @arg GPIO_DIR_IN  @arg GPIO_DIR_OUT
    GPIO_PullResistorConfig(LASER_PORT, LASER_PIN, GPIO_PR_DISABLE);  //上拉下拉电阻 @arg GPIO_PR_UP @arg GPIO_PR_DOWN @arg GPIO_PR_DISABLE
    GPIO_DriveConfig(LASER_PORT, LASER_PIN, GPIO_DV_16MA);         //输出电流大小 4,8,12,16
}

/**
 * @brief  控制激光开关（对应原合泰Laser_Open）
 * @param  state：1=打开（输出高电平），0=关闭（输出低电平）
 * @retval 无
 */
void Laser_Open(u8 state) {
    if (state) {
        GPIO_WriteOutBits(LASER_PORT, LASER_PIN);    // 输出高电平（打开激光）
    } else {
        GPIO_WriteOutBits(LASER_PORT, LASER_PIN);  // 输出低电平（关闭激光）
    }
}

void Voice_Init(void)
{
    CKCU_PeripClockConfig_TypeDef CKCUClock = {{ 0 }};
    CKCUClock.Bit.PC    = 1;
		CKCUClock.Bit.PD    = 1;
    CKCU_PeripClockConfig(CKCUClock, ENABLE);
		
    GPIO_DirectionConfig(FUNC_PORT1, FUNC_PIN1, GPIO_DIR_IN);     // 输入输出方向 @arg GPIO_DIR_IN  @arg GPIO_DIR_OUT
    GPIO_PullResistorConfig(FUNC_PORT1, FUNC_PIN1, GPIO_PR_DISABLE );  //上拉下拉电阻 @arg GPIO_PR_UP @arg GPIO_PR_DOWN @arg GPIO_PR_DISABLE
		GPIO_InputConfig(FUNC_PORT1, FUNC_PIN1, ENABLE);    //GPIO口变为输入模式，上拉电阻，默认电流。
		GPIO_WriteOutBits(FUNC_PORT1,FUNC_PIN1|FUNC_PIN2,RESET);
    GPIO_DirectionConfig(FUNC_PORT2, FUNC_PIN2, GPIO_DIR_IN);     // 输入输出方向 @arg GPIO_DIR_IN  @arg GPIO_DIR_OUT
    GPIO_PullResistorConfig(FUNC_PORT2, FUNC_PIN2, GPIO_PR_DISABLE );  //上拉下拉电阻 @arg GPIO_PR_UP @arg GPIO_PR_DOWN @arg GPIO_PR_DISABLE
		GPIO_InputConfig(FUNC_PORT2, FUNC_PIN2, ENABLE);    //GPIO口变为输入模式，上拉电阻，默认电流。
}
u8 Voice_Scan(void) {
    u8 pin1State = 0, pin2State = 0;
		uint8_t i = 0;
    for (; i < 10; i++) { // 连续读取 5 次
        pin1State += GPIO_ReadInBit(FUNC_PORT1, FUNC_PIN1);
        pin2State += GPIO_ReadInBit(FUNC_PORT2, FUNC_PIN2);
        delay_ms(10); // 适当延时
    }
    pin1State = (pin1State >= 5) ? 1 : 0; // 多数表决
    pin2State = (pin2State >= 5) ? 1 : 0;
		GPIO_WriteOutBits(FUNC_PORT1,FUNC_PIN1|FUNC_PIN2,RESET);
    return (pin2State << 1) | pin1State;
}