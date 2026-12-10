"""Pure-Python port of RFB Simples Nacional RTC calculation & validation logic.

Ported from ReceitaFederal/calculadora-rtc-simples-nacional and Flyway
maintenance scripts V0049, V0050, V0067, V0068, and V0071
(NT 2026.005 v1.00 / NT 009 Release 4 - NFS-e Anexo VI v1.04.02).

Stateless and free of Django ORM dependencies so it can be reused cleanly in
forms, HTMX views, DPS assembly, and standalone tax simulations.
"""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import Enum
from typing import Mapping, Optional

from core.utils.rounding import RFB_ROUNDING_MODE, round_decimal, round_money

# ---------------------------------------------------------------------------
# Numeric & rounding policy (ArredondamentoUtils.java, ABNT NBR 5891)
# ---------------------------------------------------------------------------

ROUNDING_MODE = RFB_ROUNDING_MODE
FISCAL_VALUE_QUANT = Decimal("0.01")
NFSE_RATE_DECIMALS = 2
FATOR_R_THRESHOLD = Decimal("0.28")

TP_DOC_NFE = 55
TP_DOC_NFCE = 65
TP_DOC_NFSE = 91
ENABLED_TP_DOCS = frozenset({TP_DOC_NFE, TP_DOC_NFCE, TP_DOC_NFSE})

ANEXOS_COM_ISS = frozenset({"III", "IV", "V"})


def round_fiscal_value(value: Optional[Decimal]) -> Decimal:
    """Round a monetary/fiscal value to 2 decimal places using ROUND_HALF_EVEN."""
    return round_money(value)


def round_rate(
    value: Optional[Decimal], decimals: Optional[int] = None
) -> Optional[Decimal]:
    """Round an effective tax rate to `decimals` places (HALF_EVEN), or preserve exactness."""
    if value is None:
        return None
    if decimals is None:
        return Decimal(value)
    return round_decimal(value, decimals)


def percent_to_fraction(rate_pct: Decimal) -> Decimal:
    """Convert a percentage value (e.g. 2.50 -> 0.0250) without precision loss."""
    return Decimal(rate_pct) * Decimal("0.01")


def totalize_decimals(*values: Optional[Decimal]) -> Decimal:
    """Exact sum of non-None Decimal values."""
    total = Decimal("0")
    for v in values:
        if v is not None:
            total += Decimal(v)
    return total


# ---------------------------------------------------------------------------
# Enums (neutral regimes, calculation status, rate-pair resolution)
# ---------------------------------------------------------------------------


class RegimeCalculoSimples(str, Enum):
    SN_PLENO = "SN_PLENO"
    SN_SUBLIMITE = "SN_SUBLIMITE"
    PENDENTE = "PENDENTE"
    PENDENTE_SUBLIMITE = "PENDENTE_SUBLIMITE"
    SOMENTE_RECEITA = "SOMENTE_RECEITA"


class DestinoValorSimples(str, Enum):
    DEVIDO = "DEVIDO"
    PENDENTE_SUSPENSO = "PENDENTE_SUSPENSO"
    ZERO = "ZERO"


class EstadoItemSimples(str, Enum):
    CALCULADO = "CALCULADO"
    NAO_CALCULADO = "NAO_CALCULADO"


class MotivoNaoCalculoSimples(str, Enum):
    REGIME_SOMENTE_RECEITA = "REGIME_SOMENTE_RECEITA"
    CATIVSN_AUSENTE = "CATIVSN_AUSENTE"
    CATIVSN_DESCONHECIDO = "CATIVSN_DESCONHECIDO"
    CATIVSN_INADMISSIVEL_NO_DOCUMENTO = "CATIVSN_INADMISSIVEL_NO_DOCUMENTO"
    ANEXO_SEM_ALIQUOTA = "ANEXO_SEM_ALIQUOTA"


class RegraAliquotaSimples(str, Enum):
    DOCUMENTO = "DOCUMENTO"
    ATIVIDADE_NAO_TRIBUTADA = "ATIVIDADE_NAO_TRIBUTADA"
    ANEXO_SEM_ISS = "ANEXO_SEM_ISS"
    ISS_FORA_DO_SIMPLES = "ISS_FORA_DO_SIMPLES"
    ATIVIDADE_SEM_ISS = "ATIVIDADE_SEM_ISS"
    ISS_NAO_INCIDE = "ISS_NAO_INCIDE"
    ISENCAO_MUNICIPAL = "ISENCAO_MUNICIPAL"
    ISS_RETIDO = "ISS_RETIDO"
    PADRAO = "PADRAO"


class TipoAliquotaSimples(str, Enum):
    PAR_UNICO = "PAR_UNICO"
    COM_REDISTRIBUICAO = "COM_REDISTRIBUICAO"
    SEM_REDISTRIBUICAO = "SEM_REDISTRIBUICAO"
    SEM_ALIQUOTA = "SEM_ALIQUOTA"


class MotivoResolucaoAliquota(str, Enum):
    RESOLVIDA = "RESOLVIDA"
    FATOR_R_AUSENTE = "FATOR_R_AUSENTE"
    ATIVIDADE_SEM_ANEXO = "ATIVIDADE_SEM_ANEXO"
    ATIVIDADE_INADMISSIVEL_NO_DOCUMENTO = "ATIVIDADE_INADMISSIVEL_NO_DOCUMENTO"
    ANEXO_SEM_ALIQUOTA = "ANEXO_SEM_ALIQUOTA"


# ---------------------------------------------------------------------------
# Authoritative cAtvSN catalog & normalization (V0049, V0068, V0071)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class AtividadeSimplesInfo:
    code: str
    unpadded_code: str
    description: str
    anexo_sem_fator_r: Optional[str]
    anexo_com_fator_r: Optional[str]
    iss_no_simples: bool
    admite_beneficio_municipal: bool
    nao_tributavel: bool
    admissible_tp_docs: frozenset[int]


