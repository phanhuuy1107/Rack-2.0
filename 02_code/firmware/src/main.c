/**
 * RACK V2.0 - Embedded DAQ Firmware (STM32F103C8T6 / MKE-K06 Blue Pill)
 *
 * Hardware mapping (matches 01_hardware/CAD_Sheet4_SoDoChan_AFE_STM32F103.png):
 *   PA0  : ADC1_IN0  <- AFE Channel 1 (Sensor S1)
 *   PA1  : ADC2_IN1  <- AFE Channel 2 (Sensor S2, hardware Dual Simultaneous with ADC1)
 *   PA9  : USART1_TX -> CP2102 RXD (921600 bps, 8N1)
 *   PA10 : USART1_RX <- CP2102 TXD (921600 bps, 8N1)
 *   PB6  : TIM4_CH1  -> Loopback QC test square wave (200 Hz, toggled by PWM1/PWM0)
 *   PC13 : Onboard LED (active LOW: slow blink = IDLE, solid ON = ARMED)
 *
 * Protocol (matches 02_code/tools/KHUNG_TRUYEN_PC_MCU.md & capture_pc_mcu.py):
 *   PC -> MCU commands (newline terminated):
 *     ARM\n       : Arm common threshold trigger on |s1 - base1| > thr OR |s2 - base2| > thr
 *     TRIG\n      : Force immediate capture of 961 samples (for Loopback QC / noise check)
 *     PWM1\n      : Enable 200 Hz square wave on PB6 (Loopback QC)
 *     PWM0\n      : Disable PB6 test wave
 *     THR <n>\n   : Set trigger threshold in ADC counts (default 120, range 10..1500)
 *     PING\n      : Reply "PONG RKV1\n" (quick UART check)
 *   MCU -> PC response to ARM/TRIG:
 *     Single RKV1 binary frame (3872 bytes):
 *       24-byte header + 961 * 4 bytes (interleaved int16 s1, s2) + 4-byte IEEE CRC-32
 */

#include "stm32f1xx_hal.h"
#include <stdint.h>
#include <string.h>
#include <stdlib.h>

/* ---- Sampling & RKV1 protocol constants ---- */
#define FS_HZ           8000U
#define N_PRE           160U                    /* -20.0 ms */
#define N_POST          801U                    /* 0.0 .. +100.0 ms inclusive */
#define N_TOTAL         (N_PRE + N_POST)        /* 961 samples/channel */
#define RING_LEN        2048U                   /* Power-of-2 ring buffer (256 ms @ 8 kHz) */
#define RING_MASK       (RING_LEN - 1U)

#define FLAG_CLIP1      (1U << 0)
#define FLAG_CLIP2      (1U << 1)
#define FLAG_OVERRUN    (1U << 2)
#define FLAG_EXT_TRIG   (1U << 3)

#define DEFAULT_THRESH  120                     /* ~97 mV at 3.3V / 4095 */

#pragma pack(push, 1)
typedef struct {
    char     magic[4];      /* "RKV1" */
    uint8_t  version;       /* 1 */
    uint8_t  flags;
    uint16_t seq;
    uint32_t fs_hz;
    uint16_t n_pre;
    uint16_t n_post;
    uint32_t tick_us;
    uint32_t counter0;
} rkv1_hdr_t;               /* 24 bytes */
#pragma pack(pop)

/* ---- Peripheral handles ---- */
static UART_HandleTypeDef huart1;
static TIM_HandleTypeDef  htim3;   /* 8,000 Hz ADC trigger */
static TIM_HandleTypeDef  htim4;   /* PB6 200 Hz Loopback QC PWM */

/* ---- Buffers (strictly separated DMA ring vs TX snapshot) ---- */
static volatile uint32_t g_ring[RING_LEN];      /* Low16 = ADC1 (S1), High16 = ADC2 (S2) */
static int16_t           g_tx_samples[2U * N_TOTAL];

/* ---- Global sample counter (updated from DMA CNDTR) ---- */
static uint32_t g_last_dma_idx = 0;
static uint32_t g_total_samples = 0;

/* ---- Acquisition state machine ---- */
typedef enum {
    STATE_IDLE = 0,
    STATE_ARMED,
    STATE_POST_CAPTURE
} acq_state_t;

