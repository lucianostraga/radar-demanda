# Radar de demanda

Herramienta de uso interno para un solo vendedor de Argentina. Consulta la API oficial de Mercado Libre para decidir qué productos fabricar.

## Qué consulta

- Lo más buscado, general y por categoría
- Los más vendidos por categoría
- Fichas del catálogo
- Comisiones por precio de venta
- Los pedidos de la propia cuenta

Hoy solo lee datos. Más adelante se usará para gestionar las publicaciones y ventas de esa misma cuenta.

## Cómo funciona

1. `conectar.py` pide autorización con OAuth y PKCE.
2. `probar.py` recorre las categorías principales y muestra qué datos están disponibles.

Las credenciales quedan en un archivo local que solo puede leer el usuario de la computadora. No se incluyen en este repositorio.

Requiere Python 3. No usa bibliotecas externas.