ATIVIDADES_SIMPLES_CATALOG: dict[str, AtividadeSimplesInfo] = {
    "01": AtividadeSimplesInfo(
        code="01",
        unpadded_code="1",
        description="Comércio (Anexo I)",
        anexo_sem_fator_r="I",
        anexo_com_fator_r=None,
        iss_no_simples=False,
        admite_beneficio_municipal=False,
        nao_tributavel=False,
        admissible_tp_docs=frozenset({TP_DOC_NFE, TP_DOC_NFCE}),
    ),
    "02": AtividadeSimplesInfo(
        code="02",
        unpadded_code="2",
        description="Indústria (Anexo II)",
        anexo_sem_fator_r="II",
        anexo_com_fator_r=None,
        iss_no_simples=False,
        admite_beneficio_municipal=False,
        nao_tributavel=False,
        admissible_tp_docs=frozenset({TP_DOC_NFE, TP_DOC_NFCE}),
    ),
    "03": AtividadeSimplesInfo(
        code="03",
        unpadded_code="3",
        description="Comércio com substituição tributária/monofasia (Anexo I)",
        anexo_sem_fator_r="I",
        anexo_com_fator_r=None,
        iss_no_simples=False,
        admite_beneficio_municipal=False,
        nao_tributavel=False,
        admissible_tp_docs=frozenset({TP_DOC_NFE, TP_DOC_NFCE}),
    ),
    "04": AtividadeSimplesInfo(
        code="04",
        unpadded_code="4",
        description="Indústria com substituição tributária/monofasia (Anexo II)",
        anexo_sem_fator_r="II",
        anexo_com_fator_r=None,
        iss_no_simples=False,
        admite_beneficio_municipal=False,
        nao_tributavel=False,
        admissible_tp_docs=frozenset({TP_DOC_NFE, TP_DOC_NFCE}),
    ),
    "05": AtividadeSimplesInfo(
        code="05",
        unpadded_code="5",
        description="Serviços de transporte intermunicipal e interestadual (sem DFe vinculado)",
        anexo_sem_fator_r="III",
        anexo_com_fator_r=None,
        iss_no_simples=False,
        admite_beneficio_municipal=False,
        nao_tributavel=False,
        admissible_tp_docs=frozenset(),
    ),
    "06": AtividadeSimplesInfo(
        code="06",
        unpadded_code="6",
        description="Serviços de comunicação (sem DFe vinculado)",
        anexo_sem_fator_r="III",
        anexo_com_fator_r=None,
        iss_no_simples=False,
        admite_beneficio_municipal=False,
        nao_tributavel=False,
        admissible_tp_docs=frozenset(),
    ),
    "07": AtividadeSimplesInfo(
        code="07",
        unpadded_code="7",
        description="Serviços com ISS (exclusivamente Anexo III)",
        anexo_sem_fator_r="III",
        anexo_com_fator_r=None,
        iss_no_simples=True,
        admite_beneficio_municipal=False,
        nao_tributavel=False,
        admissible_tp_docs=frozenset({TP_DOC_NFSE}),
    ),
    "08": AtividadeSimplesInfo(
        code="08",
        unpadded_code="8",
        description="Serviços contábeis com ISS fixo (Anexo III)",
        anexo_sem_fator_r="III",
        anexo_com_fator_r=None,
        iss_no_simples=False,
        admite_beneficio_municipal=False,
        nao_tributavel=False,
        admissible_tp_docs=frozenset({TP_DOC_NFSE}),
    ),
    "09": AtividadeSimplesInfo(
        code="09",
        unpadded_code="9",
        description="Serviços sujeitos ao Fator R (Anexo III ou V)",
        anexo_sem_fator_r="V",
        anexo_com_fator_r="III",
        iss_no_simples=True,
        admite_beneficio_municipal=False,
        nao_tributavel=False,
        admissible_tp_docs=frozenset({TP_DOC_NFSE}),
    ),
    "10": AtividadeSimplesInfo(
        code="10",
        unpadded_code="10",
        description="Transporte municipal de passageiros - 16.01 (Anexo III)",
        anexo_sem_fator_r="III",
        anexo_com_fator_r=None,
        iss_no_simples=True,
        admite_beneficio_municipal=False,
        nao_tributavel=False,
        admissible_tp_docs=frozenset({TP_DOC_NFSE}),
    ),
    "11": AtividadeSimplesInfo(
        code="11",
        unpadded_code="11",
        description="Locação de bens móveis / sem ISS (Anexo III)",
        anexo_sem_fator_r="III",
        anexo_com_fator_r=None,
        iss_no_simples=False,
        admite_beneficio_municipal=False,
        nao_tributavel=False,
        admissible_tp_docs=frozenset({TP_DOC_NFSE}),
    ),
    "12": AtividadeSimplesInfo(
        code="12",
        unpadded_code="12",
        description="Construção civil - 7.02 e 7.05 (Anexo III)",
        anexo_sem_fator_r="III",
        anexo_com_fator_r=None,
        iss_no_simples=True,
        admite_beneficio_municipal=True,
        nao_tributavel=False,
        admissible_tp_docs=frozenset({TP_DOC_NFSE}),
    ),
    "13": AtividadeSimplesInfo(
        code="13",
        unpadded_code="13",
        description="Construção civil - 7.02 e 7.05 (Anexo IV)",
        anexo_sem_fator_r="IV",
        anexo_com_fator_r=None,
        iss_no_simples=True,
        admite_beneficio_municipal=True,
        nao_tributavel=False,
        admissible_tp_docs=frozenset({TP_DOC_NFSE}),
    ),
    "14": AtividadeSimplesInfo(
        code="14",
        unpadded_code="14",
        description="Prestação de serviços (Anexo IV)",
        anexo_sem_fator_r="IV",
        anexo_com_fator_r=None,
        iss_no_simples=True,
        admite_beneficio_municipal=False,
        nao_tributavel=False,
        admissible_tp_docs=frozenset({TP_DOC_NFSE}),
    ),
    "90": AtividadeSimplesInfo(
        code="90",
        unpadded_code="90",
        description="Operações não tributáveis",
        anexo_sem_fator_r=None,
        anexo_com_fator_r=None,
        iss_no_simples=False,
        admite_beneficio_municipal=False,
        nao_tributavel=True,
        admissible_tp_docs=frozenset({TP_DOC_NFE, TP_DOC_NFCE, TP_DOC_NFSE}),
    ),
}

ATIVIDADES_SIMPLES_NFSE: dict[str, AtividadeSimplesInfo] = {
    code: info
    for code, info in ATIVIDADES_SIMPLES_CATALOG.items()
    if TP_DOC_NFSE in info.admissible_tp_docs
}


def normalize_c_atv_sn(code: Optional[str], *, zero_pad: bool = True) -> str:
    """Normalize cAtvSN between zero-padded ('09') and unpadded ('9') formats."""
    if code is None:
        return ""
    cleaned = str(code).strip()
    if not cleaned:
        return ""
    if cleaned.isdigit():
        num = int(cleaned)
        if zero_pad:
            return f"{num:02d}"
        return str(num)
    return cleaned


