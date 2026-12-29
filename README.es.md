# 3ds-unlimited-daily-coins

[English](README.md)

Un pequeño parche para Luma3DS que quita el límite de 10 monedas de juego al día. Sigues ganando 1 moneda por cada 100 pasos, de forma automática y sin abrir ninguna app.

El máximo de 300 monedas guardadas no cambia.

## Compatibilidad

| HOME Menu | ID del título | Estado |
|---|---|---|
| Europa, 11.17 | `0004003000009802` | Funciona en una consola real |
| Otras regiones o versiones | | Sin probar. No uses el `code.ips` incluido; [crea el tuyo](#crear-el-parche) |

Necesitas una consola de la familia 3DS o 2DS con [Luma3DS](https://github.com/LumaTeam/Luma3DS).

## Instalar

1. Haz una copia de la NAND con GodMode9 si no tienes una reciente.
2. Copia la carpeta `luma` en la raíz de la SD. El parche debe quedar en `/luma/titles/0004003000009802/code.ips`. Si ya hay un `code.ips` ahí, es de otro parche del HOME Menu: no lo sustituyas, porque Luma3DS solo carga uno.
3. Enciende la consola manteniendo SELECT, activa **Enable game patching** y pulsa START para guardar.

**Antes de actualizar el sistema, borra `code.ips`.** El parche solo vale para la versión para la que se creó.

## Desinstalar

Borra `code.ips`. Si el HOME Menu no arranca, enciende la consola manteniendo SELECT, desactiva **Enable game patching** y borra después el archivo.

## Crear el parche

Necesitas Python 3 y el código de tu propio HOME Menu:

1. En GodMode9, abre `[1:] SYSNAND CTRNAND` > `title` > `00040030` > la carpeta de tu región > `content`. La carpeta es `00009802` en Europa, `00008f02` en EE. UU. y `00008202` en Japón.
2. Pulsa A sobre el `.app` más grande y elige **NCCH image options** > **Extract .code**. El archivo se guarda en `gm9/out`, en la SD.
3. Ejecuta `python3 make_patch.py <archivo>.code`.
4. Pon el `code.ips` resultante en `/luma/titles/<ID del título>/`.

Si el código no es el que espera la herramienta, no crea nada. Si funciona en otra región o versión, abre una issue para contarlo.

Los detalles técnicos y los créditos están en el [README en inglés](README.md#how-it-works). Este repositorio no contiene archivos de Nintendo; no subas los tuyos.

Sin relación con Nintendo. Úsalo bajo tu responsabilidad. [Licencia MIT](LICENSE).
