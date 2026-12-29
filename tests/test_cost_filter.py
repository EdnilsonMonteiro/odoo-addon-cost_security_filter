from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestCostFilter(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        unit = cls.env.ref("uom.product_uom_unit")
        cls.box = cls.env["uom.uom"].create(
            {"name": "Caixa de teste", "category_id": unit.category_id.id, "uom_type": "bigger", "ratio": 24}
        )
        cls.product = cls.env["product.product"].create(
            {"name": "Cerveja <b>teste</b>", "is_storable": True, "standard_price": 3.0, "uom_id": unit.id, "uom_po_id": unit.id}
        )
        cls.partner = cls.env["res.partner"].create({"name": "Fornecedor de teste"})

    def _order(self, price, uom=None, product=None):
        product = product or self.product
        return self.env["purchase.order"].create({
            "partner_id": self.partner.id,
            "order_line": [(0, 0, {
                "product_id": product.id, "product_qty": 1, "price_unit": price,
                "product_uom": (uom or product.uom_id).id,
            })],
        })

    def test_box_price_is_compared_per_unit(self):
        order = self._order(72, self.box)  # R$ 3 por unidade: preço normal
        order.button_confirm()
        self.assertIn(order.state, ("purchase", "to approve"))

    def test_absurd_price_asks_before_confirming(self):
        for price, uom in ((72, None), (1000, self.box)):  # preço da caixa na unidade; 41,67 por unidade
            order = self._order(price, uom)
            action = order.button_confirm()
            self.assertEqual(action["res_model"], "cost.confirmation.wizard")
            self.assertEqual(order.state, "draft")
            self.assertNotIn("<b>teste</b>", action["context"]["default_message"])
            wizard = self.env["cost.confirmation.wizard"].with_context(**action["context"]).create({})
            wizard.action_confirm()
            self.assertIn(order.state, ("purchase", "to approve"))

    def test_limit_and_missing_cost(self):
        self._order(30).button_confirm()  # exatamente 10 vezes ainda passa
        no_cost = self.env["product.product"].create({"name": "Sem custo", "is_storable": True})
        order = self._order(500, product=no_cost)
        order.button_confirm()
        self.assertIn(order.state, ("purchase", "to approve"))

    def test_several_orders(self):
        good, bad = self._order(3), self._order(300)
        action = (good | bad).button_confirm()
        self.assertEqual(action["context"]["default_purchase_id"], bad.id)
        self.assertEqual((good.state, bad.state), ("draft", "draft"))
