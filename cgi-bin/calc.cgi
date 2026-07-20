#!/usr/bin/env bash
# calc.cgi — Calculadora RPC con Idempotencia en Bash

set -euo pipefail

# Directorio para almacenar respuestas cacheadas (Idempotencia)
CACHE_DIR="/var/tmp/idempotency_cache"
mkdir -p "$CACHE_DIR"

# 1) Extraer parámetros de QUERY_STRING (op, a, b)
op=$(echo "${QUERY_STRING:-}" | sed -n 's/.*op=\([^&]*\).*/\1/p')
a=$(echo "${QUERY_STRING:-}" | sed -n 's/.*a=\([^&]*\).*/\1/p')
b=$(echo "${QUERY_STRING:-}" | sed -n 's/.*b=\([^&]*\).*/\1/p')

# Obtener encabezado de Idempotencia (HTTP_IDEMPOTENCY_KEY)
idempotency_key="${HTTP_IDEMPOTENCY_KEY:-}"

# 2) Verificar Idempotencia (Si ya existe la clave en cache, responder inmediatamente)
if [ -n "$idempotency_key" ]; then
    cache_file="$CACHE_DIR/${idempotency_key}.json"
    if [ -f "$cache_file" ]; then
        printf 'Content-Type: application/json; charset=UTF-8\r\n\r\n'
        cat "$cache_file"
        exit 0
    fi
fi

# 3) Validar que 'a' y 'b' sean números válidos
if ! [[ "$a" =~ ^-?[0-9]+(\.[0-9]+)?$ ]] || ! [[ "$b" =~ ^-?[0-9]+(\.[0-9]+)?$ ]]; then
    printf 'Status: 400 Bad Request\r\n'
    printf 'Content-Type: application/json; charset=UTF-8\r\n\r\n'
    echo '{"error": "Parametros invalidos o faltantes. Use a y b numericos."}'
    exit 0
fi

# 4) Ejecutar operación matemática con bc
resultado=""
case "$op" in
    sum)
        resultado=$(echo "$a + $b" | bc -l)
        ;;
    rest)
        resultado=$(echo "$a - $b" | bc -l)
        ;;
    mult)
        resultado=$(echo "$a * $b" | bc -l)
        ;;
    div)
        if [ "$b" == "0" ] || [ "$b" == "0.0" ]; then
            printf 'Status: 400 Bad Request\r\n'
            printf 'Content-Type: application/json; charset=UTF-8\r\n\r\n'
            echo '{"error": "Division por cero no permitida."}'
            exit 0
        fi
        resultado=$(echo "scale=4; $a / $b" | bc -l)
        ;;
    *)
        printf 'Status: 400 Bad Request\r\n'
        printf 'Content-Type: application/json; charset=UTF-8\r\n\r\n'
        echo '{"error": "Operacion no soportada. Use: sum, rest, mult, div."}'
        exit 0
        ;;
esac

# Formatear la respuesta JSON
json_response=$(cat <<JSON
{
  "servicio": "calculadora",
  "operacion": "$op",
  "a": $a,
  "b": $b,
  "resultado": $resultado,
  "idempotency_key": "${idempotency_key:-ninguna}"
}
JSON
)

# Guardar en cache si se proporcionó Idempotency-Key
if [ -n "$idempotency_key" ]; then
    echo "$json_response" > "$cache_file"
fi

# Devolver respuesta al cliente
printf 'Content-Type: application/json; charset=UTF-8\r\n\r\n'
echo "$json_response"
