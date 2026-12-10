import re
import uuid
from datetime import date, datetime, timedelta
from decimal import Decimal
from django.db import models
from django.conf import settings
from core.fields import EncryptedTextField
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator, RegexValidator
from django.utils import timezone
from core.utils.rounding import round_money

numeric_series_validator = RegexValidator(
    r"^\d{1,5}$", "A série deve conter apenas dígitos numéricos (1 a 5 dígitos)."
)


def series_range_validator(value):
    if value is not None and str(value).strip() != "":
        try:
            val = int(value)
            if not (1 <= val <= 49999):
                raise ValidationError(
                    "Série deve estar entre 1 e 49999 (faixa de emissão via API — erro E0010)."
                )
        except ValueError:
            pass


PAULISTANA_EMISSION_END_DATE = date(2026, 11, 1)


def paulistana_emission_blocked(today=None):
    if today is None:
        today = timezone.localdate()
    elif isinstance(today, datetime):
        today = today.date()
    return today >= PAULISTANA_EMISSION_END_DATE


ALLOWED_PROVIDERS_BY_IBGE = {
    "3550308": ["PAULISTANA", "NACIONAL"],
}

REG_AP_IBSCBS_SN_CHOICES = [
    ("1", "1 - IBS e CBS apurados pelo Simples Nacional"),
    ("2", "2 - CBS apurada pelo SN e IBS pelo regime regular"),
    ("3", "3 - IBS e CBS apurados pelo regime regular"),
]

C_ATV_SN_CHOICES = [
    ("7", "7 - Serviços com ISS (exclusivamente Anexo III)"),
    ("8", "8 - Serviços contábeis com ISS fixo (Anexo III)"),
    ("9", "9 - Serviços sujeitos ao Fator R (Anexo III ou V)"),
    ("10", "10 - Transporte municipal de passageiros - 16.01 (Anexo III)"),
    ("11", "11 - Locação de bens móveis / sem ISS (Anexo III)"),
    ("12", "12 - Construção civil - 7.02 e 7.05 (Anexo III)"),
    ("13", "13 - Construção civil - 7.02 e 7.05 (Anexo IV)"),
    ("14", "14 - Prestação de serviços (Anexo IV)"),
    ("90", "90 - Operações não tributadas"),
]


def get_allowed_providers(ibge_code):
    return ALLOWED_PROVIDERS_BY_IBGE.get(str(ibge_code), ["NACIONAL"])


DEFAULT_NFSE_DESCRIPTION_TEMPLATE = (
    "Serviços de desenvolvimento de software. Referente ao período de {{ prev_month_start }} a {{ prev_month_end }}.\n"
    "Serviço prestado exclusivamente para o exterior, não será usado no Brasil.\n\n"
    "Valor em moeda estrangeira: {{ currency }} {{ value_original }}\n"
    "Taxa de conversão: {{ exchange_rate }}\n"
    "Valor em Reais: R$ {{ value_brl }}\n\n"
    "Invoice n° {{ invoice_number }} - emitida em {{ invoice_date }}.\n\n"
    "Valor líquido da Nota Fiscal = R$ {{ value_brl }}.\n\n"
    " - Conforme Lei 12.741/2012, o percentual total de impostos incidentes neste serviço prestado é de aproximadamente {{ nominal_tax_rate }}%"
)


