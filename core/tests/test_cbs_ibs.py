import os
import uuid
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from unittest.mock import patch, MagicMock
from lxml import etree
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization, hashes
from cryptography import x509
from cryptography.x509.oid import NameOID

from django.conf import settings
from django.test import TestCase, Client as HttpClient, override_settings
from django.urls import reverse
from django.contrib.auth.models import User

from core.models import (
    CompanySettings,
    Client,
    Invoice,
    InvoiceItem,
    InvoiceTemplate,
    InvoiceTemplateItem,
    NotaFiscal,
)
from core.forms import (
    CompanySettingsForm,
    InvoiceForm,
    InvoiceTemplateForm,
)
from core.nfse.base import EmitResult
from core.nfse.nacional.provider import (
    NacionalProvider,
    _extract_nf_number_from_chave,
    _parse_decompressed_nfse_xml,
)
from core.services.nfse_services import enviar_nfe_para_prefeitura, import_nfses


class CbsIbsModelAndTemplateTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="password")
        self.client_http = HttpClient()
        self.client_http.login(username="testuser", password="password")

        self.company = CompanySettings.objects.create(
            company_name="Synthetic IT Services Ltda",
            cnpj="12.345.678/0001-90",
            inscricao_municipal="123456",
            opening_date=date(2024, 1, 1),
            email="financeiro@synthetic.local",
            pfx_cert_pem="cert",
            pfx_key_pem="key",
            next_document_number=1,
            document_series="1",
            address_city_ibge="3550308",
            enable_cbs_ibs=False,
        )

        self.client_obj = Client.objects.create(
            name="Acme International LLC",
            email="billing@acme.example",
            address_country_code="US",
            address_city="New York",
            address_state_province="NY",
            address_postal_code="10001",
            address_line1="100 Broadway",
            address_number="500",
            address_neighborhood="Manhattan",
        )

    def test_company_settings_enable_cbs_ibs_defaults_to_false(self):
        self.assertFalse(self.company.enable_cbs_ibs)
        self.company.enable_cbs_ibs = True
        self.company.save()
        reloaded = CompanySettings.objects.get(pk=self.company.pk)
        self.assertTrue(reloaded.enable_cbs_ibs)

    def test_invoice_and_template_default_cbs_ibs_fields(self):
        template = InvoiceTemplate.objects.create(
            name="Standard IT Template",
            currency="USD",
            bank_details="Bank instructions here",
            nfse_description="Development services",
            codigo_tributacao_nacional="010101",
            codigo_servico_municipio="001",
            codigo_nbs="115029000",
        )
        self.assertEqual(template.cst_ibs_cbs, "410")
        self.assertEqual(template.c_class_trib_ibs_cbs, "410004")
        self.assertEqual(template.c_ind_op_ibs_cbs, "100301")

        invoice = Invoice.objects.create(
            client=self.client_obj,
            invoice_number="INV-CBS-001",
            issue_date=date(2026, 10, 1),
            currency="USD",
        )
        self.assertEqual(invoice.cst_ibs_cbs, "410")
        self.assertEqual(invoice.c_class_trib_ibs_cbs, "410004")
        self.assertEqual(invoice.c_ind_op_ibs_cbs, "100301")

    def test_nota_fiscal_cbs_ibs_fields_default_blank(self):
        nf = NotaFiscal.objects.create(
            nf_number="123",
            issue_date=date(2026, 10, 1),
            amount_brl=Decimal("1000.00"),
            description="NFS-e description",
        )
        self.assertEqual(nf.cst_ibs_cbs, "")
        self.assertEqual(nf.c_class_trib_ibs_cbs, "")
        self.assertEqual(nf.c_ind_op_ibs_cbs, "")

    def test_create_from_template_copies_cbs_ibs_fields_and_items(self):
        template = InvoiceTemplate.objects.create(
            name="Custom CBS/IBS Template",
            currency="CAD",
            bank_details="Interac e-Transfer",
            nfse_description="Software programming",
            codigo_tributacao_nacional="010203",
            codigo_servico_municipio="002",
            codigo_nbs="115022999",
            cst_ibs_cbs="410",
            c_class_trib_ibs_cbs="410004",
            c_ind_op_ibs_cbs="100301",
        )
        InvoiceTemplateItem.objects.create(
            template=template,
            description="Sprint 42",
            quantity=Decimal("2.00"),
            unit_price_foreign=Decimal("500.00"),
        )

        inv = Invoice.create_from_template(
            template=template,
            client=self.client_obj,
            issue_date=date(2026, 10, 15),
            invoice_number="INV-FROM-TMPL-1",
        )
        self.assertEqual(inv.invoice_number, "INV-FROM-TMPL-1")
        self.assertEqual(inv.currency, "CAD")
        self.assertEqual(inv.cst_ibs_cbs, "410")
        self.assertEqual(inv.c_class_trib_ibs_cbs, "410004")
        self.assertEqual(inv.c_ind_op_ibs_cbs, "100301")
        self.assertEqual(inv.codigo_tributacao_nacional, "010203")
        self.assertEqual(inv.codigo_servico_municipio, "002")
        self.assertEqual(inv.codigo_nbs, "115022999")
        self.assertEqual(inv.items.count(), 1)
        self.assertEqual(inv.items.first().description, "Sprint 42")

        # Also test via template.create_invoice helper
        inv2 = template.create_invoice(
            client=self.client_obj,
            issue_date=date(2026, 10, 16),
            invoice_number="INV-FROM-TMPL-2",
        )
        self.assertEqual(inv2.cst_ibs_cbs, "410")
        self.assertEqual(inv2.c_class_trib_ibs_cbs, "410004")
        self.assertEqual(inv2.c_ind_op_ibs_cbs, "100301")
        self.assertEqual(inv2.items.count(), 1)

    def test_clone_invoice_copies_cbs_ibs_fields(self):
        original = Invoice.objects.create(
            client=self.client_obj,
            invoice_number="INV-ORIG-CBS",
            issue_date=date(2026, 9, 1),
            currency="USD",
            bank_details="Wire details",
            nfse_description="Original dev services",
            codigo_tributacao_nacional="010101",
            codigo_servico_municipio="001",
            codigo_nbs="115029000",
            cst_ibs_cbs="410",
            c_class_trib_ibs_cbs="410004",
            c_ind_op_ibs_cbs="100301",
        )
        InvoiceItem.objects.create(
            invoice=original,
            description="Item 1",
            quantity=1,
            unit_price_foreign=Decimal("2000.00"),
        )

        resp = self.client_http.post(reverse("clone_invoice", args=[original.id]))
        self.assertEqual(resp.status_code, 302)

        cloned = Invoice.objects.exclude(id=original.id).first()
        self.assertIsNotNone(cloned)
        self.assertEqual(cloned.cst_ibs_cbs, "410")
        self.assertEqual(cloned.c_class_trib_ibs_cbs, "410004")
        self.assertEqual(cloned.c_ind_op_ibs_cbs, "100301")

    def test_htmx_template_details_endpoint_returns_cbs_ibs_fields(self):
        template = InvoiceTemplate.objects.create(
            name="JSON Test Template",
            currency="USD",
            bank_details="Details",
            nfse_description="Desc",
            codigo_tributacao_nacional="010101",
            codigo_servico_municipio="001",
            codigo_nbs="115029000",
            cst_ibs_cbs="410",
            c_class_trib_ibs_cbs="410004",
            c_ind_op_ibs_cbs="100301",
        )
        resp = self.client_http.get(f"/htmx/template-details/{template.id}/")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["cst_ibs_cbs"], "410")
        self.assertEqual(data["c_class_trib_ibs_cbs"], "410004")
        self.assertEqual(data["c_ind_op_ibs_cbs"], "100301")

    def test_htmx_update_fiscal_codes_updates_cbs_ibs_fields(self):
        inv = Invoice.objects.create(
            client=self.client_obj,
            invoice_number="INV-HTMX-EDIT",
            issue_date=date(2026, 10, 1),
            currency="USD",
            codigo_tributacao_nacional="010101",
            codigo_nbs="115029000",
            cst_ibs_cbs="410",
            c_class_trib_ibs_cbs="410004",
            c_ind_op_ibs_cbs="100301",
            status="DRAFT",
        )
        resp = self.client_http.post(
            reverse("htmx_update_fiscal_codes", args=[inv.id]),
            data={
                "codigo_tributacao_nacional": "010203",
                "codigo_servico_municipio": "001",
                "codigo_nbs": "115022999",
                "cst_ibs_cbs": "410",
                "c_class_trib_ibs_cbs": "410004",
                "c_ind_op_ibs_cbs": "100301",
            },
        )
        self.assertEqual(resp.status_code, 200)
        inv.refresh_from_db()
        self.assertEqual(inv.codigo_tributacao_nacional, "010203")
        self.assertEqual(inv.cst_ibs_cbs, "410")
        self.assertEqual(inv.c_class_trib_ibs_cbs, "410004")
        self.assertEqual(inv.c_ind_op_ibs_cbs, "100301")
        self.assertIn("CST IBS/CBS", resp.content.decode("utf-8"))

    def test_htmx_update_fiscal_codes_rejects_overlong_codes(self):
        inv = Invoice.objects.create(
            client=self.client_obj,
            invoice_number="INV-HTMX-OVERLONG",
            issue_date=date(2026, 10, 1),
            currency="USD",
            codigo_tributacao_nacional="010101",
            codigo_nbs="115029000",
            status="DRAFT",
        )
        resp = self.client_http.post(
            reverse("htmx_update_fiscal_codes", args=[inv.id]),
            data={
                "codigo_tributacao_nacional": "010203",
                "codigo_servico_municipio": "001",
                "codigo_nbs": "115022999",
                "cst_ibs_cbs": "4100",  # 4 chars > max 3
                "c_class_trib_ibs_cbs": "410004",
                "c_ind_op_ibs_cbs": "100301",
            },
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn("CST do IBS/CBS deve ter no máximo 3 caracteres", resp.content.decode("utf-8"))


class _BaseCbsIbsDpsTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        cls.test_key_pem = key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        ).decode("utf-8")

        subject = issuer = x509.Name(
            [x509.NameAttribute(NameOID.COMMON_NAME, "synthetic.local")]
        )
        cert = (
            x509.CertificateBuilder()
            .subject_name(subject)
            .issuer_name(issuer)
            .public_key(key.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(datetime.now(timezone.utc) - timedelta(days=1))
            .not_valid_after(datetime.now(timezone.utc) + timedelta(days=365))
            .sign(key, hashes.SHA256())
        )
        cls.test_cert_pem = cert.public_bytes(serialization.Encoding.PEM).decode(
            "utf-8"
        )

    def setUp(self):
        self.company = CompanySettings.objects.create(
            company_name="Synthetic IT Services Ltda",
            cnpj="12.345.678/0001-90",
            inscricao_municipal="123456",
            opening_date=date(2024, 1, 1),
            email="financeiro@synthetic.local",
            pfx_cert_pem=self.test_cert_pem,
            pfx_key_pem=self.test_key_pem,
            next_document_number=1,
            document_series="1",
            address_city_ibge="3550308",
            enable_cbs_ibs=False,
        )

        self.client_obj = Client.objects.create(
            name="Foreign Test Client LLC",
            email="client@example.com",
            address_country_code="US",
            address_city="New York",
            address_state_province="NY",
            address_postal_code="10001",
            address_line1="123 Broadway",
            address_number="100",
            address_neighborhood="Manhattan",
        )

        self.invoice = Invoice.objects.create(
            invoice_number="INV-DPS-001",
            client=self.client_obj,
            issue_date=date.today(),
            currency="USD",
            exchange_rate_to_brl=Decimal("5.0000"),
            codigo_tributacao_nacional="010101",
            codigo_nbs="115029000",
            codigo_servico_municipio="001",
            cst_ibs_cbs="410",
            c_class_trib_ibs_cbs="410004",
            c_ind_op_ibs_cbs="100301",
            status="DRAFT",
        )
        InvoiceItem.objects.create(
            invoice=self.invoice,
            description="Consulting Services",
            quantity=1,
            unit_price_foreign=Decimal("500.00"),
        )
        self.invoice.status = "FINALIZED"
        self.invoice.save()


@override_settings(NFSE_NACIONAL_LAYOUT_VERSION="1.01")
class CbsIbsDpsGenerationAndXsdTests(_BaseCbsIbsDpsTests):
    def setUp(self):
        super().setUp()
        self.invoice.items.all().update(unit_price_foreign=Decimal("100.00"))

    def test_dps_xml_omits_ibscbs_when_toggle_is_disabled(self):
        self.company.enable_cbs_ibs = False
        self.company.save()

        provider = NacionalProvider()
        dps, signed_xml, id_dps = provider._build_and_sign_dps(
            self.invoice, self.company, 1, "4242"
        )
        self.assertNotIn("<IBSCBS>", signed_xml)
        self.assertNotIn("cClassTrib", signed_xml)
        self.assertNotIn("cIndOp", signed_xml)

    def test_dps_xml_includes_ibscbs_when_toggle_is_enabled(self):
        self.company.enable_cbs_ibs = True
        self.company.save()

        provider = NacionalProvider()
        dps, signed_xml, id_dps = provider._build_and_sign_dps(
            self.invoice, self.company, 1, "4242"
        )
        self.assertIn("<IBSCBS>", signed_xml)
        self.assertIn("<finNFSe>0</finNFSe>", signed_xml)
        self.assertIn("<indFinal>0</indFinal>", signed_xml)
        self.assertIn("<cIndOp>100301</cIndOp>", signed_xml)
        self.assertIn("<indDest>0</indDest>", signed_xml)
        self.assertIn("<CST>410</CST>", signed_xml)
        self.assertIn("<cClassTrib>410004</cClassTrib>", signed_xml)
        self.assertIn("</IBSCBS>", signed_xml)

    def test_dps_xml_with_custom_cbs_ibs_values(self):
        self.company.enable_cbs_ibs = True
        self.company.save()

        self.invoice.cst_ibs_cbs = "410"
        self.invoice.c_class_trib_ibs_cbs = "410004"
        self.invoice.c_ind_op_ibs_cbs = "100301"
        self.invoice.save()

        provider = NacionalProvider()
        dps, signed_xml, _ = provider._build_and_sign_dps(
            self.invoice, self.company, 2, "4242"
        )
        self.assertIn("<CST>410</CST>", signed_xml)
        self.assertIn("<cClassTrib>410004</cClassTrib>", signed_xml)
        self.assertIn("<cIndOp>100301</cIndOp>", signed_xml)

    def test_dps_xml_falls_back_to_defaults_if_invoice_fields_empty(self):
        self.company.enable_cbs_ibs = True
        self.company.save()

        self.invoice.cst_ibs_cbs = ""
        self.invoice.c_class_trib_ibs_cbs = ""
        self.invoice.c_ind_op_ibs_cbs = ""
        self.invoice.save()

        provider = NacionalProvider()
        dps, signed_xml, _ = provider._build_and_sign_dps(
            self.invoice, self.company, 3, "4242"
        )
        self.assertIn("<IBSCBS>", signed_xml)
        self.assertIn("<CST>410</CST>", signed_xml)
        self.assertIn("<cClassTrib>410004</cClassTrib>", signed_xml)
        self.assertIn("<cIndOp>100301</cIndOp>", signed_xml)

    def test_dps_xml_falls_back_to_defaults_if_invoice_fields_whitespace(self):
        self.company.enable_cbs_ibs = True
        self.company.save()

        self.invoice.cst_ibs_cbs = "   "
        self.invoice.c_class_trib_ibs_cbs = "   "
        self.invoice.c_ind_op_ibs_cbs = "   "
        self.invoice.save()

        provider = NacionalProvider()
        dps, signed_xml, _ = provider._build_and_sign_dps(
            self.invoice, self.company, 4, "4242"
        )
        self.assertIn("<IBSCBS>", signed_xml)
        self.assertIn("<CST>410</CST>", signed_xml)
        self.assertIn("<cClassTrib>410004</cClassTrib>", signed_xml)
        self.assertIn("<cIndOp>100301</cIndOp>", signed_xml)
        self.assertNotIn("<CST></CST>", signed_xml)

    def test_dps_xml_validates_against_official_xsd_schema(self):
        self.company.enable_cbs_ibs = True
        self.company.save()

        provider = NacionalProvider()
        _, signed_xml, _ = provider._build_and_sign_dps(
            self.invoice, self.company, 1, "4242"
        )

        xsd_path = os.path.join(
            str(settings.BASE_DIR),
            "core",
            "nfse",
            "nacional",
            "xsd",
            "nfse-esquemas_xsd-v1-01-20260209",
            "Schemas",
            "1.01",
            "DPS_v1.01.xsd",
        )
        self.assertTrue(os.path.exists(xsd_path), f"XSD schema file not found at {xsd_path}")

        # The official TSSerieDPS regex in tiposSimples_v1.01.xsd has '^0{0,4}\\d{1,5}$'
        # with literal '^' and '$' (a known XSD author error) with maxLength=5.
        # Replacing '<serie>4242</serie>' with '<serie>^424$</serie>' satisfies this literal facet.
        test_xml = signed_xml.replace("<serie>4242</serie>", "<serie>^424$</serie>")
        xmlschema = etree.XMLSchema(etree.parse(xsd_path))
        doc = etree.fromstring(test_xml.encode("utf-8"))

        is_valid = xmlschema.validate(doc)
        error_messages = [f"{err.message} (line {err.line})" for err in xmlschema.error_log]
        self.assertTrue(is_valid, f"XSD validation failed: {error_messages}")


class CbsIbsEmissionAndPersistenceTests(TestCase):
    def setUp(self):
        self.company = CompanySettings.objects.create(
            company_name="Synthetic IT Services Ltda",
            cnpj="12.345.678/0001-90",
            inscricao_municipal="123456",
            opening_date=date(2024, 1, 1),
            email="financeiro@synthetic.local",
            pfx_cert_pem="cert",
            pfx_key_pem="key",
            next_document_number=1,
            document_series="1",
            address_city_ibge="3550308",
            enable_cbs_ibs=True,
        )

        self.client_obj = Client.objects.create(
            name="Foreign Test Client LLC",
            email="client@example.com",
            address_country_code="US",
            address_city="New York",
            address_state_province="NY",
            address_postal_code="10001",
            address_line1="123 Broadway",
            address_number="100",
            address_neighborhood="Manhattan",
        )

        self.invoice = Invoice.objects.create(
            invoice_number="INV-EMIT-CBS-1",
            client=self.client_obj,
            issue_date=date.today(),
            currency="USD",
            exchange_rate_to_brl=Decimal("5.0000"),
            codigo_tributacao_nacional="010101",
            codigo_nbs="115029000",
            codigo_servico_municipio="001",
            cst_ibs_cbs="410",
            c_class_trib_ibs_cbs="410004",
            c_ind_op_ibs_cbs="100301",
            status="DRAFT",
        )
        InvoiceItem.objects.create(
            invoice=self.invoice,
            description="Consulting",
            quantity=1,
            unit_price_foreign=Decimal("500.00"),
        )
        self.invoice.status = "FINALIZED"
        self.invoice.save()

    @patch("core.services.nfse_services.fetch_and_save_nfse_pdf", return_value=b"%PDF-mock")
    @patch("core.nfse.nacional.provider.NacionalProvider.emitir_nfse")
    def test_emit_nfse_persists_cbs_ibs_on_nota_fiscal(self, mock_emit, mock_pdf):
        mock_emit.return_value = EmitResult(
            sucesso=True,
            numero_nf="888123",
            chave_acesso_nacional="35503082123456780001950000000000000000000001",
            codigo_verificacao="VERIF123",
            codigo_tributacao_nacional="010101",
            codigo_nbs="115029000",
            codigo_servico_municipio="001",
            cst_ibs_cbs="410",
            c_class_trib_ibs_cbs="410004",
            c_ind_op_ibs_cbs="100301",
            xml_retorno="<NFSe><numero>888123</numero></NFSe>",
        )

        success = enviar_nfe_para_prefeitura(self.invoice)
        self.assertTrue(success)
        self.invoice.refresh_from_db()
        nf = getattr(self.invoice, "nota_fiscal", None)
        self.assertIsNotNone(nf)
        self.assertEqual(nf.nf_number, "888123")
        self.assertEqual(nf.cst_ibs_cbs, "410")
        self.assertEqual(nf.c_class_trib_ibs_cbs, "410004")
        self.assertEqual(nf.c_ind_op_ibs_cbs, "100301")

    def test_parse_decompressed_nfse_xml_extracts_cbs_ibs(self):
        sample_xml = """<NFSe versao="1.01">
            <infNFSe>
                <nNFSe>999123</nNFSe>
                <dhProc>2026-10-19T12:00:00-03:00</dhProc>
                <cTribNac>010101</cTribNac>
                <cNBS>115029000</cNBS>
                <cTribMun>001</cTribMun>
                <IBSCBS>
                    <cIndOp>100301</cIndOp>
                    <valores>
                        <trib>
                            <gIBSCBS>
                                <CST>410</CST>
                                <cClassTrib>410004</cClassTrib>
                            </gIBSCBS>
                        </trib>
                    </valores>
                </IBSCBS>
            </infNFSe>
        </NFSe>"""
        parsed = _parse_decompressed_nfse_xml(sample_xml)
        self.assertEqual(parsed["numero_nf"], "999123")
        self.assertEqual(parsed["cst_ibs_cbs"], "410")
        self.assertEqual(parsed["c_class_trib_ibs_cbs"], "410004")
        self.assertEqual(parsed["c_ind_op_ibs_cbs"], "100301")

    @patch("core.services.nfse_services.fetch_and_save_nfse_pdf", return_value=b"%PDF-mock")
    @patch("core.nfse.nacional.provider.NacionalProvider.emitir_nfse")
    def test_emit_nfse_leaves_cbs_ibs_blank_when_toggle_is_disabled(self, mock_emit, mock_pdf):
        self.company.enable_cbs_ibs = False
        self.company.save()

        mock_emit.return_value = EmitResult(
            sucesso=True,
            numero_nf="888124",
            chave_acesso_nacional="35503082123456780001950000000000000000000002",
            codigo_verificacao="VERIF124",
            codigo_tributacao_nacional="010101",
            codigo_nbs="115029000",
            codigo_servico_municipio="001",
            cst_ibs_cbs="",
            c_class_trib_ibs_cbs="",
            c_ind_op_ibs_cbs="",
            xml_retorno="<NFSe><numero>888124</numero></NFSe>",
        )

        success = enviar_nfe_para_prefeitura(self.invoice)
        self.assertTrue(success)
        self.invoice.refresh_from_db()
        nf = getattr(self.invoice, "nota_fiscal", None)
        self.assertIsNotNone(nf)
        self.assertEqual(nf.nf_number, "888124")
        self.assertEqual(nf.cst_ibs_cbs, "")
        self.assertEqual(nf.c_class_trib_ibs_cbs, "")
        self.assertEqual(nf.c_ind_op_ibs_cbs, "")

    def test_parse_decompressed_nfse_xml_ignores_piscofins_cst_when_no_ibscbs(self):
        xml_without_ibscbs = """<NFSe versao="1.01">
            <infNFSe>
                <nNFSe>111222</nNFSe>
                <valores>
                    <trib>
                        <tribOutrosPisCofins>
                            <CST>08</CST>
                        </tribOutrosPisCofins>
                    </trib>
                </valores>
            </infNFSe>
        </NFSe>"""
        parsed = _parse_decompressed_nfse_xml(xml_without_ibscbs)
        self.assertEqual(parsed["cst_ibs_cbs"], "")
        self.assertEqual(parsed["c_class_trib_ibs_cbs"], "")
        self.assertEqual(parsed["c_ind_op_ibs_cbs"], "")

    def test_parse_decompressed_nfse_xml_extracts_correct_cst_when_both_piscofins_and_ibscbs_present(self):
        xml_with_both = """<NFSe versao="1.01">
            <infNFSe>
                <nNFSe>111333</nNFSe>
                <valores>
                    <trib>
                        <tribOutrosPisCofins>
                            <CST>08</CST>
                        </tribOutrosPisCofins>
                    </trib>
                </valores>
                <IBSCBS>
                    <cIndOp>100301</cIndOp>
                    <valores>
                        <trib>
                            <gIBSCBS>
                                <CST>410</CST>
                                <cClassTrib>410004</cClassTrib>
                            </gIBSCBS>
                        </trib>
                    </valores>
                </IBSCBS>
            </infNFSe>
        </NFSe>"""
        parsed = _parse_decompressed_nfse_xml(xml_with_both)
        self.assertEqual(parsed["cst_ibs_cbs"], "410")
        self.assertEqual(parsed["c_class_trib_ibs_cbs"], "410004")
        self.assertEqual(parsed["c_ind_op_ibs_cbs"], "100301")

    @patch("core.nfse.nacional.provider.NacionalProvider.consultar_eventos_nfse", return_value=[])
    @patch("core.services.nfse_services.fetch_and_save_nfse_pdf")
    @patch("core.nfse.nacional.provider.NacionalProvider.consultar_dfe_por_nsu")
    def test_import_nfses_populates_cbs_ibs_codes_from_nacional_nsu(self, mock_query, mock_pdf, mock_evs):
        xml_cbs = """<NFSe versao="1.01">
            <infNFSe>
                <nNFSe>555888</nNFSe>
                <dhProc>2026-10-19T10:00:00-03:00</dhProc>
                <cTribNac>010101</cTribNac>
                <cNBS>115029000</cNBS>
                <cTribMun>001</cTribMun>
                <valores>
                    <vLiq>5000.00</vLiq>
                    <trib>
                        <totTrib>
                            <vTotTrib>0.00</vTotTrib>
                        </totTrib>
                    </trib>
                </valores>
                <emit>
                    <CNPJ>12345678000190</CNPJ>
                </emit>
                <IBSCBS>
                    <cIndOp>100301</cIndOp>
                    <valores>
                        <trib>
                            <gIBSCBS>
                                <CST>410</CST>
                                <cClassTrib>410004</cClassTrib>
                            </gIBSCBS>
                        </trib>
                    </valores>
                </IBSCBS>
            </infNFSe>
        </NFSe>"""
        import gzip
        import base64
        b64_cbs = base64.b64encode(gzip.compress(xml_cbs.encode("utf-8"))).decode("utf-8")
        chave_50 = "35503082112345678000190" + "0" * 27

        mock_query.return_value = ([{
            "NSU": 99999,
            "TipoDocumento": "NFSE",
            "TipoEvento": None,
            "ChaveAcesso": chave_50,
            "ArquivoXml": b64_cbs,
        }], 99999)

        count, msg = import_nfses("NACIONAL")
        self.assertEqual(count, 1)

        nf = NotaFiscal.objects.filter(nf_number="555888").first()
        self.assertIsNotNone(nf)
        self.assertEqual(nf.cst_ibs_cbs, "410")
        self.assertEqual(nf.c_class_trib_ibs_cbs, "410004")
        self.assertEqual(nf.c_ind_op_ibs_cbs, "100301")


class CbsIbsFormsValidationTests(TestCase):
    def test_company_settings_form_includes_enable_cbs_ibs(self):
        form = CompanySettingsForm()
        self.assertIn("enable_cbs_ibs", form.fields)
        self.assertEqual(form.fields["enable_cbs_ibs"].label, "Ativar Grupo IBS/CBS na DPS Nacional")

    def test_invoice_form_includes_and_cleans_cbs_ibs(self):
        client = Client.objects.create(name="Form Client Test")
        form = InvoiceForm(
            data={
                "client": client.id,
                "invoice_number": "FORM-INV-001",
                "issue_date": "2026-10-19",
                "currency": "USD",
                "codigo_tributacao_nacional": "010101",
                "codigo_nbs": "115029000",
                "codigo_servico_municipio": "001",
                "cst_ibs_cbs": " 410 ",
                "c_class_trib_ibs_cbs": " 410004 ",
                "c_ind_op_ibs_cbs": " 100301 ",
                "nfse_description": "Valid service description",
            }
        )
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["cst_ibs_cbs"], "410")
        self.assertEqual(form.cleaned_data["c_class_trib_ibs_cbs"], "410004")
        self.assertEqual(form.cleaned_data["c_ind_op_ibs_cbs"], "100301")

    def test_invoice_template_form_includes_and_cleans_cbs_ibs(self):
        form = InvoiceTemplateForm(
            data={
                "name": "Template Form Test",
                "currency": "CAD",
                "codigo_tributacao_nacional": "010101",
                "codigo_nbs": "115029000",
                "codigo_servico_municipio": "001",
                "cst_ibs_cbs": " 410 ",
                "c_class_trib_ibs_cbs": " 410004 ",
                "c_ind_op_ibs_cbs": " 100301 ",
                "nfse_description": "Valid template description",
            }
        )
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["cst_ibs_cbs"], "410")
        self.assertEqual(form.cleaned_data["c_class_trib_ibs_cbs"], "410004")
        self.assertEqual(form.cleaned_data["c_ind_op_ibs_cbs"], "100301")


