#include "bsp_systick.h"

static uint16_t fac_us = 0;  // 微秒延时倍乘数

/**
 * @brief  初始化延时函数
 * @param  SYSCLK: 系统时钟频率，单位MHz
 * @retval 无
 */
void SysTick_Init(uint8_t SYSCLK)
{
    // 配置SysTick定时器
    SysTick_CLKSourceConfig(SysTick_CLKSource_HCLK_Div8);  // 选择外部时钟，HCLK/8
    fac_us = SYSCLK / 8;                                   // 计算微秒延时倍乘数
}

/**
 * @brief  微秒级延时
 * @param  us: 延时微秒数，范围0~65535
 * @retval 无
 */
void delay_us(uint32_t us)
{
    uint32_t temp;
    SysTick->LOAD = us * fac_us;               // 加载计数值
    SysTick->VAL = 0x00;                       // 清空计数器
    SysTick->CTRL |= SysTick_CTRL_ENABLE_Msk;  // 启动计数器
    
    // 等待计数结束
    do
    {
        temp = SysTick->CTRL;
    } while ((temp & 0x01) && !(temp & (1 << 16)));
    
    SysTick->CTRL &= ~SysTick_CTRL_ENABLE_Msk;  // 关闭计数器
    SysTick->VAL = 0x00;                       // 清空计数器
}

/**
 * @brief  毫秒级延时
 * @param  ms: 延时毫秒数，范围0~65535
 * @retval 无
 */
void delay_ms(uint16_t ms)
{
    uint32_t i;
    for (i = 0; i < ms; i++)
    {
        delay_us(1000);  // 调用1000微秒延时，实现1毫秒延时
    }
}
    
void delay_s(uint8_t s)
{
	uint32_t i;
    for (i = 0; i < s; i++)
    {
        delay_ms(1000);  // 调用1000微秒延时，实现1毫秒延时
    }
}