class CompanySettings(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company_name = models.CharField(max_length=255)
    cnpj = models.CharField(max_length=20)
    inscricao_municipal = models.CharField(max_length=20)
    opening_date = models.DateField()

    address_tipo_logradouro = models.CharField(max_length=10, blank=True, default="")
    address_line1 = models.CharField(max_length=50, blank=True, default="")
    address_number = models.CharField(max_length=10, blank=True, default="")
    address_line2 = models.CharField(max_length=30, blank=True, default="")
    address_neighborhood = models.CharField(max_length=30, blank=True, default="")
    address_uf = models.CharField(max_length=2, blank=True, default="")
    address_cep = models.CharField(max_length=8, blank=True, default="")
    address_city = models.CharField(max_length=60, blank=True, default="")

    email = models.EmailField()
    phone_number = models.CharField(
        max_length=20,
        blank=True,
        default="",
        help_text="Telefone de contato da empresa",
    )

    next_document_number = models.IntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        help_text="Next RPS/DPS number to be used for new invoices",
    )
    nfse_provider = models.CharField(
        max_length=20,
        choices=[("PAULISTANA", "Paulistana"), ("NACIONAL", "Sefin Nacional")],
        default="NACIONAL",
    )
    document_series = models.CharField(
        max_length=5,
        default="1",
        validators=[numeric_series_validator, series_range_validator],
        help_text="Série numérica do RPS/DPS (1 a 5 dígitos)",
    )

    address_city_ibge = models.CharField(
        max_length=7,
        default="3550308",
        help_text="Código IBGE do município emissor (ex: 3550308 para São Paulo)",
    )


    pfx_cert_pem = models.TextField(
        blank=True, null=True, help_text="Certificado Público em formato PEM"
    )
    pfx_key_pem = EncryptedTextField(
        blank=True, null=True, help_text="Chave Privada em formato PEM"
    )
    certificate_valid_until = models.DateTimeField(
        blank=True, null=True, help_text="Data de validade do certificado"
    )

    debug_email = models.EmailField(
        blank=True,
        null=True,
        help_text="If set, all emails are redirected here for debugging.",
    )
    debug_mode = models.BooleanField(
        default=False,
        help_text="Enable debug mode (routes emails to debug email and uses test NFS-e API)",
    )

    auto_finalize_invoices = models.BooleanField(
        default=False,
        help_text="Automatically finalize DRAFT invoices on their issue date.",
    )
    auto_send_emails = models.BooleanField(
        default=False,
        help_text="Automatically send emails after finalizing an invoice.",
    )
    auto_emit_nfse = models.BooleanField(
        default=False,
        help_text="Automatically emit NFS-e after finalizing an invoice.",
    )
    auto_invoice_hour = models.IntegerField(
        default=9,
        validators=[MinValueValidator(0), MaxValueValidator(23)],
        help_text="Hour of the day (0-23) to run the automatic invoice finalization.",
    )
    last_adn_nsu = models.BigIntegerField(
        default=0,
        help_text="Último NSU processado na distribuição ADN do Sefin Nacional",
    )
    enable_cbs_ibs = models.BooleanField(
        default=False,
        help_text="Habilita o preenchimento do grupo IBS/CBS na DPS Nacional (Reforma Tributária).",
    )
    reg_ap_ibscbs_sn = models.CharField(
        max_length=1,
        choices=REG_AP_IBSCBS_SN_CHOICES,
        default="1",
        help_text="Regime de apuração tributária do IBS e da CBS pelo Simples Nacional (regApIBSCBSSN - NT009 Release 4).",
    )
    c_atv_sn = models.CharField(
        max_length=2,
        choices=C_ATV_SN_CHOICES,
        default="9",
        help_text="Código padrão da atividade do Simples Nacional conforme LC 123/2006 (cAtvSN - NT009 Release 4).",
    )

    class Meta:
        verbose_name = "Configuração da Empresa"
        verbose_name_plural = "Configurações da Empresa"

    def clean(self):
        super().clean()
        if not self.pk and CompanySettings.objects.exists():
            raise ValidationError("Só pode existir uma configuração de empresa.")

    @property
    def allowed_providers(self):
        return get_allowed_providers(self.address_city_ibge)

    @property
    def phoneNumber(self):
        return self.phone_number

    @phoneNumber.setter
    def phoneNumber(self, value):
        self.phone_number = value

    @classmethod
    def load(cls):
        instance = cls.objects.first()
        if instance and getattr(settings, "FORCE_DEBUG_MODE", False):
            instance.debug_mode = True
            instance.document_series = "4242"
        return instance

    def save(self, *args, **kwargs):
        if getattr(settings, "FORCE_DEBUG_MODE", False):
            self.debug_mode = True
            self.document_series = "4242"
        super().save(*args, **kwargs)
        from django.core.cache import cache

        cache.delete("company_settings_exists")

    def delete(self, *args, **kwargs):
        super().delete(*args, **kwargs)
        from django.core.cache import cache

        cache.delete("company_settings_exists")

    @property
    def cnpj_clean(self) -> str:
        """Returns the 14-character alphanumeric CNPJ without punctuation, uppercase."""
        return re.sub(r"[^0-9a-zA-Z]", "", self.cnpj or "").upper()

    def __str__(self):
        return self.company_name


