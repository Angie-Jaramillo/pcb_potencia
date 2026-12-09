#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>

#include "pico/stdlib.h"
#include "pico/stdio_usb.h"
#include "hardware/pwm.h"
#include "hardware/irq.h"

// Pines de salida
#define PIN_PWM_A 16
#define PIN_PWM_B 17

// Parámetros de la modulación
#define FRECUENCIA_PWM          20000
#define FRECUENCIA_SENOIDAL     60.0f
#define INDICE_INICIAL          0.9f

// Reloj de la Pico: 125 MHz
#define RELOJ_SISTEMA           125000000
#define PWM_TOP                 ((RELOJ_SISTEMA / FRECUENCIA_PWM) - 1)

// Tabla sinusoidal
#define TAMANO_TABLA            1024
#define PI                      3.14159265358979323846f

static int16_t tabla_senoidal[TAMANO_TABLA];

static uint numero_slice;
static uint32_t fase = 0;

static volatile uint32_t incremento_fase;
static volatile int32_t indice_modulacion_q15;

// Generación de la tabla sinusoidal
void generar_tabla_senoidal(void) {
    for (int i = 0; i < TAMANO_TABLA; i++) {
        float angulo = 2.0f * PI * i / TAMANO_TABLA;
        tabla_senoidal[i] = (int16_t)(32767.0f * sinf(angulo));
    }
}

// Configuración de la frecuencia fundamental
void establecer_frecuencia(float frecuencia) {
    if (frecuencia < 1.0f || frecuencia > 200.0f) {
        return;
    }

    incremento_fase = (uint32_t)(
        (double)frecuencia * 4294967296.0 / FRECUENCIA_PWM
    );
}

// Actualización del índice de modulación
void establecer_modulacion(float indice) {
    indice_modulacion_q15 = (int32_t)(indice * 32767.0f);
}

// Interrupción ejecutada a 20 kHz
void __isr interrupcion_pwm(void) {
    pwm_clear_irq(numero_slice);

    // Actualizar fase de la sinusoidal
    fase += incremento_fase;

    // Consultar la tabla
    uint32_t posicion = fase >> 22;
    int32_t seno = tabla_senoidal[posicion];

    // Aplicar el índice de modulación
    int32_t referencia = (seno * indice_modulacion_q15) >> 15;

    // Calcular el valor de comparación PWM
    uint16_t nivel = (uint16_t)(
        ((uint32_t)(PWM_TOP + 1) * (32768 + referencia)) >> 16
    );

    // Actualizar las dos salidas complementarias
    pwm_set_both_levels(numero_slice, nivel, nivel);
}

// Configuración del periférico PWM
void configurar_pwm(void) {
    gpio_set_function(PIN_PWM_A, GPIO_FUNC_PWM);
    gpio_set_function(PIN_PWM_B, GPIO_FUNC_PWM);

    numero_slice = pwm_gpio_to_slice_num(PIN_PWM_A);

    pwm_config configuracion = pwm_get_default_config();

    pwm_config_set_clkdiv(&configuracion, 1.0f);
    pwm_config_set_wrap(&configuracion, PWM_TOP);
    pwm_config_set_phase_correct(&configuracion, false);

    // Canal A normal, canal B invertido
    pwm_config_set_output_polarity(&configuracion, false, true);

    pwm_init(numero_slice, &configuracion, false);

    uint16_t nivel_inicial = (PWM_TOP + 1) / 2;
    pwm_set_both_levels(numero_slice, nivel_inicial, nivel_inicial);

    pwm_clear_irq(numero_slice);
    pwm_set_irq_enabled(numero_slice, true);

    irq_set_exclusive_handler(PWM_IRQ_WRAP, interrupcion_pwm);
    irq_set_enabled(PWM_IRQ_WRAP, true);

    pwm_set_enabled(numero_slice, true);
}

// Procesar el valor recibido por serial
void procesar_comando(char *comando) {
    char *fin;
    float valor;

    // Saltar espacios iniciales
    while (*comando == ' ' || *comando == '\t') {
        comando++;
    }

    // Determinar qué parámetro modificar
    char tipo = 'm';  // Por defecto modifica la modulación

    if (comando[0] == 'f' || comando[0] == 'F' ||
        comando[0] == 'm' || comando[0] == 'M') {

        tipo = comando[0];
        comando++;

        // Permitir comandos como "f 60" o "f=60"
        while (*comando == ' ' || *comando == '\t' || *comando == '=') {
            comando++;
        }
    }

    // Convertir el valor recibido
    valor = strtof(comando, &fin);

    while (*fin == ' ' || *fin == '\t') {
        fin++;
    }

    if (fin == comando || *fin != '\0' || !isfinite(valor)) {
        printf("Error: comando no valido.\r\n");
        return;
    }

    // Cambiar frecuencia fundamental
    if (tipo == 'f' || tipo == 'F') {

        if (valor < 1.0f || valor > 200.0f) {
            printf("Error: frecuencia entre 1 y 200 Hz.\r\n");
            return;
        }

        establecer_frecuencia(valor);

        uint32_t centesimas = (uint32_t)(valor * 100.0f + 0.5f);

        printf("Frecuencia actualizada: %lu.%02lu Hz\r\n",
               (unsigned long)(centesimas / 100),
               (unsigned long)(centesimas % 100));
    }

    // Cambiar índice de modulación
    else {

        if (valor < 0.0f || valor > 0.95f) {
            printf("Error: modulacion entre 0 y 0.95.\r\n");
            return;
        }

        establecer_modulacion(valor);

        uint32_t milesimas = (uint32_t)(valor * 1000.0f + 0.5f);

        printf("Modulacion actualizada: %lu.%03lu\r\n",
               (unsigned long)(milesimas / 1000),
               (unsigned long)(milesimas % 1000));
    }
}

int main(void) {
    stdio_init_all();

    generar_tabla_senoidal();

    establecer_frecuencia(FRECUENCIA_SENOIDAL);
    establecer_modulacion(INDICE_INICIAL);

    configurar_pwm();

    char comando[32];
    uint8_t posicion = 0;
    bool conexion_anterior = false;

    while (true) {
        bool conectado = stdio_usb_connected();

        // Mostrar instrucciones al conectar el monitor serial
        if (conectado && !conexion_anterior) {
            printf("\r\n=== CONTROL SPWM ===\r\n");
            printf("Frecuencia inicial: 60 Hz\r\n");
            printf("Indice de modulacion inicial: 0.9\r\n");
            printf("Frecuencia PWM: 20 kHz\r\n");
            printf("\r\nComandos disponibles:\r\n");
            printf("f 60   -> Cambiar frecuencia fundamental\r\n");
            printf("m 0.9  -> Cambiar indice de modulacion\r\n");
            printf("\r\nRangos:\r\n");
            printf("Frecuencia: 1 - 200 Hz\r\n");
            printf("Modulacion: 0 - 0.95\r\n");
        }

        conexion_anterior = conectado;

        // Leer caracteres sin bloquear
        int caracter = getchar_timeout_us(0);

        if (caracter != PICO_ERROR_TIMEOUT) {
            if (caracter == '\n' || caracter == '\r') {
                if (posicion > 0) {
                    comando[posicion] = '\0';
                    procesar_comando(comando);
                    posicion = 0;
                }
            }
            else if (posicion < sizeof(comando) - 1) {
                comando[posicion++] = (char)caracter;
            }
            else {
                posicion = 0;
                printf("Error: comando demasiado largo.\r\n");
            }
        }

        sleep_ms(1);
    }
}