static acq_state_t g_state = STATE_IDLE;
static int32_t     g_thresh = DEFAULT_THRESH;
static int32_t     g_base1 = 2048;
static int32_t     g_base2 = 2048;
static uint32_t    g_scan_sample = 0;
static uint32_t    g_trig_sample = 0;
static uint32_t    g_trig_tick_us = 0;
static uint8_t     g_trig_flags = 0;
static uint16_t    g_seq = 0;

/* ---- UART command line buffer ---- */
static char     g_cmd_buf[32];
static uint32_t g_cmd_len = 0;

/* ---- Interrupt handlers ---- */
void SysTick_Handler(void) {
    HAL_IncTick();
}

void Error_Handler(void) {
    __disable_irq();
    while (1) {
    }
}

/* ---- DWT microsecond cycle counter (72 MHz) ---- */
static void dwt_init(void) {
    CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
    DWT->CYCCNT = 0;
    DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;
}

static inline uint32_t micros(void) {
    return DWT->CYCCNT / 72U;
}

/* ---- IEEE 802.3 CRC-32 (exact match to Python zlib.crc32) ---- */
static uint32_t crc32_update(uint32_t crc, const uint8_t *data, uint32_t len) {
    crc = ~crc;
    for (uint32_t i = 0; i < len; ++i) {
        crc ^= data[i];
        for (int b = 0; b < 8; ++b) {
            uint32_t mask = -(crc & 1U);
            crc = (crc >> 1) ^ (0xEDB88320U & mask);
        }
    }
    return ~crc;
}

/* ---- System Clock: HSE 8 MHz * PLL9 = 72 MHz, ADC = 12 MHz ---- */
static void SystemClock_Config(void) {
    RCC_OscInitTypeDef osc = {0};
    RCC_ClkInitTypeDef clk = {0};
    RCC_PeriphCLKInitTypeDef pclk = {0};

    osc.OscillatorType = RCC_OSCILLATORTYPE_HSE;
    osc.HSEState       = RCC_HSE_ON;
    osc.HSEPredivValue = RCC_HSE_PREDIV_DIV1;
    osc.HSIState       = RCC_HSI_ON;
    osc.PLL.PLLState   = RCC_PLL_ON;
    osc.PLL.PLLSource  = RCC_PLLSOURCE_HSE;
    osc.PLL.PLLMUL     = RCC_PLL_MUL9;
    if (HAL_RCC_OscConfig(&osc) != HAL_OK) {
        Error_Handler();
    }

    clk.ClockType      = RCC_CLOCKTYPE_HCLK | RCC_CLOCKTYPE_SYSCLK |
                         RCC_CLOCKTYPE_PCLK1 | RCC_CLOCKTYPE_PCLK2;
    clk.SYSCLKSource   = RCC_SYSCLKSOURCE_PLLCLK;
    clk.AHBCLKDivider  = RCC_SYSCLK_DIV1;
    clk.APB1CLKDivider = RCC_HCLK_DIV2;   /* 36 MHz (TIM2..4 clock = 72 MHz) */
    clk.APB2CLKDivider = RCC_HCLK_DIV1;   /* 72 MHz */
    if (HAL_RCC_ClockConfig(&clk, FLASH_LATENCY_2) != HAL_OK) {
        Error_Handler();
    }

    pclk.PeriphClockSelection = RCC_PERIPHCLK_ADC;
    pclk.AdcClockSelection    = RCC_ADCPCLK2_DIV6; /* 72 / 6 = 12 MHz */
    if (HAL_RCCEx_PeriphCLKConfig(&pclk) != HAL_OK) {
        Error_Handler();
    }
}

