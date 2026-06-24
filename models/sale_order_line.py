# -*- coding: utf-8 -*-
from odoo import fields, models


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    def _prepare_invoice_line(self, **optional_values):
        """Prepare invoice line values, updating the unit price when requested.

        When the context key ``sale_invoice_update_prices`` is set, the unit
        price is recomputed from the order's pricelist using today's date.
        Discounts, taxes and other line data are kept unchanged.
        """
        res = super()._prepare_invoice_line(**optional_values)
        if self.env.context.get('sale_invoice_update_prices'):
            res['price_unit'] = self._get_invoice_price_unit()
        return res

    def _get_invoice_price_unit(self):
        """Return the unit price for the invoice line using the current pricelist.

        The price is computed for the quantity to invoice, using the order's
        pricelist and today's date. Taxes included in the price are handled
        consistently with the native sale flow.

        Lines that are not regular product lines (sections, notes, down payments,
        combo products) keep their original sale order price.
        """
        self.ensure_one()
        if (
            self.display_type
            or self.is_downpayment
            or not self.product_id
            or self.product_id.type == 'combo'
        ):
            return self.price_unit

        pricelist = self.order_id.pricelist_id
        if not pricelist:
            return self.price_unit

        line = self.with_company(self.company_id)
        price = pricelist._get_product_price(
            self.product_id.with_context(**line._get_product_price_context()),
            quantity=self.qty_to_invoice or 1.0,
            uom=self.product_uom,
            date=fields.Date.context_today(self),
            currency=self.currency_id,
        )

        product_taxes = self.product_id.taxes_id._filter_taxes_by_company(self.company_id)
        return self.product_id._get_tax_included_unit_price_from_price(
            price,
            product_taxes=product_taxes,
            fiscal_position=self.order_id.fiscal_position_id,
        )
