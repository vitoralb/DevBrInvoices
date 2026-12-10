"""Read-only payroll API for SuperCarteira (the owner's personal finance app).

GET /api/v1/payroll/?since=YYYY-MM  ->  the company identity and, per consolidated month, the official pró-labore (gross, INSS,
IRRF, net), the DAS and the eSocial state. Authenticated by a static bearer token (`SUPERCARTEIRA_API_TOKEN`); without the
setting the endpoint does not exist (404). No write access, no client or invoice data."""
from __future__ import annotations

import hmac
from datetime import date
from decimal import Decimal

from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_GET

from .models import CompanySettings, MonthlyConsolidation
from core.utils.rounding import round_money


def _money(value) -> str:
    return str(round_money(value or Decimal("0")))


def _authorized(request) -> bool:
    token = getattr(settings, "SUPERCARTEIRA_API_TOKEN", "")
    header = request.headers.get("Authorization", "")
    if not token or not header.startswith("Bearer "):
        return False
    return hmac.compare_digest(header[7:].strip().encode(), token.encode())


def _month(row: MonthlyConsolidation) -> dict:
    gross, inss, irrf = row.actual_pro_labore_paid, row.inss_tax, row.irrf_tax
    return {
        "month": row.month_year.strftime("%Y-%m"),
        "status": row.status,
        "pro_labore_gross": _money(gross),
        "inss": _money(inss),
        "irrf": _money(irrf),
        "pro_labore_net": _money((gross or 0) - (inss or 0) - (irrf or 0)),
        "das": _money(row.das_tax),
        "esocial_synced": row.esocial_synced,
        "esocial_inss": _money(row.esocial_inss_tax) if row.esocial_inss_tax is not None else None,
        "esocial_irrf": _money(row.esocial_irrf_tax) if row.esocial_irrf_tax is not None else None,
        "updated_at": row.updated_at.isoformat() if row.updated_at else None,
    }


@require_GET
def api_payroll(request):
    if not getattr(settings, "SUPERCARTEIRA_API_TOKEN", ""):
        return JsonResponse({"error": "not found"}, status=404)
    if not _authorized(request):
        return JsonResponse({"error": "unauthorized"}, status=401)
    qs = MonthlyConsolidation.objects.order_by("month_year")
    since = request.GET.get("since")
    if since:
        try:
            year, month = (int(x) for x in since.split("-"))
            qs = qs.filter(month_year__gte=date(year, month, 1))
        except ValueError:
            return JsonResponse({"error": "since must be YYYY-MM"}, status=400)
    company = CompanySettings.load()
    return JsonResponse({
        "company": {"name": company.company_name, "cnpj": company.cnpj} if company else None,
        "months": [_month(r) for r in qs],
    })