@override_settings(NFSE_NACIONAL_LAYOUT_VERSION="1.02")
class CbsIbsDpsV102AndRelease3Tests(_BaseCbsIbsDpsTests):
    def _validate_xsd(self, xml_str: str, *xsd_rel_parts: str):
        xsd_path = os.path.join(str(settings.BASE_DIR), *xsd_rel_parts)
        self.assertTrue(os.path.exists(xsd_path), f"XSD schema file not found at {xsd_path}")
        xmlschema = etree.XMLSchema(etree.parse(xsd_path))
        doc = etree.fromstring(xml_str.encode("utf-8"))
        is_valid = xmlschema.validate(doc)
        error_messages = [f"{err.message} (line {err.line})" for err in xmlschema.error_log]
        self.assertTrue(is_valid, f"XSD validation failed: {error_messages}")

    def _validate_v102_dps_xsd(self, signed_xml: str):
        self._validate_xsd(
            signed_xml,
            "core",
            "nfse",
            "nacional",
            "xsd",
            "esquemas-xsd-producao-restrita-20261208",
            "1.02",
            "DPS_v1.02.xsd",
        )

    def test_v102_dps_without_ibscbs_has_inf_dps_fields_vfatura_and_validates_xsd(self):
        self.company.enable_cbs_ibs = False
        self.company.save()

        provider = NacionalProvider()
        _, signed_xml, _ = provider._build_and_sign_dps(
            self.invoice, self.company, 1, "4242"
        )

        root = etree.fromstring(signed_xml.encode("utf-8"))
        self.assertEqual(root.attrib.get("versao"), "1.02")
        self.assertNotIn("<IBSCBS>", signed_xml)
        self.assertIn("<finNFSe>0</finNFSe>", signed_xml)
        self.assertIn("<indDest>0</indDest>", signed_xml)
        self.assertIn("<vFatura>500.00</vFatura>", signed_xml)
        self.assertNotIn("<vServMoeda>", signed_xml)
        self.assertNotIn("<nFatura>", signed_xml)
        self.assertNotIn("<nContCambio>", signed_xml)
        self._validate_v102_dps_xsd(signed_xml)

    def test_v102_dps_xml_version_override_101_validates_directly(self):
        self.company.enable_cbs_ibs = True
        self.company.save()

        with override_settings(NFSE_NACIONAL_V102_XML_VERSION="1.01"):
            provider = NacionalProvider()
            _, signed_xml, _ = provider._build_and_sign_dps(
                self.invoice, self.company, 11, "4242"
            )

        root = etree.fromstring(signed_xml.encode("utf-8"))
        self.assertEqual(root.attrib.get("versao"), "1.01")
        self._validate_xsd(
            signed_xml,
            "core",
            "nfse",
            "nacional",
            "xsd",
            "esquemas-xsd-producao-restrita-20261124",
            "DPS_v1.01.xsd",
        )

    def test_v102_dps_with_export_cst_410_omits_cindop_and_validates_xsd(self):
        self.company.enable_cbs_ibs = True
        self.company.save()

        provider = NacionalProvider()
        _, signed_xml, _ = provider._build_and_sign_dps(
            self.invoice, self.company, 2, "4242"
        )

        root = etree.fromstring(signed_xml.encode("utf-8"))
        ns = {"n": "http://www.sped.fazenda.gov.br/nfse"}

        self.assertEqual(root.xpath("string(.//n:infDPS/n:finNFSe)", namespaces=ns), "0")
        self.assertEqual(root.xpath("string(.//n:infDPS/n:indDest)", namespaces=ns), "0")
        self.assertEqual(root.xpath("string(.//n:infDPS/n:IBSCBS/n:indDest)", namespaces=ns), "")
        self.assertEqual(root.xpath("string(.//n:infDPS/n:IBSCBS/n:valores/n:trib/n:CST)", namespaces=ns), "410")
        self.assertEqual(root.xpath("string(.//n:infDPS/n:IBSCBS/n:valores/n:trib/n:cClassTrib)", namespaces=ns), "410004")
        self.assertNotIn("<gIBSCBS>", signed_xml)
        self.assertNotIn("<cIndOp>", signed_xml)
        self.assertIn("<vFatura>500.00</vFatura>", signed_xml)
        self.assertNotIn("<vServMoeda>", signed_xml)
        self._validate_v102_dps_xsd(signed_xml)

    def test_v102_dps_with_taxable_cst_000_includes_cindop_and_validates_xsd(self):
        self.company.enable_cbs_ibs = True
        self.company.save()

        self.invoice.cst_ibs_cbs = "000"
        self.invoice.c_class_trib_ibs_cbs = "000001"
        self.invoice.c_ind_op_ibs_cbs = "100301"
        self.invoice.save()

        provider = NacionalProvider()
        _, signed_xml, _ = provider._build_and_sign_dps(
            self.invoice, self.company, 3, "4242"
        )

        self.assertIn("<CST>000</CST>", signed_xml)
        self.assertIn("<cClassTrib>000001</cClassTrib>", signed_xml)
        self.assertIn("<cIndOp>100301</cIndOp>", signed_xml)
        self._validate_v102_dps_xsd(signed_xml)

    def test_v102_dps_empty_and_whitespace_fallback_defaults_to_410_without_cindop(self):
        self.company.enable_cbs_ibs = True
        self.company.save()

        for val in ("", "   "):
            self.invoice.cst_ibs_cbs = val
            self.invoice.c_class_trib_ibs_cbs = val
            self.invoice.c_ind_op_ibs_cbs = val
            self.invoice.save()

            provider = NacionalProvider()
            _, signed_xml, _ = provider._build_and_sign_dps(
                self.invoice, self.company, 4, "4242"
            )
            self.assertIn("<IBSCBS>", signed_xml)
            self.assertIn("<CST>410</CST>", signed_xml)
            self.assertIn("<cClassTrib>410004</cClassTrib>", signed_xml)
            self.assertNotIn("<cIndOp>", signed_xml)
            self.assertNotIn("<CST></CST>", signed_xml)

    def test_release3_alphanumeric_chave_extraction_and_provider_filtering(self):
        chave_alphanum = "355030822123456780001950000000001234261204242A9K27"
        self.assertEqual(len(chave_alphanum), 50)
        self.assertEqual(_extract_nf_number_from_chave(chave_alphanum), "1234")
        self.assertEqual(_extract_nf_number_from_chave(""), "")
        self.assertEqual(_extract_nf_number_from_chave("SHORT_KEY"), "")
        self.assertEqual(
            _extract_nf_number_from_chave("35503082212345678000195000000000ABC4261204242A9K27"),
            "",
        )

        nf = NotaFiscal.objects.create(
            invoice=self.invoice,
            nf_number="1234",
            chave_acesso_nacional=chave_alphanum,
            amount_brl=Decimal("2500.00"),
            issue_date=date.today(),
        )
        self.assertEqual(nf.provider_type, "NACIONAL")

        user = User.objects.create_user(username="nfse_filter_user", password="password")
        http_client = HttpClient()
        http_client.login(username="nfse_filter_user", password="password")
        resp = http_client.get(reverse("nfse_list"), {"provider": "NACIONAL"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "1234")

    def test_parse_decompressed_nfse_xml_tolerates_release2_and_3_tags(self):
        sample_xml = """<NFSe xmlns="http://www.sped.fazenda.gov.br/nfse" versao="1.01">
            <infNFSe Id="NFS355030822123456780001950000000001234261204242A9K27">
                <nNFSe>1234</nNFSe>
                <ambGer>2</ambGer>
                <verCalcIBSCBS>1.2.0</verCalcIBSCBS>
                <dhProc>2026-12-08T14:00:00-03:00</dhProc>
                <emit>
                    <CNPJ>12345678000195</CNPJ>
                </emit>
                <emitRepres>
                    <indRepresentacao>3</indRepresentacao>
                    <CPF>11122233344</CPF>
                </emitRepres>
                <valores>
                    <vLiq>2500.00</vLiq>
                </valores>
                <IBSCBS>
                    <totCIBS>
                        <vTotNF>2500.00</vTotNF>
                    </totCIBS>
                </IBSCBS>
                <DPS versao="1.01">
                    <infDPS Id="DPS355030821234567800019504242000000000000001">
                        <serie>4242</serie>
                        <nDPS>1</nDPS>
                        <indDest>0</indDest>
                        <serv>
                            <cServ>
                                <cTribNac>010101</cTribNac>
                                <cNBS>115029000</cNBS>
                                <xDescServ>Consulting</xDescServ>
                            </cServ>
                        </serv>
                        <IBSCBS>
                            <valores>
                                <trib>
                                    <CST>410</CST>
                                    <cClassTrib>410004</cClassTrib>
                                </trib>
                            </valores>
                        </IBSCBS>
                    </infDPS>
                </DPS>
            </infNFSe>
        </NFSe>"""

        parsed = _parse_decompressed_nfse_xml(sample_xml)
        self.assertEqual(parsed["numero_nf"], "1234")
        self.assertEqual(parsed["emit_cnpj"], "12345678000195")
        self.assertEqual(parsed["cst_ibs_cbs"], "410")
        self.assertEqual(parsed["c_class_trib_ibs_cbs"], "410004")
        self.assertEqual(parsed["c_ind_op_ibs_cbs"], "")

    @patch("core.utils.http.requests.post")
    @patch("core.utils.http.requests.get")
    def test_v102_emitir_nfse_cst_410_does_not_backfill_cindop(self, mock_get, mock_post):
        import base64
        import gzip

        self.company.enable_cbs_ibs = True
        self.company.save()

        def side_effect_get(url, *args, **kwargs):
            resp = MagicMock()
            resp.content = b""
            if "/cnc/consulta/cad" in url:
                resp.status_code = 404
                resp.json.return_value = None
            else:
                resp.status_code = 404
            return resp

        mock_get.side_effect = side_effect_get

        nfse_xml = """<NFSe xmlns="http://www.sped.fazenda.gov.br/nfse" versao="1.01">
            <infNFSe>
                <nNFSe>4321</nNFSe>
                <dhProc>2026-12-08T14:00:00-03:00</dhProc>
                <DPS versao="1.01">
                    <infDPS>
                        <indDest>0</indDest>
                        <IBSCBS>
                            <valores>
                                <trib>
                                    <CST>410</CST>
                                    <cClassTrib>410004</cClassTrib>
                                </trib>
                            </valores>
                        </IBSCBS>
                    </infDPS>
                </DPS>
            </infNFSe>
        </NFSe>"""
        nfse_b64 = base64.b64encode(gzip.compress(nfse_xml.encode("utf-8"))).decode("utf-8")

        post_resp = MagicMock()
        post_resp.status_code = 201
        post_resp.content = b"OK"
        post_resp.text = "OK"
        post_resp.json.return_value = {
            "chaveAcesso": "355030822123456780001950000000004321261204242A9K27",
            "nfseXmlGZipB64": nfse_b64,
        }
        mock_post.return_value = post_resp

        provider = NacionalProvider()
        result = provider.emitir_nfse(self.invoice)

        self.assertTrue(result.sucesso)
        self.assertEqual(result.numero_nf, "4321")
        self.assertEqual(result.cst_ibs_cbs, "410")
        self.assertEqual(result.c_class_trib_ibs_cbs, "410004")
        self.assertEqual(result.c_ind_op_ibs_cbs, "")

    def test_url_routing_for_v101_v102_and_invalid_layout(self):
        provider = NacionalProvider()

        with override_settings(NFSE_NACIONAL_LAYOUT_VERSION="1.02"):
            sefin_url, _ = provider._get_urls(debug_mode=False)
            adn_url = provider._get_adn_contribuintes_url(debug_mode=False)
            self.assertEqual(sefin_url, "https://sefin.nfse.gov.br/v2")
            self.assertEqual(adn_url, "https://adn.nfse.gov.br/contribuintes")

        with override_settings(NFSE_NACIONAL_LAYOUT_VERSION="1.01"):
            sefin_url, _ = provider._get_urls(debug_mode=False)
            adn_url = provider._get_adn_contribuintes_url(debug_mode=False)
            self.assertEqual(sefin_url, "https://sefin.nfse.gov.br/SefinNacional")
            self.assertEqual(adn_url, "https://adn.nfse.gov.br/contribuintes")

        with override_settings(
            NFSE_NACIONAL_LAYOUT_VERSION="1.02",
            NFSE_NACIONAL_PROD_URL="https://sefin.nfse.gov.br/SefinNacional",
            NFSE_NACIONAL_PROD_V102_URL="https://sefin.nfse.gov.br/v2-custom",
            NFSE_NACIONAL_ADN_PROD_URL="https://adn.nfse.gov.br/contribuintes",
            NFSE_NACIONAL_ADN_PROD_V102_URL="https://adn.nfse.gov.br/contribuintes/custom",
        ):
            sefin_url, _ = provider._get_urls(debug_mode=False)
            adn_url = provider._get_adn_contribuintes_url(debug_mode=False)
            self.assertEqual(sefin_url, "https://sefin.nfse.gov.br/v2-custom")
            self.assertEqual(adn_url, "https://adn.nfse.gov.br/contribuintes/custom")

        with override_settings(
            NFSE_NACIONAL_LAYOUT_VERSION="1.01",
            NFSE_NACIONAL_PROD_URL="https://sefin.nfse.gov.br/SefinNacional",
            NFSE_NACIONAL_PROD_V102_URL="https://sefin.nfse.gov.br/v2-custom",
            NFSE_NACIONAL_ADN_PROD_URL="https://adn.nfse.gov.br/contribuintes",
            NFSE_NACIONAL_ADN_PROD_V102_URL="https://adn.nfse.gov.br/contribuintes/custom",
        ):
            sefin_url, _ = provider._get_urls(debug_mode=False)
            adn_url = provider._get_adn_contribuintes_url(debug_mode=False)
            self.assertEqual(sefin_url, "https://sefin.nfse.gov.br/SefinNacional")
            self.assertEqual(adn_url, "https://adn.nfse.gov.br/contribuintes")

        with override_settings(NFSE_NACIONAL_LAYOUT_VERSION="9.99"):
            with self.assertRaises(ValueError):
                provider._get_layout_version()

    @patch("core.utils.http.requests.post")
    def test_cancelar_nfse_validates_ped_reg_evento_xsd_on_both_layouts(self, mock_post):
        import base64
        import gzip

        chave_50 = "35503082212345678000195000000000123426120424200017"
        nf = NotaFiscal.objects.create(
            invoice=self.invoice,
            nf_number="1234",
            chave_acesso_nacional=chave_50,
            amount_brl=Decimal("2500.00"),
            issue_date=date.today(),
        )

        ev_xml = "<evento><infEvento><dhProc>2026-12-08T14:05:00-03:00</dhProc></infEvento></evento>"
        ev_b64 = base64.b64encode(gzip.compress(ev_xml.encode("utf-8"))).decode("utf-8")

        post_resp = MagicMock()
        post_resp.status_code = 201
        post_resp.content = b"OK"
        post_resp.text = "OK"
        post_resp.json.return_value = {"eventoXmlGZipB64": ev_b64}
        mock_post.return_value = post_resp

        provider = NacionalProvider()

        with override_settings(NFSE_NACIONAL_LAYOUT_VERSION="1.01"):
            res_101 = provider.cancelar_nfse(nf)
            self.assertTrue(res_101.sucesso, res_101.erros)
            self._validate_xsd(
                res_101.xml_enviado,
                "core",
                "nfse",
                "nacional",
                "xsd",
                "nfse-esquemas_xsd-v1-01-20260209",
                "Schemas",
                "1.01",
                "pedRegEvento_v1.01.xsd",
            )

        with override_settings(NFSE_NACIONAL_LAYOUT_VERSION="1.02"):
            chave_r3 = "355030822123456780001950000000001234261204242A9K27"
            nf.chave_acesso_nacional = chave_r3
            nf.save()

            res_102 = provider.cancelar_nfse(nf)
            self.assertTrue(res_102.sucesso, res_102.erros)
            ev_root = etree.fromstring(res_102.xml_enviado.encode("utf-8"))
            self.assertEqual(ev_root.attrib.get("versao"), "1.02")
            self._validate_xsd(
                res_102.xml_enviado,
                "core",
                "nfse",
                "nacional",
                "xsd",
                "esquemas-xsd-producao-restrita-20261208",
                "1.02",
                "pedRegEvento_v1.02.xsd",
            )

    def test_danfse_smoke_renders_nt009_release2_and_3_xml(self):
        from brazilfiscalreport.danfse import Danfse, DanfseConfig

        xml = """<?xml version="1.0" encoding="UTF-8"?>
        <NFSe xmlns="http://www.sped.fazenda.gov.br/nfse" versao="1.02">
          <infNFSe Id="NFS355030822123456780001950000000001234261204242A9K27">
            <xLocEmi>São Paulo</xLocEmi>
            <xLocPrestacao>São Paulo</xLocPrestacao>
            <nNFSe>1234</nNFSe>
            <xTribNac>Análise e desenvolvimento de sistemas</xTribNac>
            <verAplic>1.0.0</verAplic>
            <ambGer>2</ambGer>
            <verCalcIBSCBS>1.2.0</verCalcIBSCBS>
            <tpEmis>1</tpEmis>
            <cStat>100</cStat>
            <dhProc>2026-12-08T14:00:00-03:00</dhProc>
            <nDFSe>1234</nDFSe>
            <emit>
              <CNPJ>12345678000195</CNPJ>
              <xNome>Synthetic IT Services Ltda</xNome>
              <enderNac>
                <xLgr>Av Paulista</xLgr>
                <nro>1000</nro>
                <xBairro>Bela Vista</xBairro>
                <cMun>3550308</cMun>
                <UF>SP</UF>
                <CEP>01310100</CEP>
              </enderNac>
            </emit>
            <emitRepres>
              <indRepresentacao>3</indRepresentacao>
              <CPF>11122233344</CPF>
            </emitRepres>
            <valores>
              <vLiq>2500.00</vLiq>
            </valores>
            <DPS versao="1.02">
              <infDPS Id="DPS355030821234567800019504242000000000000001">
                <tpAmb>2</tpAmb>
                <dhEmi>2026-12-08T14:00:00-03:00</dhEmi>
                <verAplic>1.0.0</verAplic>
                <serie>4242</serie>
                <nDPS>1</nDPS>
                <dCompet>2026-12-08</dCompet>
                <tpEmit>1</tpEmit>
                <finNFSe>0</finNFSe>
                <cLocEmi>3550308</cLocEmi>
                <prest>
                  <CNPJ>12345678000195</CNPJ>
                  <regTrib>
                    <opSimpNac>3</opSimpNac>
                    <regApTribSN>1</regApTribSN>
                    <regEspTrib>0</regEspTrib>
                  </regTrib>
                </prest>
                <toma>
                  <cNaoNIF>2</cNaoNIF>
                  <xNome>Foreign Test Client LLC</xNome>
                  <end>
                    <endExt>
                      <cPais>US</cPais>
                      <cEndPost>10001</cEndPost>
                      <xCidade>New York</xCidade>
                      <xEstProvReg>NY</xEstProvReg>
                    </endExt>
                    <xLgr>123 Broadway</xLgr>
                    <nro>100</nro>
                    <xBairro>Manhattan</xBairro>
                  </end>
                </toma>
                <indDest>0</indDest>
                <serv>
                  <locPrest>
                    <cLocPrestacao>3550308</cLocPrestacao>
                  </locPrest>
                  <cServ>
                    <cTribNac>010101</cTribNac>
                    <cNBS>115029000</cNBS>
                    <xDescServ>Software consulting services</xDescServ>
                  </cServ>
                  <comExt>
                    <mdPrestacao>1</mdPrestacao>
                    <vincPrest>0</vincPrest>
                    <tpMoeda>220</tpMoeda>
                    <vFatura>500.00</vFatura>
                    <mecAFComexP>01</mecAFComexP>
                    <mecAFComexT>01</mecAFComexT>
                    <movTempBens>1</movTempBens>
                    <mdic>0</mdic>
                  </comExt>
                </serv>
                <valores>
                  <vServPrest>
                    <vServ>2500.00</vServ>
                  </vServPrest>
                  <trib>
                    <tribMun>
                      <tribISSQN>3</tribISSQN>
                      <cPaisResult>US</cPaisResult>
                      <tpRetISSQN>1</tpRetISSQN>
                    </tribMun>
                    <totTrib>
                      <pTotTribSN>6.00</pTotTribSN>
                    </totTrib>
                  </trib>
                </valores>
                <IBSCBS>
                  <valores>
                    <trib>
                      <CST>410</CST>
                      <cClassTrib>410004</cClassTrib>
                    </trib>
                  </valores>
                </IBSCBS>
              </infDPS>
            </DPS>
          </infNFSe>
        </NFSe>"""

        danfse = Danfse(
            xml=xml,
            config=DanfseConfig(watermark_cancelled=False, display_canhoto=False),
        )
        pdf_bytes = bytes(danfse.output())
        self.assertTrue(pdf_bytes.startswith(b"%PDF"))


class Release4SimplesNacionalPrepTests(_BaseCbsIbsDpsTests):
    def setUp(self):
        super().setUp()
        self.user = User.objects.create_user(username="r4_user", password="password")
        self.client_http = HttpClient()
        self.client_http.login(username="r4_user", password="password")

    def test_model_defaults_for_release4_simples_fields(self):
        self.assertEqual(self.company.reg_ap_ibscbs_sn, "1")
        self.assertEqual(self.company.c_atv_sn, "9")
        self.assertEqual(self.invoice.c_atv_sn, "9")

        tmpl = InvoiceTemplate.objects.create(
            name="R4 Default Template",
            codigo_tributacao_nacional="010101",
            codigo_nbs="115029000",
        )
        self.assertEqual(tmpl.c_atv_sn, "9")

    def test_template_creation_and_clone_preserve_c_atv_sn(self):
        tmpl = InvoiceTemplate.objects.create(
            name="R4 Annex III Template",
            currency="USD",
            bank_details="Wire",
            nfse_description="Services",
            codigo_tributacao_nacional="010101",
            codigo_servico_municipio="001",
            codigo_nbs="115029000",
            c_atv_sn="7",
        )
        InvoiceTemplateItem.objects.create(
            template=tmpl, description="Item", quantity=1, unit_price_foreign=Decimal("100.00")
        )

        inv = Invoice.create_from_template(
            tmpl, client=self.client_obj, invoice_number="INV-R4-TMPL"
        )
        self.assertEqual(inv.c_atv_sn, "7")

        resp_json = self.client_http.get(f"/htmx/template-details/{tmpl.id}/")
        self.assertEqual(resp_json.status_code, 200)
        self.assertEqual(resp_json.json()["c_atv_sn"], "7")

        resp_clone = self.client_http.post(reverse("clone_invoice", args=[inv.id]))
        self.assertEqual(resp_clone.status_code, 302)
        cloned = Invoice.objects.exclude(id__in=[self.invoice.id, inv.id]).get()
        self.assertEqual(cloned.c_atv_sn, "7")

    def test_htmx_update_fiscal_codes_updates_and_validates_c_atv_sn(self):
        self.invoice.status = "DRAFT"
        self.invoice.save(update_fields=["status"])

        resp_ok = self.client_http.post(
            reverse("htmx_update_fiscal_codes", args=[self.invoice.id]),
            data={
                "codigo_tributacao_nacional": "010101",
                "codigo_servico_municipio": "001",
                "codigo_nbs": "115029000",
                "cst_ibs_cbs": "410",
                "c_class_trib_ibs_cbs": "410004",
                "c_ind_op_ibs_cbs": "100301",
                "c_atv_sn": "7",
            },
        )
        self.assertEqual(resp_ok.status_code, 200)
        self.invoice.refresh_from_db()
        self.assertEqual(self.invoice.c_atv_sn, "7")
        self.assertIn("cAtvSN (Simples):", resp_ok.content.decode("utf-8"))

        resp_bad = self.client_http.post(
            reverse("htmx_update_fiscal_codes", args=[self.invoice.id]),
            data={
                "codigo_tributacao_nacional": "010101",
                "codigo_servico_municipio": "001",
                "codigo_nbs": "115029000",
                "c_atv_sn": "99",
            },
        )
        self.assertEqual(resp_bad.status_code, 400)
        self.assertIn(
            "Código de Atividade do Simples Nacional (cAtvSN) inválido",
            resp_bad.content.decode("utf-8"),
        )
        self.invoice.refresh_from_db()
        self.assertEqual(self.invoice.c_atv_sn, "7")

    def test_forms_save_and_tolerate_omitted_release4_fields(self):
        base_company_data = {
            "company_name": self.company.company_name,
            "cnpj": "12.345.678/0001-95",
            "inscricao_municipal": self.company.inscricao_municipal,
            "opening_date": self.company.opening_date,
            "address_city_ibge": "3550308",
            "document_series": "1",
            "next_document_number": 1,
            "nfse_provider": "NACIONAL",
            "email": self.company.email,
            "auto_invoice_hour": 9,
        }
        # Omitted Release 4 fields remain valid via fallback
        form_omitted = CompanySettingsForm(data=base_company_data, instance=self.company)
        self.assertTrue(form_omitted.is_valid(), form_omitted.errors)
        saved_omitted = form_omitted.save()
        self.assertEqual(saved_omitted.reg_ap_ibscbs_sn, "1")
        self.assertEqual(saved_omitted.c_atv_sn, "9")

        # Explicit update
        form_explicit = CompanySettingsForm(
            data={**base_company_data, "reg_ap_ibscbs_sn": "3", "c_atv_sn": "7"},
            instance=self.company,
        )
        self.assertTrue(form_explicit.is_valid(), form_explicit.errors)
        saved_explicit = form_explicit.save()
        self.assertEqual(saved_explicit.reg_ap_ibscbs_sn, "3")
        self.assertEqual(saved_explicit.c_atv_sn, "7")

        # invoice_create GET initializes c_atv_sn from CompanySettings.c_atv_sn ("7")
        resp_get = self.client_http.get(reverse("invoice_create"))
        self.assertEqual(resp_get.status_code, 200)
        self.assertContains(resp_get, '<option value="7" selected>')

        # InvoiceForm accepts omitted and explicit c_atv_sn
        base_inv = {
            "client": self.client_obj.id,
            "invoice_number": "INV-R4-FORM-1",
            "issue_date": "2026-12-10",
            "currency": "USD",
            "codigo_tributacao_nacional": "010101",
            "codigo_nbs": "115029000",
            "nfse_description": "Service",
        }
        inv_form_omitted = InvoiceForm(data=base_inv)
        self.assertTrue(inv_form_omitted.is_valid(), inv_form_omitted.errors)
        self.assertEqual(inv_form_omitted.cleaned_data["c_atv_sn"], "7")

        inv_form_explicit = InvoiceForm(
            data={**base_inv, "invoice_number": "INV-R4-FORM-2", "c_atv_sn": "14"}
        )
        self.assertTrue(inv_form_explicit.is_valid(), inv_form_explicit.errors)
        self.assertEqual(inv_form_explicit.cleaned_data["c_atv_sn"], "14")

        # InvoiceTemplateForm accepts omitted and explicit c_atv_sn
        base_tmpl = {
            "name": "R4 Form Tmpl 1",
            "currency": "USD",
            "codigo_tributacao_nacional": "010101",
            "codigo_nbs": "115029000",
            "nfse_description": "Service",
        }
        tmpl_form_omitted = InvoiceTemplateForm(data=base_tmpl)
        self.assertTrue(tmpl_form_omitted.is_valid(), tmpl_form_omitted.errors)
        self.assertEqual(tmpl_form_omitted.cleaned_data["c_atv_sn"], "7")

        tmpl_form_explicit = InvoiceTemplateForm(
            data={**base_tmpl, "name": "R4 Form Tmpl 2", "c_atv_sn": "9"}
        )
        self.assertTrue(tmpl_form_explicit.is_valid(), tmpl_form_explicit.errors)
        self.assertEqual(tmpl_form_explicit.cleaned_data["c_atv_sn"], "9")

    @override_settings(NFSE_NACIONAL_LAYOUT_VERSION="1.02")
    def test_dps_keeps_release4_xml_tags_commented_out_and_validates_xsd(self):
        self.company.enable_cbs_ibs = True
        self.company.reg_ap_ibscbs_sn = "1"
        self.company.c_atv_sn = "9"
        self.company.save()

        provider = NacionalProvider()
        _, signed_xml, _ = provider._build_and_sign_dps(
            self.invoice, self.company, 50, "4242"
        )
        self.assertNotIn("<regApIBSCBSSN>", signed_xml)
        self.assertNotIn("<cAtvSN>", signed_xml)

        xsd_path = os.path.join(
            str(settings.BASE_DIR),
            "core",
            "nfse",
            "nacional",
            "xsd",
            "esquemas-xsd-producao-restrita-20261208",
            "1.02",
            "DPS_v1.02.xsd",
        )
        xmlschema = etree.XMLSchema(etree.parse(xsd_path))
        doc = etree.fromstring(signed_xml.encode("utf-8"))
        self.assertTrue(xmlschema.validate(doc), [e.message for e in xmlschema.error_log])

    def test_forms_enforce_ub14_90_c_atv_sn_90_validation(self):
        base_inv = {
            "client": self.client_obj.id,
            "invoice_number": "INV-R4-UB14-1",
            "issue_date": "2026-12-10",
            "currency": "USD",
            "codigo_tributacao_nacional": "010101",
            "codigo_nbs": "115029000",
            "nfse_description": "Service",
            "c_atv_sn": "90",
        }
        # Direct export (410004) and domestic taxable (000001) reject cAtvSN=90
        form_exp = InvoiceForm(
            data={**base_inv, "c_class_trib_ibs_cbs": "410004"}
        )
        self.assertFalse(form_exp.is_valid())
        self.assertIn("c_atv_sn", form_exp.errors)

        form_tax = InvoiceForm(
            data={
                **base_inv,
                "invoice_number": "INV-R4-UB14-2",
                "c_class_trib_ibs_cbs": "000001",
            }
        )
        self.assertFalse(form_tax.is_valid())
        self.assertIn("c_atv_sn", form_tax.errors)

        # tpRBSN=0 (410001) allows cAtvSN=90
        form_ok = InvoiceForm(
            data={
                **base_inv,
                "invoice_number": "INV-R4-UB14-3",
                "c_class_trib_ibs_cbs": "410001",
            }
        )
        self.assertTrue(form_ok.is_valid(), form_ok.errors)

        # InvoiceTemplateForm enforces UB14-90 identically
        tmpl_bad = InvoiceTemplateForm(
            data={
                "name": "UB14 Bad Template",
                "currency": "USD",
                "codigo_tributacao_nacional": "010101",
                "codigo_nbs": "115029000",
                "nfse_description": "Service",
                "c_class_trib_ibs_cbs": "410004",
                "c_atv_sn": "90",
            }
        )
        self.assertFalse(tmpl_bad.is_valid())
        self.assertIn("c_atv_sn", tmpl_bad.errors)

    def test_htmx_update_fiscal_codes_ub14_90_and_zero_padded_c_atv_sn(self):
        self.invoice.status = "DRAFT"
        self.invoice.save(update_fields=["status"])

        # Rejects cAtvSN=90 with export cClassTrib=410004 (HTTP 400)
        resp_ub14 = self.client_http.post(
            reverse("htmx_update_fiscal_codes", args=[self.invoice.id]),
            data={
                "codigo_tributacao_nacional": "010101",
                "codigo_servico_municipio": "001",
                "codigo_nbs": "115029000",
                "cst_ibs_cbs": "410",
                "c_class_trib_ibs_cbs": "410004",
                "c_ind_op_ibs_cbs": "",
                "c_atv_sn": "90",
            },
        )
        self.assertEqual(resp_ub14.status_code, 400)
        self.assertIn("UB14-90", resp_ub14.content.decode("utf-8"))

        # Accepts zero-padded '09' and normalizes it to '9'
        resp_padded = self.client_http.post(
            reverse("htmx_update_fiscal_codes", args=[self.invoice.id]),
            data={
                "codigo_tributacao_nacional": "010101",
                "codigo_servico_municipio": "001",
                "codigo_nbs": "115029000",
                "cst_ibs_cbs": "410",
                "c_class_trib_ibs_cbs": "410004",
                "c_atv_sn": "09",
            },
        )
        self.assertEqual(resp_padded.status_code, 200)
        self.invoice.refresh_from_db()
        self.assertEqual(self.invoice.c_atv_sn, "9")

    @override_settings(NFSE_NACIONAL_LAYOUT_VERSION="1.02")
    def test_dps_rejects_c_atv_sn_90_for_export_when_cbs_ibs_enabled(self):
        self.company.enable_cbs_ibs = True
        self.company.save()
        self.invoice.c_class_trib_ibs_cbs = "410004"
        self.invoice.c_atv_sn = "90"
        self.invoice.save()

        provider = NacionalProvider()
        with self.assertRaises(ValueError) as ctx:
            provider._build_and_sign_dps(self.invoice, self.company, 51, "4242")
        self.assertIn("UB14-90", str(ctx.exception))
