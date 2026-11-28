# -*- coding: utf-8 -*-
{
    'name': 'Crear facturas de venta con precios actualizados',
    'version': '18.0.1.1.0',
    'category': 'Sales',
    'summary': 'Crea facturas consolidadas desde pedidos de venta usando los precios vigentes de los productos',
    'description': """
Crear facturas consolidadas desde pedidos de venta usando los precios vigentes.
================================================================================

Este módulo agrega una acción "Crear facturas (precios actualizados)" en los
pedidos de venta. Replica el flujo nativo de facturación de Odoo (incluyendo la
facturación consolidada por cliente, moneda, compañía y posición fiscal), pero
recalcula el precio unitario de cada línea de factura a partir de la tarifa
vigente del producto a la fecha actual.

Las líneas del pedido de venta no se modifican; solo el borrador de factura
refleja los precios actualizados.

Desde la 18.0.1.1.0 el botón solo lo ven los usuarios habilitados: Ajustes > Usuarios >
(usuario) > Permisos > "Ver «Crear factura (precios actualizados)»". Por defecto nadie
lo tiene.
    """,
    'depends': ['sale'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'wizard/sale_make_invoice_update_prices_views.xml',
        'views/sale_order_views.xml',
        'views/res_users_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