/* ---- GPIO: PC13 LED, PA0/PA1 analog, PA9/PA10 USART1, PB6 TIM4_CH1 ---- */
static void GPIO_Init(void) {
    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_GPIOB_CLK_ENABLE();
    __HAL_RCC_GPIOC_CLK_ENABLE();
    __HAL_RCC_AFIO_CLK_ENABLE();

    /* PC13 onboard LED (active LOW) */
    GPIO_InitTypeDef g = {0};
    g.Pin   = GPIO_PIN_13;
    g.Mode  = GPIO_MODE_OUTPUT_PP;
    g.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOC, &g);
    HAL_GPIO_WritePin(GPIOC, GPIO_PIN_13, GPIO_PIN_SET); /* OFF */

    /* PA0 (ADC1_IN0) and PA1 (ADC2_IN1) analog input */
    g.Pin  = GPIO_PIN_0 | GPIO_PIN_1;
    g.Mode = GPIO_MODE_ANALOG;
    HAL_GPIO_Init(GPIOA, &g);

    /* PA9 USART1_TX */
    g.Pin   = GPIO_PIN_9;
    g.Mode  = GPIO_MODE_AF_PP;
    g.Speed = GPIO_SPEED_FREQ_HIGH;
    HAL_GPIO_Init(GPIOA, &g);

    /* PA10 USART1_RX */
    g.Pin  = GPIO_PIN_10;
    g.Mode = GPIO_MODE_INPUT;
    g.Pull = GPIO_PULLUP;
    HAL_GPIO_Init(GPIOA, &g);

    /* PB6 TIM4_CH1 (Loopback QC PWM) */
    g.Pin   = GPIO_PIN_6;
    g.Mode  = GPIO_MODE_AF_PP;
    g.Speed = GPIO_SPEED_FREQ_MEDIUM;
    HAL_GPIO_Init(GPIOB, &g);
}

/* ---- USART1: 921600 bps, 8N1 (exact 0.00% error at 72 MHz) ---- */
static void USART1_Init(void) {
    __HAL_RCC_USART1_CLK_ENABLE();
    huart1.Instance          = USART1;
    huart1.Init.BaudRate     = 921600;
    huart1.Init.WordLength   = UART_WORDLENGTH_8B;
    huart1.Init.StopBits     = UART_STOPBITS_1;
    huart1.Init.Parity       = UART_PARITY_NONE;
    huart1.Init.Mode         = UART_MODE_TX_RX;
    huart1.Init.HwFlowCtl    = UART_HWCONTROL_NONE;
    huart1.Init.OverSampling = UART_OVERSAMPLING_16;
    if (HAL_UART_Init(&huart1) != HAL_OK) {
        Error_Handler();
    }
}

/* ---- TIM3: Exact 8,000 Hz TRGO Update Event -> ADC1 ---- */
static void TIM3_Init(void) {
    __HAL_RCC_TIM3_CLK_ENABLE();
    htim3.Instance               = TIM3;
    htim3.Init.Prescaler         = 72U - 1U;    /* 72 MHz / 72 = 1 MHz */
    htim3.Init.CounterMode       = TIM_COUNTERMODE_UP;
    htim3.Init.Period            = 125U - 1U;   /* 1 MHz / 125 = 8,000.000 Hz */
    htim3.Init.ClockDivision     = TIM_CLOCKDIVISION_DIV1;
    htim3.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;
    if (HAL_TIM_Base_Init(&htim3) != HAL_OK) {
        Error_Handler();
    }

    TIM_MasterConfigTypeDef mcfg = {0};
    mcfg.MasterOutputTrigger = TIM_TRGO_UPDATE;
    mcfg.MasterSlaveMode     = TIM_MASTERSLAVEMODE_DISABLE;
    if (HAL_TIMEx_MasterConfigSynchronization(&htim3, &mcfg) != HAL_OK) {
        Error_Handler();
    }
}

/* ---- TIM4_CH1 (PB6): 200 Hz 50% duty square wave for Loopback QC ---- */
static void TIM4_PWM_Init(void) {
    __HAL_RCC_TIM4_CLK_ENABLE();
    htim4.Instance               = TIM4;
    htim4.Init.Prescaler         = 720U - 1U;   /* 72 MHz / 720 = 100 kHz */
    htim4.Init.CounterMode       = TIM_COUNTERMODE_UP;
    htim4.Init.Period            = 500U - 1U;   /* 100 kHz / 500 = 200 Hz */
    htim4.Init.ClockDivision     = TIM_CLOCKDIVISION_DIV1;
    htim4.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_ENABLE;
    if (HAL_TIM_PWM_Init(&htim4) != HAL_OK) {
        Error_Handler();
    }

    TIM_OC_InitTypeDef oc = {0};
    oc.OCMode     = TIM_OCMODE_PWM1;
    oc.Pulse      = 250U;                       /* 50% duty cycle */
    oc.OCPolarity = TIM_OCPOLARITY_HIGH;
    oc.OCFastMode = TIM_OCFAST_DISABLE;
    if (HAL_TIM_PWM_ConfigChannel(&htim4, &oc, TIM_CHANNEL_1) != HAL_OK) {
        Error_Handler();
    }
    /* Start disabled; enable via PWM1 command */
    HAL_TIM_PWM_Stop(&htim4, TIM_CHANNEL_1);
}

