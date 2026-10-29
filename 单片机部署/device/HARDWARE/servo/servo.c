#include "servo.h"
/**
 * @brief  初始化舵机PWM定时器
 * @note   配置为20ms周期（50Hz）的PWM输出
 */
void PWM_Init(void)
{
    // 使能定时器和GPIO时钟
    SERVO_TIM_APBxClock_Func(SERVO_TIM_CLK, ENABLE);
    SERVO_GPIO_APBxClock_Func(SERVO_GPIO_CLK, ENABLE);
    
    // 配置GPIO为复用推挽输出（PWM输出）
    GPIO_InitTypeDef GPIO_InitStructure;
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AF_PP;
    GPIO_InitStructure.GPIO_Pin = SERVO_GPIO_PIN;
    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_Init(SERVO_GPIO_PORT, &GPIO_InitStructure);
    
    // 配置定时器时基（以72MHz主频为例）
    TIM_TimeBaseInitTypeDef TIM_TimeBaseStructure;
    TIM_InternalClockConfig(SERVO_TIM);  // 使用内部时钟
    
    // 计算预分频和周期：保证计数频率为1MHz（1us计数一次）
    // 公式：计数频率 = 定时器时钟 / (预分频 + 1) = 1MHz
    uint32_t timer_clock = 72000000;    // 假设定时器时钟为72MHz（需根据实际配置修改）
    uint16_t prescaler = (timer_clock / 1000000) - 1;  // 72-1=71（1us计数一次）
    
    TIM_TimeBaseStructure.TIM_ClockDivision = TIM_CKD_DIV1;
    TIM_TimeBaseStructure.TIM_CounterMode = TIM_CounterMode_Up;
    TIM_TimeBaseStructure.TIM_Period = SERVO_TIM_PERIOD_US - 1;  // 20000-1=19999（20ms周期）
    TIM_TimeBaseStructure.TIM_Prescaler = prescaler;
    TIM_TimeBaseStructure.TIM_RepetitionCounter = 0;
    TIM_TimeBaseInit(SERVO_TIM, &TIM_TimeBaseStructure);
    
    // 配置PWM输出模式
    TIM_OCInitTypeDef TIM_OCInitStructure;
    TIM_OCStructInit(&TIM_OCInitStructure);
    TIM_OCInitStructure.TIM_OCMode = TIM_OCMode_PWM1;            // PWM模式1：计数<比较值时输出有效电平
    TIM_OCInitStructure.TIM_OCPolarity = TIM_OCPolarity_High;     // 有效电平为高电平
    TIM_OCInitStructure.TIM_OutputState = TIM_OutputState_Enable; // 使能输出
    SERVO_TIM_OCInit(SERVO_TIM, &TIM_OCInitStructure);
    
    // 使能定时器
    TIM_Cmd(SERVO_TIM, ENABLE);
		Servo_Run(0);
}

/**
 * @brief  控制舵机转动到指定角度
 * @param  angle: 目标角度（范围：SERVO_MIN_ANGLE ~ SERVO_MAX_ANGLE）
 */
void Servo_Run(uint16_t angle)
{
    // 限制角度在有效范围内
    if (angle < SERVO_MIN_ANGLE)
        angle = SERVO_MIN_ANGLE;
    if (angle > SERVO_MAX_ANGLE)
        angle = SERVO_MAX_ANGLE;
    
    // 角度到脉冲宽度的线性转换：y = kx + b
    // 其中：k = (max_pulse - min_pulse)/(max_angle - min_angle)
    //       b = min_pulse
    uint32_t pulse_us = SERVO_MIN_PULSE_US + 
                      (uint32_t)(SERVO_MAX_PULSE_US - SERVO_MIN_PULSE_US) * 
                      (angle - SERVO_MIN_ANGLE) / 
                      (SERVO_MAX_ANGLE - SERVO_MIN_ANGLE);
    
    // 确保脉冲宽度不超出范围（防止计算误差）
    if (pulse_us < SERVO_MIN_PULSE_US)
        pulse_us = SERVO_MIN_PULSE_US;
    if (pulse_us > SERVO_MAX_PULSE_US)
        pulse_us = SERVO_MAX_PULSE_US;
    
    // 设置PWM比较值（输出对应脉冲宽度）
    SERVO_TIM_SetCompare(SERVO_TIM, (uint16_t)pulse_us);
}