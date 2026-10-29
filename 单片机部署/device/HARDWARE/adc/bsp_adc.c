#include "bsp_adc.h"

/**
 * @brief  初始化ADC
 * @param  无
 * @retval 无
 */
void ADC1_Init(void) // 保持函数名与实际操作的ADC一致
{
    GPIO_InitTypeDef GPIO_InitStructure;
    ADC_InitTypeDef ADC_InitStructure;

    /* 使能ADC和GPIO时钟 */
    RCC_APB2PeriphClockCmd(ADCx_CLK | ADC_CHANNEL_GPIO_CLK, ENABLE);

    /* 配置ADC输入引脚为模拟输入 */
    GPIO_InitStructure.GPIO_Pin = ADC_CHANNEL_GPIO_PIN;
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AIN;  // 模拟输入模式
    GPIO_Init(ADC_CHANNEL_GPIO_PORT, &GPIO_InitStructure);

    /* ADC工作模式配置 */
    ADC_InitStructure.ADC_Mode = ADC_Mode_Independent;  // 独立模式
    ADC_InitStructure.ADC_ScanConvMode = DISABLE;       // 非扫描模式
    ADC_InitStructure.ADC_ContinuousConvMode = DISABLE;  // 单次转换模式
    ADC_InitStructure.ADC_ExternalTrigConv = ADC_ExternalTrigConv_None;  // 软件触发
    ADC_InitStructure.ADC_DataAlign = ADC_DataAlign_Right;  // 数据右对齐
    ADC_InitStructure.ADC_NbrOfChannel = 1;  // 转换通道数量
    ADC_Init(ADCx, &ADC_InitStructure);

    /* 配置ADC通道转换顺序和采样时间 */
    ADC_RegularChannelConfig(ADCx, ADC_CHANNEL, 1, ADC_SAMPLE_TIME);

    /* 使能ADC */
    ADC_Cmd(ADCx, ENABLE);

    /* 初始化ADC校准寄存器 */
    ADC_ResetCalibration(ADCx);
    while(ADC_GetResetCalibrationStatus(ADCx));  // 等待校准寄存器复位完成

    ADC_StartCalibration(ADCx);
    while(ADC_GetCalibrationStatus(ADCx));  // 等待校准完成
}

/**
 * @brief  获取ADC转换值
 * @param  无
 * @retval ADC转换结果(12位)
 */
uint16_t ADC_GetVoltage()
{
    u16 adc_value = 0;
    u8 i = 0;
    for(i = 0; i < 50; i++) {
        // 启动转换
        ADC_SoftwareStartConvCmd(ADCx, ENABLE);

        // 等待转换完成
        while(!ADC_GetFlagStatus(ADCx, ADC_FLAG_EOC));

        // 清除标志位
        ADC_ClearFlag(ADCx, ADC_FLAG_EOC);
        adc_value = adc_value + ADC_GetConversionValue(ADCx);

    }

    // 返回转换结果
    return adc_value/50;
}

float ADC_GetMMP(void){
	float Vol = ADC_GetVoltage() * 5 / 4095;
	float RS = (5-Vol)/(Vol*0.5);
	float R0=6.64;
	
	float ppm = pow(11.5428*R0/RS, 0.6549f);
	return ppm;
}