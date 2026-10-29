#ifndef __BSP_USART_H
#define __BSP_USART_H 	

#include "stm32f10x.h"
#include <stdio.h>

//===============USART1================//
#define USART1_GPIO_GROUP  GPIOA
#define USART1_TX_PIN      GPIO_Pin_9
#define USART1_RX_PIN      GPIO_Pin_10
#define USART_DEBUG        USART1

#define USART_REC_LEN      200  	//定义最大接收字节数 200

void USART1_Configuration(void);
void Usart_SendByte(USART_TypeDef* USARTx, uint8_t data);
void Usart_SendArray(USART_TypeDef* USARTx, uint8_t *array, uint8_t num);
void Usart_SendStr(USART_TypeDef* USARTx, char *str);
void USART_Tx(USART_TypeDef* USARTx, const char* TxBuffer, uint32_t length);
void RXBUFClear(void);
//串口调试信息输出函数
void UsartPrintf(USART_TypeDef* USARTx, char *fmt, ...);
void Usart_SendString(USART_TypeDef *USARTx, uint8_t *str, uint16_t len);

#endif