def get_atividade_simples(code: Optional[str]) -> Optional[AtividadeSimplesInfo]:
    """Return authoritative activity metadata for a padded or unpadded cAtvSN."""
    norm = normalize_c_atv_sn(code, zero_pad=True)
    if not norm:
        return None
    return ATIVIDADES_SIMPLES_CATALOG.get(norm)


def is_c_atv_sn_admissible(
    code: Optional[str], tp_doc: int = TP_DOC_NFSE
) -> bool:
    """Return True iff cAtvSN exists in the official catalog and is allowed for tp_doc."""
    info = get_atividade_simples(code)
    if info is None:
        return False
    return tp_doc in info.admissible_tp_docs


# ---------------------------------------------------------------------------
# Regime & Gross Revenue Parametrization Tables (V0050 & V0071)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class RegimeApuracaoSpec:
    codigo: RegimeCalculoSimples
    descricao: str
    calcula_tributos: bool
    gera_ibs: Optional[bool]
    destino_devido: Optional[DestinoValorSimples]
    destino_pendente_suspenso: Optional[DestinoValorSimples]


REGIMES_APURACAO: dict[RegimeCalculoSimples, RegimeApuracaoSpec] = {
    RegimeCalculoSimples.SN_PLENO: RegimeApuracaoSpec(
        codigo=RegimeCalculoSimples.SN_PLENO,
        descricao="Simples Nacional",
        calcula_tributos=True,
        gera_ibs=True,
        destino_devido=DestinoValorSimples.DEVIDO,
        destino_pendente_suspenso=DestinoValorSimples.PENDENTE_SUSPENSO,
    ),
    RegimeCalculoSimples.SN_SUBLIMITE: RegimeApuracaoSpec(
        codigo=RegimeCalculoSimples.SN_SUBLIMITE,
        descricao=(
            "Simples Nacional - excesso de sublimite de receita bruta "
            "(IBS declarado pelo emitente, fora do cálculo SN)"
        ),
        calcula_tributos=True,
        gera_ibs=False,
        destino_devido=DestinoValorSimples.DEVIDO,
        destino_pendente_suspenso=DestinoValorSimples.PENDENTE_SUSPENSO,
    ),
    RegimeCalculoSimples.PENDENTE: RegimeApuracaoSpec(
        codigo=RegimeCalculoSimples.PENDENTE,
        descricao=(
            "Opção pelo Simples Nacional pendente "
            "(valores integralmente pendentes/suspensos; exportação indireta = zero)"
        ),
        calcula_tributos=True,
        gera_ibs=True,
        destino_devido=DestinoValorSimples.PENDENTE_SUSPENSO,
        destino_pendente_suspenso=DestinoValorSimples.ZERO,
    ),
    RegimeCalculoSimples.PENDENTE_SUBLIMITE: RegimeApuracaoSpec(
        codigo=RegimeCalculoSimples.PENDENTE_SUBLIMITE,
        descricao=(
            "Opção pelo Simples Nacional pendente, só a CBS pelo Simples "
            "(CBS integralmente pendente/suspensa; IBS fora)"
        ),
        calcula_tributos=True,
        gera_ibs=False,
        destino_devido=DestinoValorSimples.PENDENTE_SUSPENSO,
        destino_pendente_suspenso=DestinoValorSimples.ZERO,
    ),
    RegimeCalculoSimples.SOMENTE_RECEITA: RegimeApuracaoSpec(
        codigo=RegimeCalculoSimples.SOMENTE_RECEITA,
        descricao=(
            "Regime regular do IBS e da CBS: só a receita bruta, sem cálculo de tributos"
        ),
        calcula_tributos=False,
        gera_ibs=None,
        destino_devido=None,
        destino_pendente_suspenso=None,
    ),
}

NFSE_ENQUADRAMENTO_REGIME: dict[tuple[int, int], RegimeCalculoSimples] = {
    (3, 1): RegimeCalculoSimples.SN_PLENO,
    (3, 2): RegimeCalculoSimples.SN_SUBLIMITE,
    (3, 3): RegimeCalculoSimples.SOMENTE_RECEITA,
    (4, 1): RegimeCalculoSimples.PENDENTE,
    (4, 2): RegimeCalculoSimples.PENDENTE_SUBLIMITE,
    (4, 3): RegimeCalculoSimples.SOMENTE_RECEITA,
}


@dataclass(frozen=True)
class TipoReceitaBrutaSpec:
    codigo: int
    descricao: str
    compoe_receita: bool
    imposto_seletivo_compoe_receita: bool
    fator_receita: Decimal
    pendente_suspenso: bool
    exige_aliquota: bool
    vedado_nao_tributavel: bool
    vocabulario: Optional[str] = None


TIPO_RECEITA_BRUTA_PADRAO: dict[int, TipoReceitaBrutaSpec] = {
    0: TipoReceitaBrutaSpec(
        0, "Não é receita bruta", False, False, Decimal("0.0"), False, False, False, None
    ),
    1: TipoReceitaBrutaSpec(
        1, "Receita bruta - interna", True, False, Decimal("1.0"), False, True, True, None
    ),
    2: TipoReceitaBrutaSpec(
        2,
        "Receita bruta - interna sem cálculo de IBS e CBS",
        True,
        False,
        Decimal("0.0"),
        False,
        False,
        True,
        None,
    ),
    3: TipoReceitaBrutaSpec(
        3,
        "Receita bruta - exportação direta",
        True,
        False,
        Decimal("0.0"),
        False,
        False,
        True,
        None,
    ),
    4: TipoReceitaBrutaSpec(
        4,
        "Receita bruta - exportação indireta",
        True,
        False,
        Decimal("1.0"),
        True,
        True,
        True,
        None,
    ),
    5: TipoReceitaBrutaSpec(
        5,
        "Receita bruta - mercado interno e exportação",
        True,
        False,
        Decimal("0.5"),
        False,
        True,
        True,
        None,
    ),
    9: TipoReceitaBrutaSpec(
        9,
        "Fornecimento incompatível com SN",
        True,
        False,
        Decimal("0.0"),
        False,
        False,
        False,
        None,
    ),
}

