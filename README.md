# Vivienda en venta en Tapia de Casariego

Informe de la oferta de pisos y casas anunciada en el concejo de Tapia de Casariego (Asturias): precio, superficie, características, cambios de precio y estadísticas de SADEI.

- `index.html`: la página del informe. Lee `data.json` al abrirse.
- `data.enc`: los datos, cifrados con contraseña (AES-256-GCM, clave derivada con PBKDF2). Es el único archivo que cambia en la actualización diaria. La página pide la contraseña y los descifra en el navegador.
- `cifrar.py`: genera `data.enc` a partir de `data.json`, que no se sube al repositorio.
- `actualizar.py`: lectura diaria de Fotocasa (precios, retiradas y posibles altas).
- `maisons.py`: contraste diario con la web de la agencia Maisons de Rêve.
- `historial.py`: guarda cada día la foto del mercado (número de viviendas y medianas) para la sección de evolución del precio.
- `sadei.py`: consulta de las tablas de SADEI para Tapia y Asturias.

## Publicación

La página se sirve con GitHub Pages desde la rama `main` (carpeta raíz).

## Límites

Los precios son de salida y proceden de los anuncios. El valor catastral de cada vivienda es un dato protegido (art. 51 de la Ley del Catastro Inmobiliario) y no se publica ni se estima. No es una tasación ni una oferta.