/* ---- Dual Regular Simultaneous ADC1 (PA0) + ADC2 (PA1) + DMA1_Ch1 Circular ---- */
static void DualADC_DMA_Init(void) {
    __HAL_RCC_DMA1_CLK_ENABLE();
    __HAL_RCC_ADC1_CLK_ENABLE();
    __HAL_RCC_ADC2_CLK_ENABLE();

    /* Configure DMA1_Channel1: 32-bit Peripheral (ADC1->DR) -> Memory (g_ring), Circular */
    DMA1_Channel1->CCR   = 0;
    DMA1_Channel1->CPAR  = (uint32_t)&(ADC1->DR);
    DMA1_Channel1->CMAR  = (uint32_t)g_ring;
    DMA1_Channel1->CNDTR = RING_LEN;
    DMA1_Channel1->CCR   = DMA_CCR_PL_1 | DMA_CCR_PL_0 |   /* Very high priority */
                           DMA_CCR_MSIZE_1 |               /* 32-bit memory */
                           DMA_CCR_PSIZE_1 |               /* 32-bit peripheral */
                           DMA_CCR_MINC |                  /* Memory increment */
                           DMA_CCR_CIRC;                   /* Circular ring */
    DMA1_Channel1->CCR  |= DMA_CCR_EN;

    /* Reset ADC1 & ADC2 */
    ADC1->CR1 = 0;
    ADC1->CR2 = 0;
    ADC2->CR1 = 0;
    ADC2->CR2 = 0;

    /* Sample time: 28.5 cycles (~3.42 us total @ 12 MHz) for CH0 (ADC1) and CH1 (ADC2) */
    ADC1->SMPR2 = (3U << ADC_SMPR2_SMP0_Pos);
    ADC2->SMPR2 = (3U << ADC_SMPR2_SMP1_Pos);

    /* Sequence length = 1: ADC1 -> CH0 (PA0), ADC2 -> CH1 (PA1) */
    ADC1->SQR1 = 0;
    ADC1->SQR3 = 0U; /* Channel 0 */
    ADC2->SQR1 = 0;
    ADC2->SQR3 = 1U; /* Channel 1 */

    /* ADC1 CR1: Dual Mode = 0110 (Regular Simultaneous Mode Only) */
    ADC1->CR1 = (6U << ADC_CR1_DUALMOD_Pos);

    /* ADC2 CR2: External trigger enabled, SWSTART (required for slave sync in F103) */
    ADC2->CR2 = ADC_CR2_EXTTRIG | (7U << ADC_CR2_EXTSEL_Pos);

    /* ADC1 CR2: DMA enable + External trigger = TIM3_TRGO (EXTSEL = 100) */
    ADC1->CR2 = ADC_CR2_DMA | ADC_CR2_EXTTRIG | (4U << ADC_CR2_EXTSEL_Pos);

    /* Power on both ADCs */
    ADC1->CR2 |= ADC_CR2_ADON;
    ADC2->CR2 |= ADC_CR2_ADON;
    HAL_Delay(2);

    /* Calibrate ADC1 & ADC2 */
    ADC1->CR2 |= ADC_CR2_RSTCAL;
    while (ADC1->CR2 & ADC_CR2_RSTCAL) {}
    ADC1->CR2 |= ADC_CR2_CAL;
    while (ADC1->CR2 & ADC_CR2_CAL) {}

    ADC2->CR2 |= ADC_CR2_RSTCAL;
    while (ADC2->CR2 & ADC_CR2_RSTCAL) {}
    ADC2->CR2 |= ADC_CR2_CAL;
    while (ADC2->CR2 & ADC_CR2_CAL) {}

    /* Start TIM3 8,000 Hz trigger */
    HAL_TIM_Base_Start(&htim3);
}