# V0071 Section 4: NFS-e overrides tpRBSN 4 and 5 so only tpRBSN 1 generates IBS/CBS.
TIPO_RECEITA_BRUTA_NFSE: dict[int, TipoReceitaBrutaSpec] = {
    0: TipoReceitaBrutaSpec(
        0, "Não é receita bruta", False, False, Decimal("0.0"), False, False, False, "NFSE"
    ),
    1: TipoReceitaBrutaSpec(
        1, "Receita bruta - interna", True, False, Decimal("1.0"), False, True, True, "NFSE"
    ),
    2: TipoReceitaBrutaSpec(
        2,
        "Receita bruta - interna sem cálculo de IBS e CBS",
        True,
        False,
        Decimal("0.0"),
        False,
        False,
        True,
        "NFSE",
    ),
    3: TipoReceitaBrutaSpec(
        3,
        "Receita bruta - exportação direta",
        True,
        False,
        Decimal("0.0"),
        False,
        False,
        True,
        "NFSE",
    ),
    4: TipoReceitaBrutaSpec(
        4,
        "Receita bruta - exportação indireta",
        True,
        False,
        Decimal("0.0"),
        False,
        False,
        True,
        "NFSE",
    ),
    5: TipoReceitaBrutaSpec(
        5,
        "Receita bruta - mercado interno e exportação",
        True,
        False,
        Decimal("0.0"),
        False,
        False,
        True,
        "NFSE",
    ),
    9: TipoReceitaBrutaSpec(
        9,
        "Fornecimento incompatível com SN",
        True,
        False,
        Decimal("0.0"),
        False,
        False,
        False,
        "NFSE",
    ),
}


def get_tipo_receita_bruta(
    tp_rbsn: int, vocabulario: str = "NFSE"
) -> Optional[TipoReceitaBrutaSpec]:
    """Resolve tpRBSN behavior for the given document family ('NFSE' or 'CRT')."""
    if vocabulario.upper() == "NFSE":
        return TIPO_RECEITA_BRUTA_NFSE.get(tp_rbsn)
    return TIPO_RECEITA_BRUTA_PADRAO.get(tp_rbsn)


# Official cClassTrib -> tpRBSN mapping subset from Flyway V0050.
# 34 official codes with tpRBSN = 0 ("Não é receita bruta").
CCLASSTRIB_TPRBSN_0 = frozenset(
    {
        "200019",
        "410001",
        "410002",
        "410003",
        "410017",
        "410022",
        "410026",
        "410029",
        "410030",
        "410032",
        "410036",
        "410037",
        "410999",
        "550002",
        "550003",
        "550006",
        "550007",
        "550008",
        "550009",
        "550010",
        "550019",
        "550020",
        "620007",
        "800001",
        "800002",
        "810001",
        "811001",
        "811002",
        "811003",
        "820005",
        "820006",
        "820008",
        "820009",
        "830001",
    }
)

# Domestic taxable classifications (CST 000) -> tpRBSN = 1.
CCLASSTRIB_TPRBSN_1 = frozenset(
    {
        "000001",
        "000002",
        "000003",
        "000004",
        "000005",
        "000006",
    }
)

# Domestic classifications without IBS/CBS calculation in SN -> tpRBSN = 2.
CCLASSTRIB_TPRBSN_2 = frozenset(
    {
        "400001",
        "400002",
        "400003",
        "400004",
        "410005",
        "410006",
        "410007",
        "410008",
        "410009",
        "410010",
        "410011",
        "410012",
        "410013",
        "410014",
        "410015",
        "410016",
    }
)

# Direct export -> tpRBSN = 3.
CCLASSTRIB_TPRBSN_3 = frozenset({"410004"})


def resolve_tp_rbsn(c_class_trib: Optional[str]) -> Optional[int]:
    """Resolve official tpRBSN for well-known cClassTrib codes, or None if unknown."""
    cleaned = str(c_class_trib or "").strip()
    if not cleaned:
        return None
    if cleaned in CCLASSTRIB_TPRBSN_3:
        return 3
    if cleaned in CCLASSTRIB_TPRBSN_0:
        return 0
    if cleaned in CCLASSTRIB_TPRBSN_1:
        return 1
    if cleaned in CCLASSTRIB_TPRBSN_2:
        return 2
    return None


def get_fator_transicao_compra_gov(competence_date: date) -> Optional[Decimal]:
    """Return CBS->IBS shift fraction for tpEnteGov in {2,3,4} (V0050 Section 5)."""
    if competence_date < date(2027, 1, 1):
        return None
    if competence_date <= date(2028, 12, 31):
        return Decimal("0.00")
    year = competence_date.year
    if year == 2029:
        return Decimal("0.10")
    if year == 2030:
        return Decimal("0.20")
    if year == 2031:
        return Decimal("0.30")
    if year == 2032:
        return Decimal("0.40")
    return Decimal("1.00")


# ---------------------------------------------------------------------------
# Cross-field validation rules (CodigoValidacaoSimples)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ValidacaoMensagem:
    code: str
    field: str
    message: str


def _parse_optional_int(value: Optional[object]) -> Optional[int]:
    if value is None:
        return None
    if isinstance(value, bool):
        return None
    text = str(value).strip()
    if not text:
        return None
    try:
        return int(text)
    except ValueError:
        return None


