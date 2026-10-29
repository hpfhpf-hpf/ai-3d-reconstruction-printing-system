#include "motor.h"

// -------------------------- 全局变量定义 --------------------------
// 步进电机8拍驱动序列（保持原序列，对应4相8拍模式）
unsigned char seq[8][4] = {
    {1, 0, 0, 0}, {1, 1, 0, 0}, {0, 1, 0, 0}, {0, 1, 1, 0},
    {0, 0, 1, 0}, {0, 0, 1, 1}, {0, 0, 0, 1}, {1, 0, 0, 1}
};
unsigned char current_step = 0;  // 当前驱动拍数（0~7循环）
int32_t current_angle = 0;       // 当前电机角度（0.1°单位，初始为0）

/**
 * 函数名：MOTOR_Init
 * 功能：初始化步进电机控制引脚（推挽输出）
 * 说明：使能GPIO时钟，配置引脚为推挽输出模式，初始电平拉低
 */
void MOTOR_Init(void) {
    GPIO_InitTypeDef GPIO_InitStructure;
    
    // 1. 使能电机端口时钟（STM32F1需先使能时钟才能操作GPIO）
    RCC_APB2PeriphClockCmd(MOTOR_RCC_CLK, ENABLE);
    
    // 2. 配置GPIO引脚参数（推挽输出，50MHz速度）
    GPIO_InitStructure.GPIO_Pin = MOTOR_PINS;                  // 选中所有电机控制引脚
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_Out_PP;           // 推挽输出模式（驱动能力强，适合电机控制）
    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;          // 引脚输出速度（50MHz足够电机控制）
    GPIO_Init(MOTOR_PORT, &GPIO_InitStructure);                // 初始化GPIO端口
    
    // 3. 初始状态：所有引脚拉低（避免电机上电误动作）
    GPIO_ResetBits(MOTOR_PORT, MOTOR_PINS);
}

/**
 * 函数名：reset_motor
 * 功能：电机归零（选择最近的方向回到0°）
 * 逻辑：计算当前角度到0°的"前进"和"后退"步数，选择步数少的方向
 */
void reset_motor() {
    // 计算归零所需步数（假设每步对应0.9°：360°/400步=0.9°/步，与原代码"current_angle +=9*direction"匹配）
    int back_step = current_angle / 9;          // 后退步数（向角度减小方向）
    int forward_step = (3600 - current_angle) / 9;  // 前进步数（向角度增大方向，3600对应360.0°）
    
    // 选择步数更少的方向（direction：1=前进，-1=后退）
    int8_t direction = (forward_step > back_step) ? -1 : 1;
    // 执行归零步进（步数取较小值）
    step_motor(direction * (forward_step > back_step ? back_step : forward_step));
}

/**
 * 函数名：step_motor
 * 功能：控制电机按指定步数和方向转动
 * 参数：step_num - 步进数量（正：前进方向，负：后退方向，绝对值为步数）
 * 逻辑：8拍循环驱动，每步更新拍数和角度，输出相位到GPIO
 */
void step_motor(int step_num) {
    if (step_num == 0) return;  // 步数为0时直接返回，避免无效操作
    
    int8_t direction = (step_num > 0) ? 1 : -1;  // 方向：1=前进，-1=后退
    int total_step = abs(step_num);              // 总步数（取绝对值）
    unsigned char *current_phase;                // 当前驱动相位（指向seq中的某一拍）
    int i;
    
    // 循环执行每一步
    for (i = 0; i < total_step; i++) {
        // 1. 更新当前拍数（0~7循环，避免负数：加8后取模）
        current_step = (current_step + direction + 8) % 8;
        
        // 2. 更新当前角度（每步0.9°：9*0.1°，角度范围0~3599（360.0°）循环）
        current_angle += 9 * direction;
        current_angle = (current_angle + 3600) % 3600;  // 确保角度非负且在360°内
        
        // 3. 获取当前拍的相位数据
        current_phase = seq[current_step];
        
        // 4. 输出相位到GPIO（STM32F1用SetBits/ResetBits控制引脚电平，替换原HT32的WriteOutBits）
        if (current_phase[0]) GPIO_SetBits(MOTOR_PORT, MOTOR_PIN_IN1);
        else GPIO_ResetBits(MOTOR_PORT, MOTOR_PIN_IN1);
        
        if (current_phase[2]) GPIO_SetBits(MOTOR_PORT, MOTOR_PIN_IN2);
        else GPIO_ResetBits(MOTOR_PORT, MOTOR_PIN_IN2);
        
        if (current_phase[1]) GPIO_SetBits(MOTOR_PORT, MOTOR_PIN_IN3);
        else GPIO_ResetBits(MOTOR_PORT, MOTOR_PIN_IN3);
        
        if (current_phase[3]) GPIO_SetBits(MOTOR_PORT, MOTOR_PIN_IN4);
        else GPIO_ResetBits(MOTOR_PORT, MOTOR_PIN_IN4);
        
        // 5. 步间延时（控制电机转速，2ms可根据需求调整：延时越小转速越快）
        delay_ms(2);
    }
}