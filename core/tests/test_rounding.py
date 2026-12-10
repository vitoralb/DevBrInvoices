import ast
from datetime import date
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from dateutil.relativedelta import relativedelta
from django.conf import settings
from django.test import SimpleTestCase, TestCase

from core.models import (
    Client,
    CompanySettings,
    Invoice,
    InvoiceItem,
    InvoiceTemplate,
    InvoiceTemplateItem,
    MonthlyConsolidation,
    NotaFiscal,
)
from core.services import (
    _prepare_nf_data,
    calculate_ideal_pro_labore,
    calculate_inss,
    calculate_irrf,
    consolidate_month,
)
from core.utils.formatters import format_money_pt_br
from core.utils.rounding import (
    RFB_ROUNDING_MODE,
    round_decimal,
    round_money,
    to_cents_int,
)
from utils.taxes.simples_nacional import _calculate_inss_exact


class CentralRoundingPolicyTests(SimpleTestCase):
    def test_round_money_and_round_decimal_use_half_even(self):
        # 2dp ABNT NBR 5891 / RFB ArredondamentoUtils ties-to-even
        self.assertEqual(round_money(Decimal("0.005")), Decimal("0.00"))
        self.assertEqual(round_money(Decimal("0.015")), Decimal("0.02"))
        self.assertEqual(round_money(Decimal("0.025")), Decimal("0.02"))
        self.assertEqual(round_money(Decimal("0.035")), Decimal("0.04"))
        self.assertEqual(round_money(None), Decimal("0.00"))

        # 4dp ties-to-even (exchange rates & fractions)
        self.assertEqual(round_decimal(Decimal("5.12345"), 4), Decimal("5.1234"))
        self.assertEqual(round_decimal(Decimal("5.12355"), 4), Decimal("5.1236"))

        # Cents conversion & pt-BR formatting honor HALF_EVEN
        self.assertEqual(to_cents_int("10.005"), 1000)
        self.assertEqual(to_cents_int("10.015"), 1002)
        self.assertEqual(format_money_pt_br(Decimal("1234.565")), "1.234,56")
        self.assertEqual(format_money_pt_br(Decimal("1234.575")), "1.234,58")

    def test_no_round_half_up_or_stray_quantize_outside_rounding_module(self):
        root = Path(settings.BASE_DIR)
        excluded_dirs = {"migrations", "tests", "schemas", "schemas_v1", "xsd", "api", "__pycache__"}
        offending_half_up = []
        offending_quantize = []

        for base_dir in (root / "core", root / "utils"):
            for py_file in sorted(base_dir.rglob("*.py")):
                if any(part in excluded_dirs for part in py_file.parts):
                    continue
                if py_file == root / "core" / "utils" / "rounding.py":
                    continue
                source = py_file.read_text(encoding="utf-8")
                if "ROUND_HALF_UP" in source:
                    offending_half_up.append(str(py_file.relative_to(root)))
                tree = ast.parse(source)
                for node in ast.walk(tree):
                    if isinstance(node, ast.Attribute) and node.attr == "quantize":
                        offending_quantize.append(f"{py_file.relative_to(root)}:{node.lineno}")

        self.assertEqual(offending_half_up, [])
        self.assertEqual(offending_quantize, [])
        self.assertEqual(RFB_ROUNDING_MODE, "ROUND_HALF_EVEN")