def validate_nfse_regime(
    op_simp_nac: Optional[object],
    reg_ap_ibscbs_sn: Optional[object] = None,
    reg_ap_trib_sn: Optional[object] = None,
) -> tuple[Optional[RegimeCalculoSimples], list[ValidacaoMensagem]]:
    """Validate NFS-e regTrib combinations (VSN-030, VSN-031, VSN-032, VSN-019).

    Mirrors RFB rules 313, E0162, and E0166:
    - opSimpNac in {1, 2, 3, 4}
    - opSimpNac in {3, 4} requires regApIBSCBSSN in {1, 2, 3} and regApTribSN in {1, 2, 3}
    - opSimpNac in {1, 2} forbids regApIBSCBSSN and regApTribSN, and is out of SN scope
    """
    errors: list[ValidacaoMensagem] = []
    op = _parse_optional_int(op_simp_nac)
    reg_ibscbs = _parse_optional_int(reg_ap_ibscbs_sn)
    reg_trib = _parse_optional_int(reg_ap_trib_sn)

    if op not in (1, 2, 3, 4):
        errors.append(
            ValidacaoMensagem(
                code="VSN-030",
                field="opSimpNac",
                message=(
                    "Situação perante o Simples Nacional (opSimpNac) inválida; deve ser 1, 2, 3 ou 4."
                ),
            )
        )
        return None, errors

    if op in (1, 2):
        if reg_ibscbs is not None:
            errors.append(
                ValidacaoMensagem(
                    code="VSN-031",
                    field="regApIBSCBSSN",
                    message=(
                        f"regApIBSCBSSN não deve ser informado quando opSimpNac={op} (regra 313)."
                    ),
                )
            )
        if reg_trib is not None:
            errors.append(
                ValidacaoMensagem(
                    code="VSN-032",
                    field="regApTribSN",
                    message=(
                        f"regApTribSN não deve ser informado quando opSimpNac={op} (regra E0166)."
                    ),
                )
            )
        if not errors:
            errors.append(
                ValidacaoMensagem(
                    code="VSN-019",
                    field="opSimpNac",
                    message=(
                        f"opSimpNac={op} está fora do escopo do cálculo do Simples Nacional (não optante ou MEI)."
                    ),
                )
            )
        return None, errors

    # op in (3, 4): both regime fields are mandatory and in {1, 2, 3}
    if reg_ibscbs not in (1, 2, 3):
        errors.append(
            ValidacaoMensagem(
                code="VSN-031",
                field="regApIBSCBSSN",
                message=(
                    "Regime de apuração do IBS/CBS no Simples Nacional (regApIBSCBSSN) é "
                    "obrigatório e deve ser 1, 2 ou 3 quando opSimpNac for 3 ou 4 (regra 313)."
                ),
            )
        )
    if reg_trib not in (1, 2, 3):
        errors.append(
            ValidacaoMensagem(
                code="VSN-032",
                field="regApTribSN",
                message=(
                    "Regime de apuração dos tributos no Simples Nacional (regApTribSN) é "
                    "obrigatório e deve ser 1, 2 ou 3 quando opSimpNac for 3 ou 4 (regra E0162)."
                ),
            )
        )
    if errors:
        return None, errors

    assert reg_ibscbs is not None
    regime = NFSE_ENQUADRAMENTO_REGIME.get((op, reg_ibscbs))
    return regime, errors


def validate_c_atv_sn_and_c_class_trib(
    c_atv_sn: Optional[str],
    c_class_trib: Optional[str],
    *,
    tp_rbsn: Optional[int] = None,
    vocabulario: str = "NFSE",
) -> list[ValidacaoMensagem]:
    """Enforce rule UB14-90 / VSN-023: reject cAtvSN=90 when tpRBSN forbids it."""
    errors: list[ValidacaoMensagem] = []
    norm_atv = normalize_c_atv_sn(c_atv_sn, zero_pad=True)
    if not norm_atv:
        return errors

    info = ATIVIDADES_SIMPLES_CATALOG.get(norm_atv)
    if info is None:
        errors.append(
            ValidacaoMensagem(
                code="CATIVSN_DESCONHECIDO",
                field="cAtvSN",
                message=f"Código de Atividade do Simples Nacional (cAtvSN) inválido: '{c_atv_sn}'.",
            )
        )
        return errors

    if vocabulario.upper() == "NFSE" and TP_DOC_NFSE not in info.admissible_tp_docs:
        errors.append(
            ValidacaoMensagem(
                code="CATIVSN_INADMISSIVEL_NO_DOCUMENTO",
                field="cAtvSN",
                message=(
                    f"Código cAtvSN '{info.code}' não é admissível para NFS-e."
                ),
            )
        )
        return errors

    resolved_tp_rbsn = tp_rbsn if tp_rbsn is not None else resolve_tp_rbsn(c_class_trib)
    if resolved_tp_rbsn is None:
        return errors

    spec = get_tipo_receita_bruta(resolved_tp_rbsn, vocabulario=vocabulario)
    if info.nao_tributavel and spec is not None and spec.vedado_nao_tributavel:
        errors.append(
            ValidacaoMensagem(
                code="VSN-023",
                field="cAtvSN",
                message=(
                    f"Atividade cAtvSN=90 (Operações não tributáveis) é incompatível com "
                    f"cClassTrib '{c_class_trib}' (tpRBSN={resolved_tp_rbsn} - {spec.descricao}; "
                    f"regra UB14-90)."
                ),
            )
        )
    return errors


@dataclass(frozen=True)
class AvaliacaoIssItem:
    trib_issqn: Optional[int]
    tp_ret_issqn: Optional[int]
    tp_bm: Optional[int]
    errors: tuple[ValidacaoMensagem, ...]
    warnings: tuple[str, ...]


