#include "usart.h"
#include "delay.h"
//#include "HT32F52352_SK.H"
#include "ht32_board_config.h"

//C库
#include <stdarg.h>


u8 USART_RX_BUF[USART_REC_LEN];     //接收缓冲,最大USART_REC_LEN个字节.
//接收状态
//bit15，	接收完成标志
//bit14，	接收到0x0d
//bit13~0，	接收到的有效字节数目
u16 USART_RX_STA=0;       //接收状态标记

u8 flag = 0;

/**************************实现函数********************************************
函数说明：配置HT_USATR1串口
*******************************************************************************/
void USART1_Configuration(void)
{
    USART_InitTypeDef USART_InitStructure= {0};
    CKCU_PeripClockConfig_TypeDef CKCUClock= {{0}};
    CKCUClock.Bit.AFIO = 1;
    CKCUClock.Bit.PA=1;
    COM1_CLK(CKCUClock)  = 1;  //开启COM0 时钟
    CKCU_PeripClockConfig(CKCUClock, ENABLE);

    GPIO_PullResistorConfig(HT_GPIOA, GPIO_PIN_5, GPIO_PR_UP);

    AFIO_GPxConfig(USART1_GPIO_GROUP, USART1_TX_PIN, AFIO_FUN_USART_UART);
    AFIO_GPxConfig(USART1_GPIO_GROUP, USART1_RX_PIN, AFIO_FUN_USART_UART);

    /*
    	波特率： 115200
    	长度：   8bits
    	停止位： 1位
      校验位： 无
      模式：   正常模式
    */
    USART_InitStructure.USART_BaudRate = 115200;
    USART_InitStructure.USART_WordLength = USART_WORDLENGTH_8B;
    USART_InitStructure.USART_StopBits = USART_STOPBITS_1;
    USART_InitStructure.USART_Parity = USART_PARITY_NO;
    USART_InitStructure.USART_Mode = USART_MODE_NORMAL;
    USART_Init(COM1_PORT, &USART_InitStructure);

    //Enable 中断设置
    NVIC_EnableIRQ(USART1_IRQn);

    // Enable UxART Tx and Rx interrupt
    USART_IntConfig(HT_USART1, USART_INT_RXDR, ENABLE);

    // 使能 COM1_PORT  发送和接收
    USART_TxCmd(COM1_PORT, ENABLE);
    USART_RxCmd(COM1_PORT, ENABLE);
}


//==========================================================
//	函数名称：	USART0_IRQHandler
//
//	函数功能：	串口接收中断
//
//	入口参数：	无
//
//	返回参数：	无
//
//	说明：
//==========================================================

void RXBUFClear(void){
		flag=0;
    USART_RX_STA = 0;  // 清除状态寄存器，准备下次接收
		memset(USART_RX_BUF, 0, USART_REC_LEN);
}
void USART1_IRQHandler(void)
{

    u8 Res;
    if(USART_GetFlagStatus(COM1_PORT, USART_FLAG_RXDR))   //接收中断(接收到的数据必须是0x0d 0x0a结尾)
    {
        Res =USART_ReceiveData(COM1_PORT);	//读取接收到的数据
//        printf("data = %c\n",Res);
        if((USART_RX_STA&0x8000)==0)//接收未完成
        {
            if(USART_RX_STA&0x4000)//接收到了0x0d
            {
                if(Res!=0x0a)
									USART_RX_STA=0;//接收错误,重新开始
                else{
									USART_RX_STA|=0x8000;	
									flag=1;
								}//接收完成了

            }
            else //还没收到0X0D
            {
                if(Res==0x0d)USART_RX_STA|=0x4000;
                else
                {
                    USART_RX_BUF[USART_RX_STA&0X3FFF]=Res ;
                    USART_RX_STA++;
                    if(USART_RX_STA>(USART_REC_LEN-1))USART_RX_STA=0;//接收数据错误,重新开始接收
                }
            }
        }
				USART_ClearFlag(COM1_PORT, USART_FLAG_RXDR);
    }
}
/**************************实现函数********************************************
函数说明：FIFO

*******************************************************************************/
void USART_Tx(HT_USART_TypeDef* USARTx, const char* TxBuffer, u32 length)
{
    int i;

    for(i = 0; i < length; i++)
    {
        while(!USART_GetFlagStatus(USARTx, USART_FLAG_TXC));
        USART_SendData(USARTx, TxBuffer[i]);
    }
}


/**************************实现函数********************************************
函数说明：发送一个字节

*******************************************************************************/
void Usart_Sendbyte(HT_USART_TypeDef* USARTx, u8 data)
{
    USART_SendData(USARTx, data);
    while(USART_GetFlagStatus(USARTx, USART_FLAG_TXDE) == RESET);
}

/**************************实现函数********************************************
函数说明：发送数组

*******************************************************************************/
void Usart_SendArray(HT_USART_TypeDef* USARTx, u8 *array, u8 num)
{
    u8 i;
    for(i = 0; i < num; i++)
    {
        Usart_Sendbyte(USARTx, *array);
        array++;
    }
}
/**************************实现函数********************************************
函数说明：发送字符串

*******************************************************************************/

void Usart_SendStr(HT_USART_TypeDef* USARTx, char *str)
{
    uint8_t i;
    for(i = 0; str[i] != '\0'; i++)
    {
        Usart_Sendbyte(USARTx, str[i]);
    }
}

void Usart_SendString(HT_USART_TypeDef *USARTx, unsigned char *str, unsigned short len)
{

    unsigned short count = 0;

    for(; count < len; count++)
    {
        USART_SendData(USARTx, *str++);									//发送数据
        while(USART_GetFlagStatus(USARTx, USART_FLAG_TXDE) == RESET);		//等待发送完成
    }

}


// 重定向c库函数printf到串口，重定向后可使用printf函数
int fputc(int ch, FILE *f)
{
    /* 发送一个字节数据到串口 */
    USART_SendData(COM1_PORT, (uint8_t) ch);

    /* 等待发送完毕 */
    while(USART_GetFlagStatus(COM1_PORT, USART_FLAG_TXDE) == RESET);

    return (ch);
}

// 重定向c库函数scanf到串口，重写向后可使用scanf、getchar等函数
int fgetc(FILE *f)
{
    /* 等待串口输入数据 */
    while(USART_GetFlagStatus(COM1_PORT, USART_FLAG_RXDNE) == RESET);

    return (int)USART_ReceiveData(COM1_PORT);
}


/*
************************************************************
*	函数名称：	UsartPrintf
*
*	函数功能：	格式化打印信息，便于调试
*
*	入口参数：	USARTx：串口组
*				fmt：不定长参
*
*	返回参数：	无
*
*	说明：
************************************************************
*/
void UsartPrintf(HT_USART_TypeDef* USARTx, char *fmt, ...)
{

    unsigned char UsartPrintfBuf[296];
    va_list ap;
    unsigned char *pStr = UsartPrintfBuf;

    va_start(ap, fmt);
    vsnprintf((char *)UsartPrintfBuf, sizeof(UsartPrintfBuf), fmt, ap);							//格式化
    va_end(ap);

    while(*pStr != 0)
    {
        USART_SendData(USARTx, *pStr++);
        while(USART_GetFlagStatus(USARTx, USART_FLAG_TXDE) == RESET);
    }

}





