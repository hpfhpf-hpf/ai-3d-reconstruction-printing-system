#include "bsp_key.h"
// 按键初始化：PB0引脚、下拉输入、上升沿中断触发
void Key_Init(void)
{
    GPIO_InitTypeDef GPIO_InitStructure;    // GPIO初始化结构体
    EXTI_InitTypeDef EXTI_InitStructure;    // EXTI初始化结构体
    NVIC_InitTypeDef NVIC_InitStructure;    // NVIC中断优先级结构体

    /************************** 1. 使能相关外设时钟 **************************/
    // 使能GPIO端口时钟（GPIOB）
    RCC_APB2PeriphClockCmd(KEY_RCC_CLK | RCC_APB2Periph_AFIO, ENABLE);
    // 注：STM32F1的EXTI时钟无需单独使能，仅需使能AFIO时钟（复用功能时钟）


    /************************** 2. 配置GPIO为输入模式 **************************/
    GPIO_InitStructure.GPIO_Pin = KEY_PIN;                  // 配置PB0引脚
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_IPD;           // 输入模式：下拉输入（替换HT32的GPIO_PR_DOWN）
    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;       // 引脚速度（输入模式下无实际意义，仅为标准配置）
    GPIO_Init(KEY_PORT, &GPIO_InitStructure);               // 初始化GPIOB0


    /************************** 3. 配置EXTI中断线 **************************/
    // 1. 连接GPIO与EXTI中断线（AFIO复用功能）
    GPIO_EXTILineConfig(KEY_EXTI_PORT_SRC, KEY_EXTI_PIN_SRC);

    // 2. 配置EXTI中断线参数
    EXTI_InitStructure.EXTI_Line = KEY_EXTI_LINE;           // 中断线：Line0
    EXTI_InitStructure.EXTI_Mode = EXTI_Mode_Interrupt;     // 模式：中断模式（非事件模式）
    EXTI_InitStructure.EXTI_Trigger = EXTI_Trigger_Rising;  // 触发方式：上升沿（保持原功能）
    EXTI_InitStructure.EXTI_LineCmd = ENABLE;               // 使能该中断线
    EXTI_Init(&EXTI_InitStructure);                         // 初始化EXTI


    /************************** 4. 配置NVIC中断优先级 **************************/
    NVIC_InitStructure.NVIC_IRQChannel = KEY_EXTI_IRQn;     // 中断通道：EXTI0_IRQn
    NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority = 2;// 抢占优先级：2（可根据项目调整）
    NVIC_InitStructure.NVIC_IRQChannelSubPriority = 2;      // 子优先级：2（可根据项目调整）
    NVIC_InitStructure.NVIC_IRQChannelCmd = ENABLE;         // 使能该中断通道
    NVIC_Init(&NVIC_InitStructure);                         // 初始化NVIC
}
