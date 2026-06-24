# -*- coding: utf-8 -*-
from odoo.fields import Command
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestSaleInvoiceUpdatePrices(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.partner = cls.env['res.partner'].create({
            'name': 'Test Partner Update Prices',
            'company_id': False,
        })
        cls.product = cls.env['product.product'].create({
            'name': 'Test Product Update Prices',
            'type': 'service',
            'invoice_policy': 'order',
            'list_price': 100.0,
            'taxes_id': [Command.clear()],
            'supplier_taxes_id': [Command.clear()],
        })
        cls.pricelist = cls.env['product.pricelist'].create({
            'name': 'Test Pricelist Update Prices',
            'currency_id': cls.company.currency_id.id,
            'company_id': False,
            'item_ids': [
                Command.create({
                    'applied_on': '1_product',
                    'product_tmpl_id': cls.product.product_tmpl_id.id,
                    'fixed_price': 100.0,
                }),
            ],
        })

    def _create_sale_order(self, partner, product, qty):
        return self.env['sale.order'].with_context(
            mail_notrack=True,
            mail_create_nolog=True,
        ).create({
            'partner_id': partner.id,
            'partner_invoice_id': partner.id,
            'partner_shipping_id': partner.id,
            'pricelist_id': self.pricelist.id,
            'order_line': [
                Command.create({
                    'product_id': product.id,
                    'product_uom_qty': qty,
                }),
            ],
        })

    def _create_invoice_with_updated_prices(self, sale_orders):
        wizard = self.env['sale.make.invoice.update.prices'].with_context(
            active_ids=sale_orders.ids,
            active_model='sale.order',
        ).create({
            'sale_order_ids': [Command.set(sale_orders.ids)],
            'deduct_down_payments': False,
        })
        return self.env['account.move'].browse(wizard.create_invoices()['res_id'])

    def test_invoice_price_is_updated(self):
        """Invoice line price must reflect the current pricelist, not the SO price."""
        so = self._create_sale_order(self.partner, self.product, 2.0)
        so.action_confirm()

        self.assertEqual(so.order_line.price_unit, 100.0)

        # Change the pricelist price before invoicing.
        self.pricelist.item_ids.write({'fixed_price': 150.0})

        invoice = self._create_invoice_with_updated_prices(so)

        self.assertEqual(invoice.state, 'draft')
        self.assertEqual(len(invoice.invoice_line_ids), 1)
        self.assertEqual(invoice.invoice_line_ids.price_unit, 150.0)
        self.assertEqual(invoice.invoice_line_ids.quantity, 2.0)

    def test_consolidated_invoicing(self):
        """Orders from the same partner must be consolidated in one invoice."""
        so_1 = self._create_sale_order(self.partner, self.product, 1.0)
        so_2 = self._create_sale_order(self.partner, self.product, 1.0)
        (so_1 | so_2).action_confirm()

        self.pricelist.item_ids.write({'fixed_price': 120.0})

        invoice = self._create_invoice_with_updated_prices(so_1 | so_2)

        self.assertEqual(len(invoice), 1)
        self.assertEqual(len(invoice.invoice_line_ids), 2)
        self.assertTrue(all(line.price_unit == 120.0 for line in invoice.invoice_line_ids))
