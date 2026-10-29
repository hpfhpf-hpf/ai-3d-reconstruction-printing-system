#include "func.h"
#include "bsp_systick.h"  // 需确保delay.h中有delay_ms()函数（若没有需自行实现）
#include "bsp_key.h"

/**
 * 激光模块初始化（适配早期STM32F1标准库，无GPIO_PuPd）
 * 输出模式默认无上下拉，无需额外配置
 */
void Laser_Init(void) {
    GPIO_InitTypeDef GPIO_InitStruct;

    // 1. 使能激光GPIO组时钟
    RCC_APB2PeriphClockCmd(LASER_PORT_CLK, ENABLE);

    // 2. 配置激光引脚：推挽输出（默认无上下拉，对应原合泰GPIO_PR_DISABLE）
    GPIO_InitStruct.GPIO_Pin = LASER_PIN;
    GPIO_InitStruct.GPIO_Mode = GPIO_Mode_Out_PP;    // 推挽输出模式（早期F1无上下拉配置）
    GPIO_InitStruct.GPIO_Speed = GPIO_Speed_50MHz;   // 输出速度50MHz
    GPIO_Init(LASER_PORT, &GPIO_InitStruct);

    GPIO_SetBits(LASER_PORT, LASER_PIN);
}

/**
 * 声音检测模块初始化（适配早期STM32F1标准库，无GPIO_PuPd）
 * 输入模式用专门的浮空/上拉/下拉模式，无需额外配置
 */
void Voice_Init(void) {
    GPIO_InitTypeDef GPIO_InitStruct;

    // 1. 使能两个声音检测GPIO组时钟
    RCC_APB2PeriphClockCmd(FUNC_PORT1_CLK | FUNC_PORT2_CLK, ENABLE);

    // -------------------------- 配置声音检测引脚1（浮空输入，无上下拉） --------------------------
    GPIO_InitStruct.GPIO_Pin = FUNC_PIN1;
    GPIO_InitStruct.GPIO_Mode = GPIO_Mode_IN_FLOATING;    // 早期F1用GPIO_Mode_IN_FLOATING表示浮空输入（无上下拉，对应原合泰GPIO_PR_DISABLE）
    GPIO_Init(FUNC_PORT1, &GPIO_InitStruct);    // 无GPIO_PuPd成员，删除相关配置

    // -------------------------- 配置声音检测引脚2（浮空输入，无上下拉） --------------------------
    GPIO_InitStruct.GPIO_Pin = FUNC_PIN2;
    GPIO_InitStruct.GPIO_Mode = GPIO_Mode_IN_FLOATING;  // 浮空输入（无上下拉）
    GPIO_Init(FUNC_PORT2, &GPIO_InitStruct);

}
/**
 * @brief  控制激光开关（对应原合泰Laser_Open）
 * @param  state：1=打开（输出高电平），0=关闭（输出低电平）
 * @retval 无
 */
void Laser_Open(u8 state) {
    if (state) {
        GPIO_SetBits(LASER_PORT, LASER_PIN);    // 输出高电平（打开激光）
    } else {
        GPIO_ResetBits(LASER_PORT, LASER_PIN);  // 输出低电平（关闭激光）
    }
}
/**
 * @brief  声音检测扫描（对应原合泰Voice_Scan）
 * @note   连续读取10次取多数表决，避免误触发
 * @param  无
 * @retval 2位状态值：bit1=引脚2状态，bit0=引脚1状态（1=高电平，0=低电平）
 */
u8 Voice_Scan(void) {
    u8 pin1State = 0, pin2State = 0;
    uint8_t i = 0;

    // 连续读取10次，累加电平值（高电平=1，低电平=0）
    for (; i < 10; i++) {
        // 读取引脚1输入电平（原合泰GPIO_ReadInBit）
        pin1State += GPIO_ReadInputDataBit(FUNC_PORT1, FUNC_PIN1);
        // 读取引脚2输入电平
        pin2State += GPIO_ReadInputDataBit(FUNC_PORT2, FUNC_PIN2);
        delay_ms(10);  // 延时10ms，防抖（原合泰delay_ms）
    }

    // 多数表决：10次中≥5次高电平则判定为高电平
    pin1State = (pin1State >= 5) ? 1 : 0;
    pin2State = (pin2State >= 5) ? 1 : 0;
    // 组合状态：bit1=引脚2，bit0=引脚1（与原代码返回值格式一致）
    return (pin2State << 1) | pin1State;
}