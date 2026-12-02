# Programación semanal BEOK/Tuya en Home Assistant

Este repositorio reúne una **propuesta de investigación y contribución a la integración oficial de Tuya**. Sirve para revisar el formato de los horarios y preparar su posible incorporación a Home Assistant.

**Todavía no es una integración instalable.** No añade entidades, servicios ni tarjetas a Home Assistant.

## Qué incluye

- Un codificador y decodificador en Python, `beok_codec.py`, que transforma los datos RAW de cada día en seis tramos de hora y temperatura, y viceversa.
- Documentación del formato observado y de los siete datapoints semanales.
- **8 pruebas sintéticas**, con datos inventados para comprobar el código sin conectarse a dispositivos.
- Una propuesta de trabajo para los mantenedores de Tuya y Home Assistant.

El alcance inicial comprende estos dos perfiles de producto BEOK/Tuya:

- `if6pqia2gbtvqa6l`
- `wb5zvenpm04lf9xd`

La compatibilidad con otros perfiles o versiones de firmware requiere una comprobación independiente.

## Qué se ha comprobado

En pruebas privadas se recibieron programas reales mediante MQTT de Tuya oficial, después de que el prototipo añadiera los mapeos RAW que faltaban. También se verificó la edición en ambos productos y la copia entre días en uno de ellos.

Esas escrituras utilizaron una ruta de nube alternativa mediante un cliente LocalTuya existente. **La escritura de horarios mediante el SDK oficial de Tuya sigue sin verificarse.** El funcionamiento del prototipo no demuestra que esa ruta oficial esté disponible.

El codec comprueba el formato y que los valores puedan representarse correctamente. Los límites de temperatura permitidos por cada termostato deberán validarse en la futura integración.

## Cómo revisar las pruebas

Desde la carpeta del repositorio:

```sh
python -m unittest discover -s tests -v
```

Estas pruebas comprueban codificación, decodificación, edición, copia y rechazo de datos incorrectos. No envían órdenes a termostatos.

## Próximos pasos

Se propone revisar el codec y los mapeos en `tuya-device-handlers`, acordar la representación y las acciones en Home Assistant Core, y verificar el transporte oficial antes de incorporar escrituras.

La tarjeta visual del panel se desarrolla por separado: el soporte de horarios debería poder utilizarse también desde automatizaciones y otros clientes.

Más información:

- [Descripción técnica en inglés](README.md).
- [Propuesta para los mantenedores](UPSTREAM_PROPOSAL.md).

El material público excluye identidades de dispositivos, cuentas, horarios privados y capturas de la instalación utilizada para investigar.

## Participación y revisión técnica

El titular de esta cuenta aportó las necesidades, el contexto de los dispositivos, ejemplos de la interfaz y comentarios que guiaron el prototipo. Comparte los resultados como usuario de los termostatos; no se presenta como programador, mantenedor técnico ni revisor del código.

ChatGPT generó el código de referencia, las pruebas y la documentación técnica, y ejecutó las comprobaciones documentadas con las herramientas disponibles. Todavía no se ha realizado una revisión independiente por una persona con conocimientos de programación. Superar las pruebas sintéticas no convierte este código en una integración oficial terminada.

El proyecto se comparte para que otras personas puedan examinar y aprovechar los hallazgos. Siguen pendientes la revisión técnica humana, la adaptación a la conexión oficial de Tuya y la participación de un mantenedor técnico. La propuesta aún no se ha enviado a Home Assistant: su [política de contribución](https://contributors.home-assistant.io/start/ai-policy/) exige revisión y comprensión humana antes del envío.
