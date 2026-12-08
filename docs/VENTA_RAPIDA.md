# Venta rápida: actualización de la app existente

- **Ventas cobradas:** botones para productos frecuentes cuando están en el catálogo;
  para cualquier otro producto, buscador sobre el mismo catálogo. En **Budines por
  gusto** la presentación inicial es Entero, si existe, con Porción como opción.
- Fecha de hoy y una unidad de forma inicial. Fecha, descuento y producto adicional
  quedan en **Más opciones**. La promo anterior de café y budín sigue disponible.
- Un combo puntual registra un solo cobro, con los dos componentes detallados y el
  costo directo de ambos. Como antes, el ranking por producto agrupa esa fila por
  el producto principal. Este cambio no crea una biblioteca de promos guardadas.
- El historial abre bajo demanda para no consultarlo cada vez que se toca un producto.
- En **Productos y recetas**, las presentaciones menos usadas quedan agrupadas; el
  precio y la receta/insumos siguen formando parte del alta.
- El resumen muestra primero ventas, cobros y saldo; el total combinado sigue
  disponible por separado. No cambia ningún cálculo contable.
- Sin migraciones, cambios de autenticación ni actualizaciones del historial.
  Las cuentas por cobrar se siguen gestionando por su pantalla habitual.

## Prueba y salida

Ejecutar `python -m unittest discover -s tests` con las dependencias del proyecto.
La prueba de caja usa un cliente simulado; no se debe registrar una venta ficticia
en producción. Para la comprobación tras el despliegue, abrir Ventas cobradas y
seleccionar un producto sin guardar, y abrir Cuentas por cobrar e Historial. Para
volver atrás, revertir el commit de esta actualización sin restaurar la base.
