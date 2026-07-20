
# Práctica 1: Procedimientos Remotos vía CGI y Nginx (ESIME)

Este repositorio contiene la implementación de servicios RPC utilizando scripts en Bash servidos mediante Nginx y fcgiwrap.

## Contenido
- cgi-bin/saludo.cgi: Procedimiento remoto demostrativo (GET/POST, Text/JSON).
- cgi-bin/calc.cgi: Calculadora RPC multi-operación con soporte de Idempotencia (Idempotency-Key).
- nginx-snippets/rpc-cgi.conf: Configuración de la ruta /rpc/ y conexión al socket Unix de fcgiwrap.

## Requisitos
- Ubuntu Server
- Nginx & fcgiwrap
- jq & bc