def avaliar_campos_iss_nfse(
    atividade: AtividadeSimplesInfo,
    *,
    trib_issqn: Optional[object] = None,
    tp_ret_issqn: Optional[object] = None,
    tp_bm: Optional[object] = None,
    vocabulario: str = "NFSE",
) -> AvaliacaoIssItem:
    """Port of EscolhaParAliquotasService.avaliarCamposIss for NFS-e rules."""
    errors: list[ValidacaoMensagem] = []
    warnings: list[str] = []

    trib_raw = str(trib_issqn).strip() if trib_issqn is not None else ""
    ret_raw = str(tp_ret_issqn).strip() if tp_ret_issqn is not None else ""
    bm_raw = str(tp_bm).strip() if tp_bm is not None else ""

    if vocabulario.upper() != "NFSE":
        disregarded = [
            name
            for name, raw in (
                ("tribISSQN", trib_raw),
                ("tpRetISSQN", ret_raw),
                ("tpBM", bm_raw),
            )
            if raw
        ]
        if disregarded:
            warnings.append(
                f"{', '.join(disregarded)} desconsiderado(s): os campos do ISS só valem na NFS-e."
            )
        return AvaliacaoIssItem(None, None, None, tuple(errors), tuple(warnings))

    parsed_trib: Optional[int] = None
    if trib_raw:
        parsed_trib = _parse_optional_int(trib_raw)
        if parsed_trib not in (1, 2, 3, 4):
            errors.append(
                ValidacaoMensagem(
                    code="VSN-036",
                    field="tribISSQN",
                    message=(
                        f"A tributação do ISSQN (tribISSQN) deve ser 1, 2, 3 ou 4, recebido: '{trib_raw}'."
                    ),
                )
            )
            parsed_trib = None
    elif atividade.iss_no_simples:
        errors.append(
            ValidacaoMensagem(
                code="VSN-036",
                field="tribISSQN",
                message=(
                    f"A tributação do ISSQN (tribISSQN) é obrigatória para a atividade "
                    f"{atividade.code}, que tem ISS no Simples Nacional."
                ),
            )
        )

    parsed_ret: Optional[int] = None
    if ret_raw and parsed_trib is not None and parsed_trib != 1:
        warnings.append(
            f"tpRetISSQN desconsiderado: não há retenção do ISS com tribISSQN {parsed_trib} "
            f"(a NFS-e recusaria a combinação: regra E0580)."
        )
    elif ret_raw:
        parsed_ret = _parse_optional_int(ret_raw)
        if parsed_ret not in (1, 2, 3):
            errors.append(
                ValidacaoMensagem(
                    code="VSN-037",
                    field="tpRetISSQN",
                    message=(
                        f"O tipo de retenção do ISSQN (tpRetISSQN) deve ser 1, 2 ou 3, recebido: '{ret_raw}'."
                    ),
                )
            )
            parsed_ret = None
    elif atividade.iss_no_simples and parsed_trib == 1:
        errors.append(
            ValidacaoMensagem(
                code="VSN-037",
                field="tpRetISSQN",
                message=(
                    f"O tipo de retenção do ISSQN (tpRetISSQN) é obrigatório com tribISSQN = 1 "
                    f"na atividade {atividade.code}, que tem ISS no Simples Nacional."
                ),
            )
        )

    parsed_bm: Optional[int] = None
    if bm_raw and not atividade.admite_beneficio_municipal:
        warnings.append(
            f"tpBM desconsiderado: a atividade {atividade.code} não admite benefício municipal do ISS "
            "(regra E0536 da NFS-e: só os subitens 7.02 e 7.05, atividades 12 e 13)."
        )
    elif bm_raw:
        parsed_bm = _parse_optional_int(bm_raw)
        if parsed_bm not in (1, 2, 3, 4):
            errors.append(
                ValidacaoMensagem(
                    code="VSN-038",
                    field="tpBM",
                    message=(
                        f"O tipo de benefício municipal (tpBM) deve ser 1, 2, 3 ou 4, recebido: '{bm_raw}'."
                    ),
                )
            )
            parsed_bm = None

    if parsed_bm == 1 and parsed_ret in (2, 3):
        warnings.append(
            f"tpBM 1 (isenção) com tpRetISSQN {parsed_ret}: combinação recusada pela NFS-e "
            "(regra E0594); vale a isenção municipal (par sem redistribuição)."
        )

    return AvaliacaoIssItem(
        parsed_trib, parsed_ret, parsed_bm, tuple(errors), tuple(warnings)
    )


def validate_nfse_document_limits(
    *,
    item_count: int = 1,
    valor_imposto_seletivo: Optional[Decimal] = None,
) -> list[ValidacaoMensagem]:
    """Validate NFS-e structural limits (VSN-034 single item, VSN-035 no IS)."""
    errors: list[ValidacaoMensagem] = []
    if item_count != 1:
        errors.append(
            ValidacaoMensagem(
                code="VSN-034",
                field="itens",
                message=(
                    f"A NFS-e admite exatamente 1 item (serviço) por DPS, recebido: {item_count}."
                ),
            )
        )
    if valor_imposto_seletivo is not None and Decimal(valor_imposto_seletivo) != Decimal("0"):
        errors.append(
            ValidacaoMensagem(
                code="VSN-035",
                field="valorImpostoSeletivo",
                message=(
                    "A NFS-e não admite Imposto Seletivo (valorImpostoSeletivo deve ser ausente ou zero)."
                ),
            )
        )
    return errors


# ---------------------------------------------------------------------------
# 9-Rule ISS Redistribution Rate-Pair Selector (EscolhaParAliquotasService)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ParAliquotasSimples:
    p_ibs_sn: Optional[Decimal]
    p_cbs_sn: Optional[Decimal]


PAR_ALIQUOTAS_ZERO = ParAliquotasSimples(Decimal("0.00"), Decimal("0.00"))


@dataclass(frozen=True)
class AliquotasAnexoSimples:
    par: Optional[ParAliquotasSimples]
    sem_redistribuicao_iss: Optional[ParAliquotasSimples] = None


@dataclass(frozen=True)
class LinhaAliquotasSimples:
    anexos: Mapping[str, AliquotasAnexoSimples]
    fator_r: Optional[bool] = None
    impedimento_sublimite: bool = False

    def get_anexo(self, anexo: str) -> Optional[AliquotasAnexoSimples]:
        return self.anexos.get(anexo)


@dataclass(frozen=True)
class EscolhaParAliquotas:
    anexo: Optional[str]
    tipo_aliquota: Optional[TipoAliquotaSimples]
    regra: Optional[RegraAliquotaSimples]
    par: Optional[ParAliquotasSimples]
    sem_redistribuicao_ausente: bool
    caminho: Optional[str]
    motivo: MotivoResolucaoAliquota
    aviso: Optional[str] = None


def fator_r_qualifies(fator_r_ratio: Optional[Decimal]) -> Optional[bool]:
    """Return True when Fator R ratio >= 0.28 (Anexo III), False when < 0.28 (Anexo V)."""
    if fator_r_ratio is None:
        return None
    return Decimal(fator_r_ratio) >= FATOR_R_THRESHOLD


def aviso_par_sem_redistribuicao_ausente(anexo: str) -> str:
    return (
        f"Par sem redistribuição do ISS ausente no anexo {anexo}; aplicado o par com "
        "redistribuição, igual quando o ISS não passa do teto."
    )


def _escolhido(
    anexo: str,
    tipo: TipoAliquotaSimples,
    regra: RegraAliquotaSimples,
    par: Optional[ParAliquotasSimples],
    sem_ausente: bool,
    caminho: str,
    aviso: Optional[str] = None,
) -> EscolhaParAliquotas:
    motivo = (
        MotivoResolucaoAliquota.ANEXO_SEM_ALIQUOTA
        if par is None or par.p_cbs_sn is None
        else MotivoResolucaoAliquota.RESOLVIDA
    )
    return EscolhaParAliquotas(
        anexo=anexo,
        tipo_aliquota=tipo,
        regra=regra,
        par=par,
        sem_redistribuicao_ausente=sem_ausente,
        caminho=caminho,
        motivo=motivo,
        aviso=aviso,
    )


