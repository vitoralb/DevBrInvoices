from datetime import date
from decimal import Decimal

from django.test import TestCase, override_settings

from core.models import MonthlyConsolidation

TOKEN = "test-token-123"


@override_settings(SUPERCARTEIRA_API_TOKEN=TOKEN)
class PayrollApiTests(TestCase):
    def setUp(self):
        MonthlyConsolidation.objects.create(
            month_year=date(2026, 1, 1), actual_pro_labore_paid=Decimal("10000.00"),
            inss_tax=Decimal("1000.00"), irrf_tax=Decimal("1500.00"), das_tax=Decimal("600.00"),
            status=MonthlyConsolidation.Status.CONSOLIDATED,
        )
        MonthlyConsolidation.objects.create(
            month_year=date(2026, 2, 1), actual_pro_labore_paid=Decimal("8000.00"),
            inss_tax=Decimal("880.00"), irrf_tax=Decimal("1000.00"),
        )

    def get(self, url="/api/v1/payroll/", token=TOKEN):
        headers = {"HTTP_AUTHORIZATION": f"Bearer {token}"} if token else {}
        return self.client.get(url, **headers)

    def test_returns_net_pro_labore_per_month(self):
        r = self.get()
        self.assertEqual(r.status_code, 200)
        months = r.json()["months"]
        self.assertEqual([m["month"] for m in months], ["2026-01", "2026-02"])
        self.assertEqual(months[0]["pro_labore_net"], "7500.00")
        self.assertEqual(months[0]["das"], "600.00")
        self.assertEqual(months[1]["status"], "OUTDATED")

    def test_since_filters_months(self):
        self.assertEqual([m["month"] for m in self.get("/api/v1/payroll/?since=2026-02").json()["months"]], ["2026-02"])
        self.assertEqual(self.get("/api/v1/payroll/?since=bad").status_code, 400)

    def test_wrong_or_missing_token_is_rejected(self):
        self.assertEqual(self.get(token="nope").status_code, 401)
        self.assertEqual(self.get(token=None).status_code, 401)

    @override_settings(SUPERCARTEIRA_API_TOKEN="")
    def test_disabled_without_a_token_setting(self):
        self.assertEqual(self.get().status_code, 404)

    def test_only_get(self):
        r = self.client.post("/api/v1/payroll/", HTTP_AUTHORIZATION=f"Bearer {TOKEN}")
        self.assertEqual(r.status_code, 405)