/* ---- Update global monotonic sample counter from DMA CNDTR ---- */
static void update_sample_counter(void) {
    uint32_t dma_idx = (RING_LEN - DMA1_Channel1->CNDTR) & RING_MASK;
    uint32_t delta   = (dma_idx - g_last_dma_idx) & RING_MASK;
    g_total_samples += delta;
    g_last_dma_idx   = dma_idx;
}

/* ---- Estimate quiet baseline from the last 160 samples (20 ms) ---- */
static void compute_baseline(void) {
    update_sample_counter();
    int32_t sum1 = 0, sum2 = 0;
    uint32_t end_idx = g_total_samples;
    for (uint32_t k = 0; k < N_PRE; ++k) {
        uint32_t raw = g_ring[(end_idx - 1U - k) & RING_MASK];
        sum1 += (int32_t)(raw & 0x0FFFU);
        sum2 += (int32_t)((raw >> 16) & 0x0FFFU);
    }
    g_base1 = sum1 / (int32_t)N_PRE;
    g_base2 = sum2 / (int32_t)N_PRE;
}

/* ---- Copy snapshot from ring buffer and transmit one RKV1 frame ---- */
static void send_rkv1_frame(void) {
    uint32_t start_sample = g_trig_sample - N_PRE;
    uint8_t  flags        = g_trig_flags;

    /* Check if DMA already overwrote start_sample */
    update_sample_counter();
    if ((g_total_samples - start_sample) >= (RING_LEN - 8U)) {
        flags |= FLAG_OVERRUN;
    }

    /* Copy N_TOTAL interleaved pairs into dedicated TX buffer */
    for (uint32_t i = 0; i < N_TOTAL; ++i) {
        uint32_t raw = g_ring[(start_sample + i) & RING_MASK];
        int16_t s1   = (int16_t)(raw & 0x0FFFU);
        int16_t s2   = (int16_t)((raw >> 16) & 0x0FFFU);
        if (s1 <= 0 || s1 >= 4095) flags |= FLAG_CLIP1;
        if (s2 <= 0 || s2 >= 4095) flags |= FLAG_CLIP2;
        g_tx_samples[2U * i]      = s1;
        g_tx_samples[2U * i + 1U] = s2;
    }

    /* Verify DMA did not wrap over start_sample during copy */
    update_sample_counter();
    if ((g_total_samples - start_sample) >= (RING_LEN - 4U)) {
        flags |= FLAG_OVERRUN;
    }

    g_seq++;
    rkv1_hdr_t hdr;
    hdr.magic[0] = 'R';
    hdr.magic[1] = 'K';
    hdr.magic[2] = 'V';
    hdr.magic[3] = '1';
    hdr.version  = 1U;
    hdr.flags    = flags;
    hdr.seq      = g_seq;
    hdr.fs_hz    = FS_HZ;
    hdr.n_pre    = N_PRE;
    hdr.n_post   = N_POST;
    hdr.tick_us  = g_trig_tick_us;
    hdr.counter0 = start_sample;

    uint32_t crc = 0;
    crc = crc32_update(crc, (const uint8_t *)&hdr, sizeof(hdr));
    crc = crc32_update(crc, (const uint8_t *)g_tx_samples, sizeof(g_tx_samples));

    HAL_UART_Transmit(&huart1, (uint8_t *)&hdr, sizeof(hdr), 200);
    HAL_UART_Transmit(&huart1, (uint8_t *)g_tx_samples, sizeof(g_tx_samples), 500);
    HAL_UART_Transmit(&huart1, (uint8_t *)&crc, sizeof(crc), 100);
}