def escolher_par_aliquotas(
    atividade: AtividadeSimplesInfo,
    *,
    linha: LinhaAliquotasSimples,
    fatos: Optional[Mapping[str, Optional[int]]] = None,
    tp_doc: int = TP_DOC_NFSE,
) -> EscolhaParAliquotas:
    """Port of EscolhaParAliquotasService.escolher implementing the 9 priority rules."""
    fatos = fatos or {}

    # Regra 1 — DOCUMENTO
    if tp_doc not in atividade.admissible_tp_docs:
        return EscolhaParAliquotas(
            anexo=None,
            tipo_aliquota=None,
            regra=RegraAliquotaSimples.DOCUMENTO,
            par=None,
            sem_redistribuicao_ausente=False,
            caminho=None,
            motivo=MotivoResolucaoAliquota.ATIVIDADE_INADMISSIVEL_NO_DOCUMENTO,
        )

    # Regra 2 — ATIVIDADE_NAO_TRIBUTADA (codigo 90)
    if (
        atividade.anexo_com_fator_r is None
        and atividade.anexo_sem_fator_r is None
    ):
        return EscolhaParAliquotas(
            anexo=None,
            tipo_aliquota=TipoAliquotaSimples.SEM_ALIQUOTA,
            regra=RegraAliquotaSimples.ATIVIDADE_NAO_TRIBUTADA,
            par=PAR_ALIQUOTAS_ZERO,
            sem_redistribuicao_ausente=False,
            caminho=None,
            motivo=MotivoResolucaoAliquota.ATIVIDADE_SEM_ANEXO,
        )

    # Resolver anexo (com Fator R para atividade 09)
    anexo = atividade.anexo_sem_fator_r
    if atividade.anexo_com_fator_r is not None:
        if linha.fator_r is None:
            return EscolhaParAliquotas(
                anexo=None,
                tipo_aliquota=None,
                regra=None,
                par=None,
                sem_redistribuicao_ausente=False,
                caminho=None,
                motivo=MotivoResolucaoAliquota.FATOR_R_AUSENTE,
            )
        anexo = (
            atividade.anexo_com_fator_r
            if linha.fator_r
            else atividade.anexo_sem_fator_r
        )

    assert anexo is not None
    aliquotas_anexo = linha.get_anexo(anexo)
    par_do_anexo = aliquotas_anexo.par if aliquotas_anexo is not None else None
    caminho_anexo = f"anexo{anexo}"

    # Regra 3 — ANEXO_SEM_ISS (anexos I e II têm par único)
    if anexo not in ANEXOS_COM_ISS:
        return _escolhido(
            anexo,
            TipoAliquotaSimples.PAR_UNICO,
            RegraAliquotaSimples.ANEXO_SEM_ISS,
            par_do_anexo,
            False,
            caminho_anexo,
        )

    # Regras 4 a 9 (anexos III, IV e V)
    regra = RegraAliquotaSimples.PADRAO
    tipo = TipoAliquotaSimples.COM_REDISTRIBUICAO

    if (
        linha.impedimento_sublimite
        or fatos.get("CRT") == 2
        or fatos.get("regApIBSCBSSN") == 2
        or fatos.get("regApTribSN") in (2, 3)
    ):
        # Regra 4 — ISS_FORA_DO_SIMPLES
        regra = RegraAliquotaSimples.ISS_FORA_DO_SIMPLES
        tipo = TipoAliquotaSimples.SEM_REDISTRIBUICAO
    elif not atividade.iss_no_simples:
        # Regra 5 — ATIVIDADE_SEM_ISS (atividades 08, 11)
        regra = RegraAliquotaSimples.ATIVIDADE_SEM_ISS
        tipo = TipoAliquotaSimples.SEM_REDISTRIBUICAO
    elif fatos.get("tribISSQN") in (2, 3, 4):
        # Regra 6 — ISS_NAO_INCIDE (imunidade, exportação, não incidência)
        regra = RegraAliquotaSimples.ISS_NAO_INCIDE
        tipo = TipoAliquotaSimples.SEM_REDISTRIBUICAO
    elif fatos.get("tpBM") == 1:
        # Regra 7 — ISENCAO_MUNICIPAL
        regra = RegraAliquotaSimples.ISENCAO_MUNICIPAL
        tipo = TipoAliquotaSimples.SEM_REDISTRIBUICAO
    elif fatos.get("tpRetISSQN") in (2, 3):
        # Regra 8 — ISS_RETIDO
        regra = RegraAliquotaSimples.ISS_RETIDO
        tipo = TipoAliquotaSimples.SEM_REDISTRIBUICAO

    if tipo != TipoAliquotaSimples.SEM_REDISTRIBUICAO:
        return _escolhido(anexo, tipo, regra, par_do_anexo, False, caminho_anexo)

    sem = (
        aliquotas_anexo.sem_redistribuicao_iss
        if aliquotas_anexo is not None
        else None
    )
    if sem is None:
        return _escolhido(
            anexo,
            tipo,
            regra,
            par_do_anexo,
            True,
            caminho_anexo,
            aviso=aviso_par_sem_redistribuicao_ausente(anexo),
        )
    return _escolhido(
        anexo,
        tipo,
        regra,
        sem,
        False,
        f"{caminho_anexo}/semRedistribuicaoISS",
    )


# ---------------------------------------------------------------------------
# Pure item calculation engine (SimplesNacionalCalculoService.java)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class InsumoCalculoSimples:
    regime: RegimeApuracaoSpec
    tipo_receita_bruta: TipoReceitaBrutaSpec
    base_calculo: Decimal
    p_ibs_sn: Optional[Decimal] = None
    p_cbs_sn: Optional[Decimal] = None
    valor_imposto_seletivo: Optional[Decimal] = None
    motivo_nao_calculo: Optional[MotivoNaoCalculoSimples] = None
    tp_ente_gov: Optional[int] = None
    fator_transicao_compra_gov: Optional[Decimal] = None
    casas_aliquota_calculo: Optional[int] = NFSE_RATE_DECIMALS


@dataclass(frozen=True)
class TributosSimplesResult:
    v_rbsn_item: Decimal
    tp_rbsn: int
    tp_rbsn_descricao: str
    v_bc: Optional[Decimal] = None
    p_ibs_sn: Optional[Decimal] = None
    v_ibs_sn: Optional[Decimal] = None
    v_ibs_pend_susp: Optional[Decimal] = None
    p_cbs_sn: Optional[Decimal] = None
    v_cbs_sn: Optional[Decimal] = None
    v_cbs_pend_susp: Optional[Decimal] = None
    valor_imposto_seletivo: Optional[Decimal] = None
    total_item: Optional[Decimal] = None


