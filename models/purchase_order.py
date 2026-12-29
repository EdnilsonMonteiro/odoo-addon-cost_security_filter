from markupsafe import Markup

from odoo import _, models
from odoo.tools import formatLang

# Acima disto o preço quase certamente foi digitado errado: vírgula fora do lugar, ou preço da caixa numa linha em unidade.
LIMITE = 10


class PurchaseOrderLine(models.Model):
    _inherit = "purchase.order.line"

    def _price_per_stock_unit(self):
        """Preço da linha na medida do produto, a mesma do custo: a caixa de 24 a R$ 72 sai a R$ 3."""
        self.ensure_one()
        return self.product_uom._compute_price(self.price_unit, self.product_id.uom_id)

    def _is_price_suspicious(self):
        self.ensure_one()
        cost = self.product_id.standard_price
        return cost > 0 and self._price_per_stock_unit() > cost * LIMITE


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    def button_confirm(self):
        if self.env.context.get("skip_cost_check"):
            return super().button_confirm()
        for order in self:
            lines = order.order_line.filtered(lambda line: line.product_id and line._is_price_suspicious())
            if lines:
                return order._open_cost_warning(lines)
        return super().button_confirm()

    def _open_cost_warning(self, lines):
        self.ensure_one()

        def money(value):
            return formatLang(self.env, value, currency_obj=self.currency_id)

        items = Markup()
        for line in lines:
            unit = line.product_id.uom_id.name
            typed = Markup()
            if line.product_uom != line.product_id.uom_id:
                typed = Markup("<br/>%s") % _("Digitado: %(price)s por %(unit)s", price=money(line.price_unit), unit=line.product_uom.name)
            items += Markup("<li><b>%s</b><br/>%s<br/>%s%s</li>") % (
                line.product_id.display_name,
                _("Novo: %(price)s por %(unit)s", price=money(line._price_per_stock_unit()), unit=unit),
                _("Custo atual: %(price)s por %(unit)s", price=money(line.product_id.standard_price), unit=unit),
                typed,
            )
        return {
            "name": _("Aviso de preço excessivo"),
            "type": "ir.actions.act_window",
            "res_model": "cost.confirmation.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_message": Markup("<p>%s</p><ul>%s</ul><p>%s</p>") % (
                    _("O preço destes produtos passa de %s vezes o custo atual:", LIMITE),
                    items,
                    _("Deseja confirmar mesmo assim?"),
                ),
                "default_purchase_id": self.id,
            },
        }