class Client(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    nif = models.CharField(
        max_length=40,
        blank=True,
        default="",
        verbose_name="NIF",
        help_text="Número de Identificação Fiscal no exterior (NIF / Tax ID)",
    )

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    address_line1 = models.CharField(max_length=50, blank=True, default="")
    address_number = models.CharField(max_length=10, blank=True, default="")
    address_line2 = models.CharField(max_length=30, blank=True, default="")
    address_neighborhood = models.CharField(max_length=30, blank=True, default="")

    # Nacional fields for foreign addresses
    address_country_code = models.CharField(
        max_length=2,
        blank=True,
        default="",
        help_text="ISO 3166-1 alpha-2 code (e.g. CA)",
    )
    country = models.CharField(max_length=100, blank=True, default="")

    address_postal_code = models.CharField(max_length=11, blank=True, default="")
    address_city = models.CharField(max_length=60, blank=True, default="")
    address_state_province = models.CharField(max_length=50, blank=True, default="")

    email = models.EmailField(blank=True, null=True)
    email_cc = models.TextField(
        blank=True, default="", help_text="Comma-separated list of CC emails"
    )

    def clean(self):
        if self.nif:
            self.nif = self.nif.strip()
        if not self.address_neighborhood:
            raise ValidationError(
                {"address_neighborhood": "Bairro is mandatory for NFS-e Nacional."}
            )
        super().clean()

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Invoice(models.Model):
    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Rascunho"
        PROCESSING = "PROCESSING", "Processando"
        FINALIZED = "FINALIZED", "Finalizado"
        CANCELED = "CANCELED", "Cancelado"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    client = models.ForeignKey(
        Client, on_delete=models.PROTECT, related_name="invoices"
    )
    invoice_number = models.CharField(max_length=50, unique=True)
    issue_date = models.DateField(db_index=True)
    currency = models.CharField(max_length=10, default="CAD")
    exchange_rate_to_brl = models.DecimalField(
        max_digits=10,
        decimal_places=4,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("0.0001"))],
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.DRAFT, db_index=True
    )

    task_id = models.CharField(
        max_length=255,
        blank=True,
        default="",
        db_index=True,
        help_text="ID of the celery task currently processing this invoice.",
    )
    task_retry_count = models.PositiveSmallIntegerField(
        default=0, help_text="Number of times the current task has been retried."
    )

    document_number = models.IntegerField(
        null=True, blank=True, help_text="RPS/DPS Number"
    )
    document_series = models.CharField(
        max_length=5,
        default="1",
        blank=True,
        validators=[numeric_series_validator, series_range_validator],
        help_text="Série numérica do RPS/DPS (1 a 5 dígitos)",
    )
    protocolo_envio = models.CharField(
        max_length=100,
        blank=True,
        default="",
        help_text="Protocol returned when batch is sent to prefeitura",
    )
    bank_details = models.TextField(
        blank=True,
        default="",
        help_text="Dados bancários / instruções de pagamento (suporta Markdown).",
    )
    nfse_description = models.TextField(
        default="Descrição dos Serviços",
        help_text="Texto / discriminação dos serviços para a NFS-e (suporta macros).",
    )
    codigo_tributacao_nacional = models.CharField(
        max_length=6,
        default="",
        help_text="Código de tributação nacional do ISSQN (LC 116)",
    )
    codigo_servico_municipio = models.CharField(
        max_length=50,
        blank=True,
        default="",
        help_text="Código de tributação municipal do serviço",
    )
    codigo_nbs = models.CharField(
        max_length=9,
        default="",
        help_text="Código NBS correspondente ao serviço prestado",
    )
    cst_ibs_cbs = models.CharField(
        max_length=3,
        blank=True,
        default="410",
        help_text="Código de Situação Tributária (CST) do IBS/CBS",
    )
    c_class_trib_ibs_cbs = models.CharField(
        max_length=6,
        blank=True,
        default="410004",
        help_text="Código de Classificação Tributária (cClassTrib) do IBS/CBS",
    )
    c_ind_op_ibs_cbs = models.CharField(
        max_length=6,
        blank=True,
        default="100301",
        help_text="Código Indicador da Operação (cIndOp) do IBS/CBS",
    )
    c_atv_sn = models.CharField(
        max_length=2,
        choices=C_ATV_SN_CHOICES,
        blank=True,
        default="9",
        help_text="Código da atividade do Simples Nacional conforme LC 123/2006 (cAtvSN - NT009 Release 4)",
    )

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Fatura"
        verbose_name_plural = "Faturas"
        ordering = ["-issue_date"]
        indexes = [
            models.Index(fields=["status", "issue_date"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["document_number", "document_series"],
                name="unique_document",
                condition=models.Q(document_number__isnull=False),
            )
        ]

    @property
    def total_foreign(self):
        return sum(
            (item.total_price_foreign for item in self.items.all()),
            Decimal("0.00"),
        )

    @property
    def total_brl(self):
        if self.exchange_rate_to_brl:
            return round_money(self.total_foreign * self.exchange_rate_to_brl)
        return None

    @property
    def is_draft(self):
        return self.status == "DRAFT"

    @property
    def is_finalized(self):
        return self.status == "FINALIZED"

    @property
    def is_canceled(self):
        return self.status == "CANCELED"

    @property
    def can_be_canceled(self):
        if self.status in ["CANCELED", "DRAFT", "PROCESSING"]:
            return False
        if hasattr(self, "nota_fiscal") and self.nota_fiscal:
            return self.nota_fiscal.can_be_canceled
        return True

    @property
    def nfse_provider_type(self):
        if hasattr(self, "nota_fiscal") and self.nota_fiscal:
            return self.nota_fiscal.provider_type
        company = CompanySettings.load()
        return company.nfse_provider if company else "PAULISTANA"

    @property
    def bank_details_html(self):
        if not self.bank_details:
            return ""
        from core.templatetags.core_tags import render_markdown_text

        return render_markdown_text(self.bank_details)

    @classmethod
    def create_from_template(
        cls,
        template: "InvoiceTemplate",
        client=None,
        issue_date=None,
        invoice_number=None,
        **kwargs,
    ) -> "Invoice":
        """Creates a new Invoice and corresponding InvoiceItems populated from an InvoiceTemplate."""
        if issue_date is None:
            issue_date = timezone.localdate()
        if invoice_number is None:
            invoice_number = f"INV-{uuid.uuid4().hex[:6].upper()}"

        invoice_data = {
            "client": client,
            "invoice_number": invoice_number,
            "issue_date": issue_date,
            "currency": template.currency,
            "bank_details": template.bank_details,
            "nfse_description": template.nfse_description,
            "codigo_tributacao_nacional": template.codigo_tributacao_nacional,
            "codigo_servico_municipio": template.codigo_servico_municipio,
            "codigo_nbs": template.codigo_nbs,
            "cst_ibs_cbs": template.cst_ibs_cbs,
            "c_class_trib_ibs_cbs": template.c_class_trib_ibs_cbs,
            "c_ind_op_ibs_cbs": template.c_ind_op_ibs_cbs,
            "c_atv_sn": template.c_atv_sn,
        }
        invoice_data.update(kwargs)
        invoice = cls.objects.create(**invoice_data)

        for item in template.items.all():
            InvoiceItem.objects.create(
                invoice=invoice,
                description=item.description,
                quantity=item.quantity,
                unit_price_foreign=item.unit_price_foreign,
            )
        return invoice

    def __str__(self):
        return f"Invoice {self.invoice_number} - {self.client.name}"


class InvoiceItem(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="items")
    description = models.TextField()
    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("1.00"),
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    unit_price_foreign = models.DecimalField(
        max_digits=15, decimal_places=2, validators=[MinValueValidator(Decimal("0.00"))]
    )

    @property
    def total_price_foreign(self):
        return round_money(self.quantity * self.unit_price_foreign)

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def clean(self):
        if (
            self.invoice_id
            and hasattr(self, "invoice")
            and self.invoice
            and self.invoice.status != "DRAFT"
        ):
            raise ValidationError(
                "Itens só podem ser alterados em invoices em rascunho."
            )
        super().clean()

    def delete(self, *args, **kwargs):
        if self.invoice.status != "DRAFT":
            raise ValidationError(
                "Não é possível remover itens de uma fatura que não está em rascunho."
            )
        super().delete(*args, **kwargs)

    class Meta:
        verbose_name = "Item de Fatura"
        verbose_name_plural = "Itens de Fatura"
        ordering = ["id"]

    def __str__(self):
        return self.description


class NotaFiscal(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    invoice = models.OneToOneField(
        Invoice,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="nota_fiscal",
    )

    nf_number = models.CharField(max_length=50, db_index=True)
    issue_date = models.DateField(db_index=True)
    amount_brl = models.DecimalField(
        max_digits=15, decimal_places=2, validators=[MinValueValidator(Decimal("0.00"))]
    )
    is_export = models.BooleanField(
        default=True, help_text="Exempts PIS, COFINS, ISS from DAS"
    )
    description = models.TextField()
    verification_code = models.CharField(
        max_length=100,
        blank=True,
        default="",
        help_text="Código de Verificação retornado pela prefeitura",
    )

    # Metadados Fiscais
    chave_acesso_nacional = models.CharField(max_length=100, blank=True, default="")
    data_hora_autorizacao = models.DateTimeField(blank=True, null=True)

    # Serviço
    codigo_tributacao_nacional = models.CharField(max_length=50, blank=True, default="")
    codigo_servico_municipio = models.CharField(max_length=50, blank=True, default="")
    codigo_nbs = models.CharField(max_length=20, blank=True, default="")

    # Reforma Tributária (CBS/IBS)
    cst_ibs_cbs = models.CharField(max_length=3, blank=True, default="")
    c_class_trib_ibs_cbs = models.CharField(max_length=6, blank=True, default="")
    c_ind_op_ibs_cbs = models.CharField(max_length=6, blank=True, default="")

    # Financeiro e Impostos
    aliquota_iss = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True
    )
    valor_iss = models.DecimalField(
        max_digits=15, decimal_places=2, null=True, blank=True
    )

    # Camada de Arquivos (Blob Storage)
    xml_autorizacao = models.FileField(upload_to="nfs_e/xmls/", blank=True, null=True)
    danfse_pdf = models.FileField(upload_to="nfs_e/pdfs/", blank=True, null=True)

    is_canceled = models.BooleanField(
        default=False, help_text="Indicates if the NFS-e has been canceled."
    )
    cancelation_date = models.DateTimeField(blank=True, null=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Nota Fiscal"
        verbose_name_plural = "Notas Fiscais"
        ordering = ["-issue_date"]
        indexes = [
            models.Index(fields=["issue_date", "is_canceled"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["chave_acesso_nacional"],
                condition=~models.Q(chave_acesso_nacional=""),
                name="unique_non_empty_chave_acesso_nacional",
            ),
        ]

    @property
    def can_be_canceled(self):
        if self.is_canceled:
            return False
        auth_time = self.data_hora_autorizacao or self.created_at
        if not auth_time and self.issue_date:
            auth_time = timezone.make_aware(
                datetime.combine(self.issue_date, datetime.min.time())
            )
        if auth_time:
            if timezone.is_naive(auth_time):
                auth_time = timezone.make_aware(auth_time)
            if timezone.now() - auth_time > timedelta(hours=24):
                return False
        return True

    @property
    def provider_type(self):
        # In the 50-digit Chave de Acesso Nacional, index 7 (8th digit) is ambGer:
        # '1' = Sistema Próprio Municipal (Paulistana), '2' = Sefin Nacional (ADN)
        if self.chave_acesso_nacional and len(self.chave_acesso_nacional) == 50:
            amb_ger = self.chave_acesso_nacional[7]
            if amb_ger == "2":
                return "NACIONAL"
            if amb_ger == "1":
                return "PAULISTANA"
        if self.verification_code and self.verification_code != self.chave_acesso_nacional:
            return "PAULISTANA"
        if self.chave_acesso_nacional:
            return "NACIONAL"
        company = CompanySettings.load()
        return company.nfse_provider if company else "PAULISTANA"

    def __str__(self):
        return f"NF {self.nf_number} - R$ {self.amount_brl}"


class NotaFiscalEvent(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nota_fiscal = models.ForeignKey(
        NotaFiscal,
        on_delete=models.CASCADE,
        related_name="events",
    )
    nsu = models.BigIntegerField(null=True, blank=True, db_index=True)
    id_evento = models.CharField(max_length=100, blank=True, default="")
    tipo_evento = models.CharField(max_length=100, blank=True, default="")
    codigo_evento = models.CharField(max_length=20, blank=True, default="")
    n_seq_evento = models.IntegerField(default=1)
    dh_evento = models.DateTimeField(null=True, blank=True)
    descricao = models.CharField(max_length=255, blank=True, default="")
    codigo_motivo = models.CharField(max_length=20, blank=True, default="")
    motivo = models.TextField(blank=True, default="")
    raw_xml = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "Evento de Nota Fiscal"
        verbose_name_plural = "Eventos de Nota Fiscal"
        ordering = ["dh_evento", "nsu", "created_at"]

    @property
    def is_cancellation(self):
        return (
            self.codigo_evento in ("101101", "e101101")
            or "CANCEL" in (self.tipo_evento or "").upper()
            or "CANCEL" in (self.descricao or "").upper()
        )

    def __str__(self):
        return f"Evento {self.tipo_evento or self.codigo_evento} para NF {self.nota_fiscal.nf_number}"


class MonthlyConsolidation(models.Model):
    class Status(models.TextChoices):
        CONSOLIDATED = "CONSOLIDATED", "Consolidado"
        OUTDATED = "OUTDATED", "Desatualizado - Requer Recálculo"

    class Annex(models.TextChoices):
        ANNEX_III = "ANNEX_III", "Anexo III (Fator R >= 28%)"
        ANNEX_V = "ANNEX_V", "Anexo V (Fator R < 28%)"

    month_year = models.DateField(unique=True, help_text="First day of the month")
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.OUTDATED
    )
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, null=True)

    total_revenue_internal = models.DecimalField(
        max_digits=15, decimal_places=2, default=Decimal("0.00")
    )
    total_revenue_export = models.DecimalField(
        max_digits=15, decimal_places=2, default=Decimal("0.00")
    )

    @property
    def total_revenue(self):
        return self.total_revenue_internal + self.total_revenue_export

    rbt12 = models.DecimalField(
        max_digits=15, decimal_places=2, default=Decimal("0.00")
    )
    fator_r_ratio = models.DecimalField(
        max_digits=7, decimal_places=2, default=Decimal("0.00")
    )
    fator_r_payroll_sum = models.DecimalField(
        max_digits=15, decimal_places=2, default=Decimal("0.00")
    )
    fator_r_cpp_sum = models.DecimalField(
        max_digits=15, decimal_places=2, default=Decimal("0.00")
    )

    actual_pro_labore_paid = models.DecimalField(
        max_digits=15, decimal_places=2, default=Decimal("0.00")
    )
    applied_annex = models.CharField(
        max_length=20, choices=Annex.choices, null=True, blank=True
    )

    inss_tax = models.DecimalField(
        max_digits=15, decimal_places=2, default=Decimal("0.00")
    )
    irrf_tax = models.DecimalField(
        max_digits=15, decimal_places=2, default=Decimal("0.00")
    )
    das_tax = models.DecimalField(
        max_digits=15, decimal_places=2, default=Decimal("0.00")
    )
    das_cpp_tax = models.DecimalField(
        max_digits=15, decimal_places=2, default=Decimal("0.00")
    )

    esocial_synced = models.BooleanField(
        default=False, verbose_name="Sincronizado com eSocial"
    )
    esocial_s1299_recibo = models.CharField(
        max_length=40, blank=True, default="", verbose_name="Recibo S-1299 eSocial"
    )
    esocial_inss_tax = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="INSS Informado no eSocial (R$)",
    )
    esocial_irrf_tax = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="IRRF Informado no eSocial (R$)",
    )
    esocial_synced_at = models.DateTimeField(
        null=True, blank=True, verbose_name="Data da Sincronização eSocial"
    )
    esocial_s5011_xml = models.TextField(
        blank=True, default="", verbose_name="XML do Evento S-5011"
    )
    esocial_s5012_xml = models.TextField(
        blank=True, default="", verbose_name="XML do Evento S-5012"
    )

    @property
    def total_tax(self):
        return self.das_tax + self.inss_tax + self.irrf_tax

    @property
    def esocial_discrepancy_warning(self):
        """Returns a warning message if calculated INSS or IRRF differs from eSocial reported taxes by > R$ 0.05."""
        if not self.esocial_synced:
            return None
        diffs = []
        if self.esocial_inss_tax is not None:
            diff_inss = abs((self.inss_tax or Decimal("0.00")) - self.esocial_inss_tax)
            if diff_inss > Decimal("0.05"):
                diffs.append(
                    f"INSS calculado R$ {self.inss_tax:.2f} vs eSocial R$ {self.esocial_inss_tax:.2f}"
                )
        if self.esocial_irrf_tax is not None:
            diff_irrf = abs((self.irrf_tax or Decimal("0.00")) - self.esocial_irrf_tax)
            if diff_irrf > Decimal("0.05"):
                diffs.append(
                    f"IRRF calculado R$ {self.irrf_tax:.2f} vs eSocial R$ {self.esocial_irrf_tax:.2f}"
                )
        if diffs:
            return "Divergência com eSocial: " + " | ".join(diffs)
        return None

    def clean(self):
        super().clean()
        if self.month_year and self.month_year.day != 1:
            raise ValidationError(
                {"month_year": "O campo month_year deve ser o primeiro dia do mês."}
            )

    class Meta:
        ordering = ["-month_year"]

    def __str__(self):
        return f"Consolidação: {self.month_year.strftime('%B %Y')} - {self.status}"


class NfseLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.SET_NULL,
        related_name="nfse_logs",
        null=True,
        blank=True,
    )
    nota_fiscal = models.ForeignKey(
        "NotaFiscal",
        on_delete=models.SET_NULL,
        related_name="nfse_logs",
        null=True,
        blank=True,
    )
    payload_enviado = models.TextField(blank=True, default="")
    payload_retorno = models.TextField(blank=True, default="")
    erro_mensagem = models.TextField(blank=True, default="")
    origem = models.CharField(
        max_length=255, blank=True, default="", help_text="Origin (User/IP)"
    )
    created_at = models.DateTimeField(default=timezone.now, db_index=True)

    @property
    def is_success(self):
        if self.erro_mensagem:
            return False
        if self.payload_retorno:
            try:
                import json
                data = json.loads(self.payload_retorno)
                if isinstance(data, dict):
                    if (
                        data.get("erros")
                        or data.get("Erros")
                        or data.get("erro")
                        or data.get("Erro")
                        or data.get("errors")
                    ):
                        return False
            except Exception:
                pass
        return True

    @property
    def display_error(self):
        if self.erro_mensagem:
            return self.erro_mensagem
        if not self.is_success and self.payload_retorno:
            try:
                import json
                data = json.loads(self.payload_retorno)
                if isinstance(data, dict):
                    errs = data.get("erros") or data.get("Erros")
                    if isinstance(errs, list) and errs:
                        err = errs[0]
                        if isinstance(err, dict):
                            cod = err.get("codigo") or err.get("Codigo") or ""
                            desc = err.get("descricao") or err.get("Descricao") or ""
                            comp = err.get("complemento") or err.get("Complemento") or ""
                            msg = f"{cod} - {desc}".strip(" -")
                            if comp:
                                msg = f"{msg} ({comp})" if msg else str(comp)
                            return msg
            except Exception:
                pass
        return ""

    class Meta:
        verbose_name = "Log NFS-e"
        verbose_name_plural = "Logs NFS-e"
        ordering = ["-created_at"]

    def __str__(self):
        target = (
            self.invoice.invoice_number
            if self.invoice
            else (self.nota_fiscal.nf_number if self.nota_fiscal else "Unknown")
        )
        return f"Log for {target} at {self.created_at}"


class ApiLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    endpoint = models.URLField(max_length=2000)
    method = models.CharField(max_length=10)
    request_payload = models.TextField(blank=True, null=True)
    response_payload = models.TextField(blank=True, null=True)
    status_code = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now, db_index=True)

    def __str__(self):
        return f"{self.method} {self.endpoint} - {self.status_code}"


class EmailTemplate(models.Model):
    TEMPLATE_TYPE_CHOICES = [
        ("CLIENT_INVOICE_ISSUED", "Client: Invoice Issued"),
        ("COMPANY_INVOICE_ISSUED", "Company: Invoice Issued"),
        ("COMPANY_CANCEL_FAILED", "Company: Cancel Failed"),
        ("COMPANY_FAILSAFE_TRIGGERED", "Company: Failsafe Triggered"),
        ("COMPANY_NFSE_ISSUED", "Company: NFS-e Issued"),
        ("COMPANY_NFSE_FAILED", "Company: NFS-e Failed"),
    ]
    LANGUAGE_CHOICES = [
        ("en", "English"),
        ("pt-br", "Portuguese (Brazil)"),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    template_type = models.CharField(
        max_length=50,
        unique=True,
        choices=TEMPLATE_TYPE_CHOICES,
        help_text="Internal identifier for the email type",
    )
    name = models.CharField(max_length=255, help_text="Human-readable name")
    language = models.CharField(max_length=10, choices=LANGUAGE_CHOICES, default="en")
    subject = models.CharField(max_length=255)
    body = models.TextField(
        help_text="Use {{ macros }} like {{ invoice_date }}, {{ prev_month_start }}, etc."
    )

    class Meta:
        verbose_name = "Template de E-mail"
        verbose_name_plural = "Templates de E-mail"

    def __str__(self):
        return f"[{self.get_template_type_display()}] {self.name}"

    def delete(self, *args, **kwargs):
        raise ValidationError("Email templates cannot be deleted.")


class InvoiceTemplate(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, unique=True)
    currency = models.CharField(max_length=10, default="CAD")
    bank_details = models.TextField(
        blank=True,
        default="",
        help_text="Dados bancários / instruções de pagamento (suporta Markdown).",
    )
    nfse_description = models.TextField(
        default="Descrição dos Serviços",
        help_text="Texto / discriminação dos serviços para a NFS-e (suporta macros).",
    )
    codigo_tributacao_nacional = models.CharField(
        max_length=6,
        default="",
        help_text="Código de tributação nacional do ISSQN (LC 116)",
    )
    codigo_servico_municipio = models.CharField(
        max_length=50,
        blank=True,
        default="",
        help_text="Código de tributação municipal do serviço",
    )
    codigo_nbs = models.CharField(
        max_length=9,
        default="",
        help_text="Código NBS correspondente ao serviço prestado",
    )
    cst_ibs_cbs = models.CharField(
        max_length=3,
        blank=True,
        default="410",
        help_text="Código de Situação Tributária (CST) do IBS/CBS",
    )
    c_class_trib_ibs_cbs = models.CharField(
        max_length=6,
        blank=True,
        default="410004",
        help_text="Código de Classificação Tributária (cClassTrib) do IBS/CBS",
    )
    c_ind_op_ibs_cbs = models.CharField(
        max_length=6,
        blank=True,
        default="100301",
        help_text="Código Indicador da Operação (cIndOp) do IBS/CBS",
    )
    c_atv_sn = models.CharField(
        max_length=2,
        choices=C_ATV_SN_CHOICES,
        blank=True,
        default="9",
        help_text="Código da atividade do Simples Nacional conforme LC 123/2006 (cAtvSN - NT009 Release 4)",
    )
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, null=True)

    class Meta:
        verbose_name = "Template de Fatura"
        verbose_name_plural = "Templates de Fatura"
        ordering = ["name"]

    @property
    def bank_details_html(self):
        if not self.bank_details:
            return ""
        from core.templatetags.core_tags import render_markdown_text

        return render_markdown_text(self.bank_details)

    def create_invoice(self, client=None, issue_date=None, invoice_number=None, **kwargs):
        """Creates an Invoice instance from this template."""
        return Invoice.create_from_template(
            template=self,
            client=client,
            issue_date=issue_date,
            invoice_number=invoice_number,
            **kwargs,
        )

    def __str__(self):
        return self.name


class InvoiceTemplateItem(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    template = models.ForeignKey(
        InvoiceTemplate, on_delete=models.CASCADE, related_name="items"
    )
    description = models.TextField(
        help_text="Can contain macros like {{ prev_month_start }}"
    )
    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("1.00"),
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    unit_price_foreign = models.DecimalField(
        max_digits=15, decimal_places=2, validators=[MinValueValidator(Decimal("0.00"))]
    )

    @property
    def total_price_foreign(self):
        return round_money(self.quantity * self.unit_price_foreign)

    def __str__(self):
        return self.description