@dataclass(frozen=True)
class ResultadoCalculoSimples:
    estado_item: EstadoItemSimples
    motivo_estado: Optional[MotivoNaoCalculoSimples]
    tributos: TributosSimplesResult


def _aplicar_deslocamento_compra_gov(
    p_ibs_sn: Optional[Decimal],
    p_cbs_sn: Optional[Decimal],
    tp_ente_gov: Optional[int],
    fator_transicao: Optional[Decimal],
) -> tuple[Optional[Decimal], Optional[Decimal]]:
    """Apply LC 214/2025 arts. 372/473 government purchase rate shift (no pRedutor in SN)."""
    if tp_ente_gov is None or (p_ibs_sn is None and p_cbs_sn is None):
        return p_ibs_sn, p_cbs_sn

    p_ibs = Decimal(p_ibs_sn) if p_ibs_sn is not None else Decimal("0")
    p_cbs = Decimal(p_cbs_sn) if p_cbs_sn is not None else Decimal("0")

    if tp_ente_gov == 1:
        # União: pCBS' = pCBS + pIBS; pIBS' = 0
        return Decimal("0"), p_cbs + p_ibs

    if tp_ente_gov not in (2, 3, 4):
        raise ValueError(f"tpEnteGov inválido: {tp_ente_gov}")
    if fator_transicao is None:
        raise ValueError(
            f"Fator de transição de compra governamental não resolvido para tpEnteGov={tp_ente_gov}."
        )

    fator = Decimal(fator_transicao)
    p_ibs_shift = p_ibs + (fator * p_cbs)
    p_cbs_shift = (Decimal("1") - fator) * p_cbs
    return p_ibs_shift, p_cbs_shift


def _valor_tributo_exato(
    v_rbsn_item: Decimal,
    fator_receita: Decimal,
    aliquota_pct: Optional[Decimal],
) -> Decimal:
    if aliquota_pct is None or fator_receita == Decimal("0"):
        return Decimal("0")
    return v_rbsn_item * fator_receita * percent_to_fraction(aliquota_pct)


def _repartir_por_regime(
    regime: RegimeApuracaoSpec,
    valor: Decimal,
    pendente_suspenso: bool,
) -> tuple[Decimal, Decimal]:
    destino = (
        regime.destino_pendente_suspenso
        if pendente_suspenso
        else regime.destino_devido
    )
    if destino == DestinoValorSimples.DEVIDO:
        return valor, Decimal("0.00")
    if destino == DestinoValorSimples.PENDENTE_SUSPENSO:
        return Decimal("0.00"), valor
    return Decimal("0.00"), Decimal("0.00")


def calcular_item_simples(
    insumo: InsumoCalculoSimples,
) -> ResultadoCalculoSimples:
    """Port of SimplesNacionalCalculoService.calcularItem using exact Decimal & HALF_EVEN."""
    tipo_receita = insumo.tipo_receita_bruta
    regime = insumo.regime

    # Gross revenue of item (vRBSNitem)
    if tipo_receita.compoe_receita:
        if tipo_receita.imposto_seletivo_compoe_receita:
            raw_rbsn = totalize_decimals(
                insumo.base_calculo, insumo.valor_imposto_seletivo
            )
        else:
            raw_rbsn = Decimal(insumo.base_calculo)
        v_rbsn_item = round_fiscal_value(raw_rbsn)
    else:
        v_rbsn_item = Decimal("0.00")

    # Regime SOMENTE_RECEITA takes precedence over item-level motivo_nao_calculo.
    motivo = (
        MotivoNaoCalculoSimples.REGIME_SOMENTE_RECEITA
        if not regime.calcula_tributos
        else insumo.motivo_nao_calculo
    )
    if motivo is not None:
        return ResultadoCalculoSimples(
            estado_item=EstadoItemSimples.NAO_CALCULADO,
            motivo_estado=motivo,
            tributos=TributosSimplesResult(
                v_rbsn_item=v_rbsn_item,
                tp_rbsn=tipo_receita.codigo,
                tp_rbsn_descricao=tipo_receita.descricao,
            ),
        )

    # Step 2/3 of pipeline: tpEnteGov shift -> layout rounding (2dp for NFS-e)
    p_ibs_shifted, p_cbs_shifted = _aplicar_deslocamento_compra_gov(
        insumo.p_ibs_sn,
        insumo.p_cbs_sn,
        insumo.tp_ente_gov,
        insumo.fator_transicao_compra_gov,
    )
    p_ibs_calc = round_rate(p_ibs_shifted, insumo.casas_aliquota_calculo)
    p_cbs_calc = round_rate(p_cbs_shifted, insumo.casas_aliquota_calculo)

    fator_receita = tipo_receita.fator_receita
    pendente_suspenso = tipo_receita.pendente_suspenso

    v_bc = round_fiscal_value(v_rbsn_item * fator_receita)
    valor_ibs = round_fiscal_value(
        _valor_tributo_exato(v_rbsn_item, fator_receita, p_ibs_calc)
    )
    valor_cbs = round_fiscal_value(
        _valor_tributo_exato(v_rbsn_item, fator_receita, p_cbs_calc)
    )

    gera_ibs = bool(regime.gera_ibs)
    if gera_ibs:
        ibs_devido, ibs_pend = _repartir_por_regime(
            regime, valor_ibs, pendente_suspenso
        )
    else:
        ibs_devido, ibs_pend = None, None

    cbs_devido, cbs_pend = _repartir_por_regime(
        regime, valor_cbs, pendente_suspenso
    )

    valor_is = (
        round_fiscal_value(insumo.valor_imposto_seletivo)
        if insumo.valor_imposto_seletivo is not None
        else None
    )

    total_item = totalize_decimals(ibs_devido, cbs_devido, valor_is)

    return ResultadoCalculoSimples(
        estado_item=EstadoItemSimples.CALCULADO,
        motivo_estado=None,
        tributos=TributosSimplesResult(
            v_rbsn_item=v_rbsn_item,
            tp_rbsn=tipo_receita.codigo,
            tp_rbsn_descricao=tipo_receita.descricao,
            v_bc=v_bc,
            p_ibs_sn=p_ibs_calc if gera_ibs else None,
            v_ibs_sn=ibs_devido,
            v_ibs_pend_susp=ibs_pend,
            p_cbs_sn=p_cbs_calc,
            v_cbs_sn=cbs_devido,
            v_cbs_pend_susp=cbs_pend,
            valor_imposto_seletivo=valor_is,
            total_item=total_item,
        ),
    )
