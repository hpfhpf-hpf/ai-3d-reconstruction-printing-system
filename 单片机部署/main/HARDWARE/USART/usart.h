#ifndef __USART_H
#define __USART_H 	

#include "ht32f5xxxx_usart.h"
#include "ht32f5xxxx_gpio.h"
#include "ht32_board.h"

//===============USART1================//
#define USART1_GPIO_GROUP  GPIO_PA
#define USART1_TX_PIN      GPIO_PIN_4
#define USART1_RX_PIN      GPIO_PIN_5
#define USART1_AFIO_MODE   (AFIO_FUN_USART_UART)
#define USART1_PORT        HT_USART1
#define USART_DEBUG		     HT_USART1

#define COM_IRQn                   (USART1_IRQn)

#define USART_REC_LEN  			200  	//定义最大接收字节数 200

void USART1_Configuration(void);
void Usart_Sendbyte(HT_USART_TypeDef* USARTx, u8 data);
void Usart_SendArray(HT_USART_TypeDef* USARTx, u8 *array,u8 num);
void Usart_SendStr(HT_USART_TypeDef* USARTx, char *str);
void USART_Tx(HT_USART_TypeDef* USARTx,const char* TxBuffer, u32 length);
void USART_Rx(const char* RxBuffer, u32 length);
void RXBUFClear(void);
//串口调试信息输出函数
void UsartPrintf(HT_USART_TypeDef* USARTx, char *fmt,...);
void Usart_SendString(HT_USART_TypeDef *USARTx, unsigned char *str, unsigned short len);


#endif