/* ---- Process a completed UART text command ---- */
static void handle_command(const char *cmd) {
    if (strcmp(cmd, "ARM") == 0) {
        compute_baseline();
        g_scan_sample = g_total_samples;
        g_trig_flags  = 0;
        g_state       = STATE_ARMED;
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_13, GPIO_PIN_RESET); /* LED ON */
    } else if (strcmp(cmd, "TRIG") == 0) {
        update_sample_counter();
        g_trig_sample  = g_total_samples;
        g_trig_tick_us = micros();
        g_trig_flags   = 0;
        g_state        = STATE_POST_CAPTURE;
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_13, GPIO_PIN_RESET); /* LED ON */
    } else if (strcmp(cmd, "PWM1") == 0) {
        HAL_TIM_PWM_Start(&htim4, TIM_CHANNEL_1);
    } else if (strcmp(cmd, "PWM0") == 0) {
        HAL_TIM_PWM_Stop(&htim4, TIM_CHANNEL_1);
    } else if (strncmp(cmd, "THR ", 4) == 0) {
        int v = atoi(cmd + 4);
        if (v >= 10 && v <= 1500) {
            g_thresh = v;
        }
    } else if (strcmp(cmd, "PING") == 0) {
        const char msg[] = "PONG RKV1\n";
        HAL_UART_Transmit(&huart1, (uint8_t *)msg, sizeof(msg) - 1U, 100);
    }
}

/* ---- Poll UART RX non-blocking ---- */
static void poll_uart_rx(void) {
    while (__HAL_UART_GET_FLAG(&huart1, UART_FLAG_RXNE)) {
        char ch = (char)(USART1->DR & 0xFFU);
        if (ch == '\r' || ch == '\n') {
            if (g_cmd_len > 0) {
                g_cmd_buf[g_cmd_len] = '\0';
                handle_command(g_cmd_buf);
                g_cmd_len = 0;
            }
        } else if (g_cmd_len < (sizeof(g_cmd_buf) - 1U)) {
            g_cmd_buf[g_cmd_len++] = ch;
        }
    }
    /* Clear any RX overrun flag so UART never stalls */
    if (__HAL_UART_GET_FLAG(&huart1, UART_FLAG_ORE)) {
        volatile uint32_t tmp = USART1->SR;
        tmp = USART1->DR;
        (void)tmp;
    }
}

int main(void) {
    HAL_Init();
    SystemClock_Config();
    dwt_init();
    GPIO_Init();
    USART1_Init();
    TIM3_Init();
    TIM4_PWM_Init();
    DualADC_DMA_Init();

    /* Wait until ring buffer has at least N_PRE samples (~25 ms) */
    HAL_Delay(30);
    update_sample_counter();

    uint32_t last_blink = HAL_GetTick();

    while (1) {
        poll_uart_rx();
        update_sample_counter();

        if (g_state == STATE_IDLE) {
            if ((HAL_GetTick() - last_blink) >= 500U) {
                last_blink = HAL_GetTick();
                HAL_GPIO_TogglePin(GPIOC, GPIO_PIN_13);
            }
        } else if (g_state == STATE_ARMED) {
            /* Check if scanner fell behind DMA ring */
            if ((g_total_samples - g_scan_sample) >= (RING_LEN - N_PRE)) {
                g_trig_flags |= FLAG_OVERRUN;
                g_scan_sample = g_total_samples;
            }
            while (g_scan_sample < g_total_samples) {
                uint32_t raw = g_ring[g_scan_sample & RING_MASK];
                int32_t s1   = (int32_t)(raw & 0x0FFFU);
                int32_t s2   = (int32_t)((raw >> 16) & 0x0FFFU);
                int32_t d1   = s1 - g_base1; if (d1 < 0) d1 = -d1;
                int32_t d2   = s2 - g_base2; if (d2 < 0) d2 = -d2;
                if (d1 > g_thresh || d2 > g_thresh) {
                    g_trig_sample  = g_scan_sample;
                    g_trig_tick_us = micros();
                    g_state        = STATE_POST_CAPTURE;
                    break;
                }
                g_scan_sample++;
            }
        } else if (g_state == STATE_POST_CAPTURE) {
            /* Wait until N_POST samples (including trigger sample at t=0) are collected */
            if ((g_total_samples - g_trig_sample) >= N_POST) {
                send_rkv1_frame();
                g_state = STATE_IDLE;
                HAL_GPIO_WritePin(GPIOC, GPIO_PIN_13, GPIO_PIN_SET); /* LED OFF */
            }
        }
    }
}
