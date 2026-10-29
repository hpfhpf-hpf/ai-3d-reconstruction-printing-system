#include "bsp_usart.h"
#include "bsp_systick.h"
#include <stdarg.h>
#include <string.h>

uint8_t USART_RX_BUF[USART_REC_LEN];     //接收缓冲,最大USART_REC_LEN个字节.
//接收状态
//bit15，	接收完成标志
//bit14，	接收到0x0d
//bit13~0，	接收到的有效字节数目
uint16_t USART_RX_STA = 0;       //接收状态标记
uint8_t flag = 0;

/**************************实现函数********************************************
函数说明：配置USART1串口
*******************************************************************************/
void USART1_Configuration(void)
{
    GPIO_InitTypeDef GPIO_InitStructure;
    USART_InitTypeDef USART_InitStructure;
    NVIC_InitTypeDef NVIC_InitStructure;

    // 使能USART1和GPIOA时钟
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_USART1 | RCC_APB2Periph_GPIOA, ENABLE);

    // 配置USART1_TX (PA.9)
    GPIO_InitStructure.GPIO_Pin = USART1_TX_PIN;
    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AF_PP;    //复用推挽输出
    GPIO_Init(USART1_GPIO_GROUP, &GPIO_InitStructure);

    // 配置USART1_RX (PA.10)
    GPIO_InitStructure.GPIO_Pin = USART1_RX_PIN;
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_IN_FLOATING;  //浮空输入
    GPIO_Init(USART1_GPIO_GROUP, &GPIO_InitStructure);

    // USART1 初始化设置
    USART_InitStructure.USART_BaudRate = 115200;
    USART_InitStructure.USART_WordLength = USART_WordLength_8b;
    USART_InitStructure.USART_StopBits = USART_StopBits_1;
    USART_InitStructure.USART_Parity = USART_Parity_No;
    USART_InitStructure.USART_HardwareFlowControl = USART_HardwareFlowControl_None;
    USART_InitStructure.USART_Mode = USART_Mode_Rx | USART_Mode_Tx;

    USART_Init(USART1, &USART_InitStructure); 

    // 中断优先级配置
    NVIC_InitStructure.NVIC_IRQChannel = USART1_IRQn;
    NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority = 3;
    NVIC_InitStructure.NVIC_IRQChannelSubPriority = 3;
    NVIC_InitStructure.NVIC_IRQChannelCmd = ENABLE;
    NVIC_Init(&NVIC_InitStructure);

    // 开启USART1接收中断
    USART_ITConfig(USART1, USART_IT_RXNE, ENABLE);

    // 使能USART1
    USART_Cmd(USART1, ENABLE);
}

/**************************实现函数********************************************
函数说明：清除接收缓冲区
*******************************************************************************/
void RXBUFClear(void)
{
    flag = 0;
    USART_RX_STA = 0;  // 清除状态寄存器，准备下次接收
    memset(USART_RX_BUF, 0, USART_REC_LEN);
}

/**************************中断服务函数****************************************
函数说明：USART1中断服务程序
*******************************************************************************/
void USART1_IRQHandler(void)
{
    uint8_t Res;

    if(USART_GetITStatus(USART1, USART_IT_RXNE) != RESET)  //接收中断
    {
        Res = USART_ReceiveData(USART1);  //读取接收到的数据

        if((USART_RX_STA & 0x8000) == 0)  //接收未完成
        {
            if(USART_RX_STA & 0x4000)     //接收到了0x0d
            {
                if(Res != 0x0a)
                    USART_RX_STA = 0;     //接收错误,重新开始
                else
                {
                    USART_RX_STA |= 0x8000;  //接收完成
                    flag = 1;
                }
            }
            else  //还没收到0X0D
            {
                if(Res == 0x0d)
                    USART_RX_STA |= 0x4000;
                else
                {
                    USART_RX_BUF[USART_RX_STA & 0X3FFF] = Res;
                    USART_RX_STA++;
                    if(USART_RX_STA > (USART_REC_LEN - 1))
                        USART_RX_STA = 0;  //接收数据错误,重新开始接收
                }
            }
        }
        USART_ClearITPendingBit(USART1, USART_IT_RXNE);
    }
}

/**************************实现函数********************************************
函数说明：通过USART发送指定长度的数据
*******************************************************************************/
void USART_Tx(USART_TypeDef* USARTx, const char* TxBuffer, uint32_t length)
{
    uint32_t i;
    for(i = 0; i < length; i++)
    {
        while(USART_GetFlagStatus(USARTx, USART_FLAG_TC) == RESET);
        USART_SendData(USARTx, TxBuffer[i]);
    }
}

/**************************实现函数********************************************
函数说明：发送一个字节
*******************************************************************************/
void Usart_SendByte(USART_TypeDef* USARTx, uint8_t data)
{
    USART_SendData(USARTx, data);
    while(USART_GetFlagStatus(USARTx, USART_FLAG_TXE) == RESET);
}

/**************************实现函数********************************************
函数说明：发送数组
*******************************************************************************/
void Usart_SendArray(USART_TypeDef* USARTx, uint8_t *array, uint8_t num)
{
    uint8_t i;
    for(i = 0; i < num; i++)
    {
        Usart_SendByte(USARTx, *array);
        array++;
    }
}

/**************************实现函数********************************************
函数说明：发送字符串
*******************************************************************************/
void Usart_SendStr(USART_TypeDef* USARTx, char *str)
{
    uint8_t i;
    for(i = 0; str[i] != '\0'; i++)
    {
        Usart_SendByte(USARTx, str[i]);
    }
}

/**************************实现函数********************************************
函数说明：发送指定长度的字符串
*******************************************************************************/
void Usart_SendString(USART_TypeDef *USARTx, uint8_t *str, uint16_t len)
{
    uint16_t count = 0;
    for(; count < len; count++)
    {
        USART_SendData(USARTx, *str++);									//发送数据
        while(USART_GetFlagStatus(USARTx, USART_FLAG_TXE) == RESET);		//等待发送完成
    }
}

/**************************实现函数********************************************
函数说明：重定向c库函数printf到串口
*******************************************************************************/
int fputc(int ch, FILE *f)
{
    /* 发送一个字节数据到串口 */
    USART_SendData(USART1, (uint8_t) ch);

    /* 等待发送完毕 */
    while(USART_GetFlagStatus(USART1, USART_FLAG_TXE) == RESET);

    return (ch);
}

/**************************实现函数********************************************
函数说明：重定向c库函数scanf到串口
*******************************************************************************/
int fgetc(FILE *f)
{
    /* 等待串口输入数据 */
    while(USART_GetFlagStatus(USART1, USART_FLAG_RXNE) == RESET);

    return (int)USART_ReceiveData(USART1);
}

/**************************实现函数********************************************
函数说明：格式化打印信息，便于调试
*******************************************************************************/
void UsartPrintf(USART_TypeDef* USARTx, char *fmt, ...)
{
    uint8_t UsartPrintfBuf[296];
    va_list ap;
    uint8_t *pStr = UsartPrintfBuf;

    va_start(ap, fmt);
    vsnprintf((char *)UsartPrintfBuf, sizeof(UsartPrintfBuf), fmt, ap);	//格式化
    va_end(ap);

    while(*pStr != 0)
    {
        USART_SendData(USARTx, *pStr++);
        while(USART_GetFlagStatus(USARTx, USART_FLAG_TXE) == RESET);
    }
}
