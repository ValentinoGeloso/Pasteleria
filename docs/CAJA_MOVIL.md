# Caja móvil: actualización incremental

1. En **Ventas cobradas**, tocar un nombre visible en la parte superior. Cuando el
   producto está disponible, los atajos priorizan café grande, alfajores de
   maicena, un budín y scones. Los nombres y precios vienen del catálogo existente.
2. **Guardar venta** muestra el total junto al botón. Si es una sola unidad,
   esos son los únicos dos toques. Si cambia la cantidad, usar **−** o **+**.
3. Para otros productos, abrir **Buscar o ver todos los productos**: se pueden
   tocar nombres o filtrar por nombre. Los budines empiezan en entero cuando
   existe; **Cambiar a porción** está en el mismo comprobante.
4. Para otros gustos/presentaciones, descuentos, fecha o combos, abrir **Venta
   con más opciones**. Las ventas a cuenta se siguen cargando por su pantalla.
5. Al confirmar se limpia la selección rápida para evitar volver a guardar la
   misma venta por un toque adicional. Si falla la confirmación, revisar el
   historial antes de volver a intentar.

El precio, costo directo y margen se guardan con la misma estructura de
`ventas`. No hay migraciones, cambios de autenticación ni modificaciones al
catálogo. Pruebas de regresión: `python -m unittest discover -s tests`.