class EntityAndTaxExactIntermediateRoundingTests(TestCase):
    def setUp(self):
        self.company = CompanySettings.objects.create(
            company_name="Empresa Teste Ltda",
            cnpj="12.345.678/0001-95",
            opening_date=date(2025, 1, 1),
            inscricao_municipal="123456",
            email="financeiro@synthetic.local",
            next_document_number=1,
            document_series="1",
        )
        self.client_obj = Client.objects.create(
            name="Foreign Test Client LLC",
            address_country_code="US",
            address_neighborhood="Downtown",
            address_city="New York",
        )

    def test_invoice_item_rounding_and_exact_totals(self):
        invoice = Invoice.objects.create(
            client=self.client_obj,
            invoice_number="INV-ROUND-1",
            issue_date=date(2026, 10, 1),
            currency="USD",
            exchange_rate_to_brl=Decimal("5.0005"),
        )
        # Empty invoice total_foreign returns Decimal("0.00")
        self.assertEqual(invoice.total_foreign, Decimal("0.00"))

        # 0.33 * 10.015 = 3.30495 -> wait: unit price is 2dp, use fractional qty:
        # 1.25 * 10.02 = 12.525 -> HALF_EVEN rounds to 12.52
        item1 = InvoiceItem.objects.create(
            invoice=invoice,
            description="Consulting A",
            quantity=Decimal("1.25"),
            unit_price_foreign=Decimal("10.02"),
        )
        # 1.25 * 10.06 = 12.575 -> HALF_EVEN rounds to 12.58
        item2 = InvoiceItem.objects.create(
            invoice=invoice,
            description="Consulting B",
            quantity=Decimal("1.25"),
            unit_price_foreign=Decimal("10.06"),
        )
        self.assertEqual(item1.total_price_foreign, Decimal("12.52"))
        self.assertEqual(item2.total_price_foreign, Decimal("12.58"))
        # Invoice total_foreign is exact sum of rounded item totals
        self.assertEqual(invoice.total_foreign, Decimal("25.10"))
        # 25.10 * 5.0005 = 125.51255 -> 125.51 (HALF_EVEN)
        self.assertEqual(invoice.total_brl, Decimal("125.51"))

        tmpl = InvoiceTemplate.objects.create(
            name="Rounding Template",
            codigo_tributacao_nacional="010101",
            codigo_nbs="115029000",
        )
        tmpl_item = InvoiceTemplateItem.objects.create(
            template=tmpl,
            description="Template line",
            quantity=Decimal("1.25"),
            unit_price_foreign=Decimal("10.02"),
        )
        self.assertEqual(tmpl_item.total_price_foreign, Decimal("12.52"))

        # _prepare_nf_data rounds BRL once via HALF_EVEN
        invoice2 = Invoice.objects.create(
            client=self.client_obj,
            invoice_number="INV-ROUND-2",
            issue_date=date(2026, 10, 1),
            currency="USD",
            exchange_rate_to_brl=Decimal("5.0050"),
        )
        InvoiceItem.objects.create(
            invoice=invoice2,
            description="Even midpoint check",
            quantity=Decimal("1.00"),
            unit_price_foreign=Decimal("1.00"),
        )
        # 1.00 * 5.0050 = 5.005 -> HALF_EVEN -> 5.00
        self.assertEqual(invoice2.total_brl, Decimal("5.00"))
        amount_brl, _, _ = _prepare_nf_data(invoice2)
        self.assertEqual(amount_brl, Decimal("5.00"))

    def test_fator_r_threshold_uses_unrounded_value_in_consolidation(self):
        target_month = date(2026, 6, 1)
        # Configure 12 trailing months with revenue = 10,000.00 each (RBT12 = 120,000.00)
        # and total payroll = 33,595.20 -> exact Fator R = 27.996%
        # Rounded to 2dp it displays as 28.00%, but unrounded is < 28% so Annex MUST be ANNEX_V!
        for i in range(1, 13):
            m = target_month - relativedelta(months=i)
            pl = Decimal("2799.60")
            MonthlyConsolidation.objects.create(
                month_year=m,
                total_revenue_export=Decimal("10000.00"),
                total_revenue_internal=Decimal("0.00"),
                actual_pro_labore_paid=pl,
                status="CONSOLIDATED",
            )

        NotaFiscal.objects.create(
            nf_number="NF-FATOR-THRESHOLD",
            issue_date=target_month,
            amount_brl=Decimal("10000.00"),
            is_export=True,
            description="Software consulting",
        )

        cons = consolidate_month(target_month)
        self.assertEqual(cons.fator_r_ratio, Decimal("28.00"))
        self.assertEqual(cons.applied_annex, "ANNEX_V")

    def test_less_than_12_active_months_keeps_exact_rbt12_until_final_assignment(self):
        # Opening date 2026-03-01 -> target 2026-10-01 has months_active = 7 (/ 7 * 12 repeats)
        self.company.opening_date = date(2026, 3, 1)
        self.company.save()
        target_month = date(2026, 10, 1)

        for i in range(1, 8):
            m = target_month - relativedelta(months=i)
            MonthlyConsolidation.objects.create(
                month_year=m,
                total_revenue_export=Decimal("10000.00"),
                total_revenue_internal=Decimal("0.00"),
                actual_pro_labore_paid=Decimal("8000.00"),
                status="CONSOLIDATED",
            )

        NotaFiscal.objects.create(
            nf_number="NF-7M",
            issue_date=target_month,
            amount_brl=Decimal("10000.00"),
            is_export=False,
            description="Domestic services",
        )

        first_past = MonthlyConsolidation.objects.order_by("month_year").first()
        first_past.total_revenue_export = Decimal("0.00")
        first_past.total_revenue_internal = Decimal("100000.00")
        first_past.save()
        # Total = 160,000 -> exact RBT12 = (160,000 / 7) * 12 = 274285.7142857... (Bracket 2)
        exact_rbt12 = (Decimal("160000.00") / Decimal("7")) * Decimal("12")
        rounded_rbt12 = round_money(exact_rbt12)
        expected_das_from_exact = round_money(
            Decimal("10000.00")
            * ((exact_rbt12 * Decimal("0.112") - Decimal("9360")) / exact_rbt12)
        )

        cons = consolidate_month(target_month)
        self.assertEqual(cons.rbt12, rounded_rbt12)
        self.assertEqual(cons.das_tax, expected_das_from_exact)

    def test_prepare_nf_data_computes_effective_rate_from_exact_das_tax(self):
        target_month = date(2026, 6, 1)
        # Give exact RBT12 = 240,000 (Bracket 2 Annex III) so nominal rate 11.2% with 9,360 deduction
        for i in range(1, 13):
            m = target_month - relativedelta(months=i)
            MonthlyConsolidation.objects.create(
                month_year=m,
                total_revenue_internal=Decimal("20000.00"),
                total_revenue_export=Decimal("0.00"),
                actual_pro_labore_paid=Decimal("6000.00"),
                status="CONSOLIDATED",
            )

        domestic_client = Client.objects.create(
            name="Domestic Test Client Ltda",
            address_country_code="BR",
            address_neighborhood="Centro",
            address_city="São Paulo",
        )
        invoice = Invoice.objects.create(
            client=domestic_client,
            invoice_number="INV-EFF-EXACT",
            issue_date=target_month,
            currency="BRL",
            exchange_rate_to_brl=Decimal("1.0000"),
        )
        InvoiceItem.objects.create(
            invoice=invoice,
            description="Service",
            quantity=Decimal("1.00"),
            unit_price_foreign=Decimal("10000.00"),
        )
        # Bracket 2: (240000 * 0.112 - 9360) / 240000 = 17520 / 240000 = 0.073 = 7.30%
        amount_brl, _, eff_rate = _prepare_nf_data(invoice)
        self.assertEqual(amount_brl, Decimal("10000.00"))
        self.assertEqual(eff_rate, Decimal("7.30"))

    def test_inss_irrf_and_ideal_pro_labore_half_even_no_intermediate_rounding(self):
        # Verify INSS exact midpoint rounding uses HALF_EVEN (not HALF_UP)
        # For 1412.50: exact 11% = 155.375 -> HALF_EVEN rounds to 155.38
        # For 1412.045 -> use integer/2dp value whose * 0.11 ends in .xx5:
        # 100.05 * 0.11 = 11.0055 (not tie); 100.50 * 0.11 = 11.055 -> HALF_EVEN -> 11.06
        # 100.40 * 0.11 = 11.044; 101.50 * 0.11 = 11.165 -> HALF_EVEN -> 11.16 (vs HALF_UP 11.17!)
        inss_tie_even_down = calculate_inss(Decimal("101.50"), date(2024, 6, 1))
        self.assertEqual(_calculate_inss_exact(Decimal("101.50"), date(2024, 6, 1)), Decimal("11.1650"))
        self.assertEqual(inss_tie_even_down, Decimal("11.16"))

        # IRRF skips intermediate rounding on base_calc and rounds final tax with HALF_EVEN
        irrf = calculate_irrf(Decimal("10000.00"), date(2024, 6, 1))
        self.assertEqual(irrf, Decimal("1618.47"))

        # Ideal pro-labore uses exact unrounded current_cpp before single final HALF_EVEN rounding
        target_month = date(2026, 8, 1)
        for i in range(1, 12):
            m = target_month - relativedelta(months=i)
            MonthlyConsolidation.objects.create(
                month_year=m,
                total_revenue_export=Decimal("10000.00"),
                actual_pro_labore_paid=Decimal("2500.00"),
                status="CONSOLIDATED",
            )
        with patch(
            "core.services.tax_calculations._calculate_simples_tax_exact",
            return_value=(Decimal("500.00"), Decimal("123.454")),
        ):
            # total_revenue = 110000 + 10000.02 = 120000.02 -> 0.28 * 120000.02 = 33600.0056
            # exact ideal_pl + 1 = 33600.0056 - 27500 - 123.454 + 1 = 5977.5516 -> HALF_EVEN -> 5977.55
            # (pre-rounding 33600.01 and 123.45 would falsely give 5977.56)
            pl = calculate_ideal_pro_labore(
                target_month, estimated_current_revenue=Decimal("10000.02")
            )
        self.assertEqual(pl, Decimal("5977.55"))
