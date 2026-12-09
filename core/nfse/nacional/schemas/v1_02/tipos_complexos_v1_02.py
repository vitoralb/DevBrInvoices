from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional

from core.nfse.nacional.schemas.v1_02.tipos_simples_v1_02 import (
    Tbmissqn,
    TsajusteBclocImoveis,
    TsambGeradorNfse,
    TscodJustSubst,
    TscodNaoNif,
    TsemitenteDps,
    TsenvMdic,
    TsmecAfcomExPrest,
    TsmecAfcomExToma,
    TsmodoPrestacao,
    TsmotivoEmisTi,
    TsmovTempBens,
    TsopExigSuspensa,
    TsopSimpNac,
    TsprocEmissao,
    TsregEspTrib,
    TsregimeApuracaoSimpNac,
    TsrtcfinNfse,
    TsrtcindDest,
    TsrtcindFinal,
    TsrtctipoChaveDfe,
    TsrtctpAjusteBc,
    TsrtctpCobranca,
    TsrtctpDesconto,
    TsrtctpDetCobranca,
    TsrtctpEnteGov,
    TsrtctpOper,
    Tstat,
    TstipoAmbiente,
    TstipoCst,
    TstipoEmissao,
    TstipoImunidadeIssqn,
    TstipoIndTotTrib,
    TstipoRetIssqn,
    TstipoRetPiscofins,
    TstribIssqn,
    Tsuf,
    TsvincPrest,
)
from core.nfse.nacional.schemas.v1_02.xmldsig_core_schema import Signature

__NAMESPACE__ = "http://www.sped.fazenda.gov.br/nfse"


@dataclass(kw_only=True)
class TcbeneficioMunicipal:
    """

    "

    :ivar n_bm: Identificador do benefício parametrizado pelo município.
        Trata-se de um identificador único que foi gerado pelo Sistema
        Nacional no momento em que o município de incidência do ISSQN
        incluiu o benefício no sistema. Critério de formação do número
        de identificação de parâmetros municipais: 7 dígitos - posição 1
        a 7: número identificador do Município, conforme código IBGE; 2
        dígitos - posições 8 e 9 : número identificador do tipo de
        parametrização (01-legislação, 02-regimes especiais,
        03-retenções, 04-outros benefícios); 5 dígitos - posição 10 a 14
        : número sequencial definido pelo sistema quando do registro
        específico do parâmetro dentro do tipo de parametrização no
        sistema;
    :ivar v_red_bcbm: Valor monetário informado pelo emitente para
        redução da base de cálculo (BC) do ISSQN devido a um Benefício
        Municipal (BM).
    :ivar p_red_bcbm: Valor percentual informado pelo emitente para
        redução da base de cálculo (BC) do ISSQN devido a um Benefício
        Municipal (BM).
    """

    class Meta:
        name = "TCBeneficioMunicipal"

    n_bm: str = field(
        metadata={
            "name": "nBM",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "pattern": r"[0-9]{14}",
        }
    )
    v_red_bcbm: Optional[str] = field(
        default=None,
        metadata={
            "name": "vRedBCBM",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    p_red_bcbm: Optional[str] = field(
        default=None,
        metadata={
            "name": "pRedBCBM",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,2}(\.[0-9]{2})?",
        },
    )


@dataclass(kw_only=True)
class Tccserv:
    """

    "

    :ivar c_trib_nac: Código de tributação nacional do ISSQN, nos termos
        da LC 116/2003, conforme aba MUN.INCID_INFO.SERV. do ANEXO I
        Regra de formação - 6 dígitos numéricos sendo: 2 para Item (LC
        116/2003), 2 para Subitem (LC 116/2003) e 2 para Desdobro
        Nacional
    :ivar c_trib_mun: Código de tributação municipal do ISSQN
    :ivar c_nbs: Código NBS correspondente ao serviço prestado, seguindo
        a versão 2.0, conforme Anexo B
    :ivar c_int_contrib: Código interno do contribuinte
    :ivar x_desc_serv: Descrição completa do serviço prestado
    """

    class Meta:
        name = "TCCServ"

    c_trib_nac: str = field(
        metadata={
            "name": "cTribNac",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"[0-9]{6}",
        }
    )
    c_trib_mun: Optional[str] = field(
        default=None,
        metadata={
            "name": "cTribMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"[0-9]{3}",
        },
    )
    c_nbs: Optional[str] = field(
        default=None,
        metadata={
            "name": "cNBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"[0-9]{9}",
        },
    )
    c_int_contrib: Optional[str] = field(
        default=None,
        metadata={
            "name": "cIntContrib",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 20,
            "white_space": "preserve",
            "pattern": r"[a-zA-Z0-9]{1,20}",
        },
    )
    x_desc_serv: str = field(
        metadata={
            "name": "xDescServ",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 2000,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        }
    )


@dataclass(kw_only=True)
class TcdocNfnfs:
    """

    "

    :ivar n_nfs: Número da Nota Fiscal NF ou NFS
    :ivar mod_nfs: Modelo da Nota Fiscal NF ou NFS
    :ivar serie_nfs: Série Nota Fiscal NF ou NFS
    """

    class Meta:
        name = "TCDocNFNFS"

    n_nfs: str = field(
        metadata={
            "name": "nNFS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "max_length": 7,
            "white_space": "preserve",
            "pattern": r"[0-9]{7}",
        }
    )
    mod_nfs: str = field(
        metadata={
            "name": "modNFS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "max_length": 15,
            "white_space": "preserve",
            "pattern": r"[0-9]{15}",
        }
    )
    serie_nfs: str = field(
        metadata={
            "name": "serieNFS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 15,
            "white_space": "preserve",
            "pattern": r"[a-zA-Z0-9]{1,15}",
        }
    )


@dataclass(kw_only=True)
class TcdocOutNfse:
    """

    "

    :ivar c_mun_nfse_mun: Código Município emissor da nota eletrônica
        municipal (Tabela do IBGE)
    :ivar n_nfse_mun: Número da nota eletrônica municipal
    :ivar c_verif_nfse_mun: Código de Verificação da nota eletrônica
        municipal
    """

    class Meta:
        name = "TCDocOutNFSe"

    c_mun_nfse_mun: str = field(
        metadata={
            "name": "cMunNFSeMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"[0-9]{7}",
        }
    )
    n_nfse_mun: str = field(
        metadata={
            "name": "nNFSeMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "max_length": 15,
            "white_space": "preserve",
            "pattern": r"[0-9]{15}",
        }
    )
    c_verif_nfse_mun: str = field(
        metadata={
            "name": "cVerifNFSeMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 9,
            "white_space": "preserve",
            "pattern": r"[a-zA-Z0-9]{1,9}",
        }
    )


class TcemitRepresIndRepresentacao(Enum):
    VALUE_1 = 1
    VALUE_2 = 2
    VALUE_3 = 3


@dataclass(kw_only=True)
class TcenderExt:
    """

    "

    :ivar c_pais: Código do país (Tabela de Países ISO)
    :ivar c_end_post: Código alfanumérico do Endereçamento Postal no
        exterior do prestador do serviço.
    :ivar x_cidade: Nome da cidade no exterior do prestador do serviço.
    :ivar x_est_prov_reg: Estado, província ou região da cidade no
        exterior do prestador do serviço.
    """

    class Meta:
        name = "TCEnderExt"

    c_pais: str = field(
        metadata={
            "name": "cPais",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"[A-Z]{2}",
        }
    )
    c_end_post: str = field(
        metadata={
            "name": "cEndPost",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 11,
            "white_space": "preserve",
        }
    )
    x_cidade: str = field(
        metadata={
            "name": "xCidade",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 60,
            "white_space": "preserve",
        }
    )
    x_est_prov_reg: str = field(
        metadata={
            "name": "xEstProvReg",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 60,
            "white_space": "preserve",
        }
    )


@dataclass(kw_only=True)
class TcenderExtSimples:
    """

    "

    :ivar c_end_post: Código alfanumérico do Endereçamento Postal no
        exterior do prestador do serviço.
    :ivar x_cidade: Nome da cidade no exterior do prestador do serviço.
    :ivar x_est_prov_reg: Estado, província ou região da cidade no
        exterior do prestador do serviço.
    """

    class Meta:
        name = "TCEnderExtSimples"

    c_end_post: str = field(
        metadata={
            "name": "cEndPost",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 11,
            "white_space": "preserve",
        }
    )
    x_cidade: str = field(
        metadata={
            "name": "xCidade",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 60,
            "white_space": "preserve",
        }
    )
    x_est_prov_reg: str = field(
        metadata={
            "name": "xEstProvReg",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 60,
            "white_space": "preserve",
        }
    )


@dataclass(kw_only=True)
class TcenderImovel:
    """

    "

    :ivar cep: Código numérico do Endereçamento Postal nacional (CEP) do
        endereço do imóvel.
    :ivar x_lgr: Tipo e nome do logradouro do endereço do imóvel.
    :ivar nro: Número no logradouro do endereço do imóvel.
    :ivar x_cpl: Complemento do endereço do imóvel.
    :ivar x_bairro: Bairro do endereço do imóvel.
    """

    class Meta:
        name = "TCEnderImovel"

    cep: str = field(
        metadata={
            "name": "CEP",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"[0-9]{8}",
        }
    )
    x_lgr: str = field(
        metadata={
            "name": "xLgr",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 255,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        }
    )
    nro: str = field(
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 60,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        }
    )
    x_cpl: Optional[str] = field(
        default=None,
        metadata={
            "name": "xCpl",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 156,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        },
    )
    x_bairro: Optional[str] = field(
        default=None,
        metadata={
            "name": "xBairro",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 60,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        },
    )


@dataclass(kw_only=True)
class TcenderNac:
    """

    "

    :ivar c_mun: Código do município, conforme Tabela do IBGE
    :ivar cep: Número do CEP
    """

    class Meta:
        name = "TCEnderNac"

    c_mun: str = field(
        metadata={
            "name": "cMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"[0-9]{7}",
        }
    )
    cep: str = field(
        metadata={
            "name": "CEP",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"[0-9]{8}",
        }
    )


@dataclass(kw_only=True)
class TcinfoItemPed:
    """

    "

    :ivar x_item_ped: Número do item do  pedido/ordem de compra/ordem de
        serviço/projeto - Identificação do número do item do pedido ou
        ordem de compra destacado e xPed
    """

    class Meta:
        name = "TCInfoItemPed"

    x_item_ped: List[str] = field(
        default_factory=list,
        metadata={
            "name": "xItemPed",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_occurs": 1,
            "max_occurs": 99,
            "min_length": 1,
            "max_length": 60,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        },
    )


@dataclass(kw_only=True)
class TcinfoRefNfse:
    """

    "

    :ivar ref_nfse: Chave da NFS-e referenciada
    """

    class Meta:
        name = "TCInfoRefNFSe"

    ref_nfse: List[str] = field(
        default_factory=list,
        metadata={
            "name": "refNFSe",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_occurs": 1,
            "max_occurs": 99,
            "max_length": 50,
            "white_space": "preserve",
            "pattern": r"[0-9]{9}[0-9A-Z]{14}[0-9]{22}[0-9A-Z]{4}[0-9]",
        },
    )


@dataclass(kw_only=True)
class TclocPrest:
    """

    "

    :ivar c_loc_prestacao: Código do município onde o serviço foi
        prestado (tabela do IBGE)
    :ivar c_pais_prestacao: Código do país onde o serviço foi prestado
        (Tabela de Países ISO)
    """

    class Meta:
        name = "TCLocPrest"

    c_loc_prestacao: Optional[str] = field(
        default=None,
        metadata={
            "name": "cLocPrestacao",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"[0-9]{7}",
        },
    )
    c_pais_prestacao: Optional[str] = field(
        default=None,
        metadata={
            "name": "cPaisPrestacao",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"[A-Z]{2}",
        },
    )


@dataclass(kw_only=True)
class TcrtcinfoBensMoveis:
    """

    "

    :ivar c_ncmbem_movel: Código da Nomenclatura Comum do Mercosul (NCM)
        do bem móvel objeto da locação.
    :ivar x_ncmbem_movel: Descrição do Bem Móvel objeto da locação.
    :ivar qtd_ncmbem_movel: Quantidade do Bem Móvel objeto da locação.
    """

    class Meta:
        name = "TCRTCInfoBensMoveis"

    c_ncmbem_movel: str = field(
        metadata={
            "name": "cNCMBemMovel",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "max_length": 8,
            "white_space": "preserve",
            "pattern": r"[0-9]{8}",
        }
    )
    x_ncmbem_movel: str = field(
        metadata={
            "name": "xNCMBemMovel",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 150,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        }
    )
    qtd_ncmbem_movel: str = field(
        metadata={
            "name": "qtdNCMBemMovel",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "max_length": 3,
            "white_space": "preserve",
            "pattern": r"[0-9]{1}[0-9]{0,2}",
        }
    )


@dataclass(kw_only=True)
class TcrtcinfoTributosDif:
    """

    "

    :ivar p_dif_uf: Percentual de diferimento para o IBS estadual
    :ivar p_dif_mun: Percentual de diferimento para o IBS municipal
    :ivar p_dif_cbs: Percentual de diferimento para a CBS
    """

    class Meta:
        name = "TCRTCInfoTributosDif"

    p_dif_uf: str = field(
        metadata={
            "name": "pDifUF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,2}(\.[0-9]{2})?",
        }
    )
    p_dif_mun: str = field(
        metadata={
            "name": "pDifMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,2}(\.[0-9]{2})?",
        }
    )
    p_dif_cbs: str = field(
        metadata={
            "name": "pDifCBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,2}(\.[0-9]{2})?",
        }
    )


@dataclass(kw_only=True)
class TcrtcinfoTributosTribRegular:
    """

    "

    :ivar cstreg: Código de Situação Tributária do IBS e da CBS de
        tributação regular
    :ivar c_class_trib_reg: Código da Classificação Tributária do IBS e
        da CBS de tributação regular
    """

    class Meta:
        name = "TCRTCInfoTributosTribRegular"

    cstreg: str = field(
        metadata={
            "name": "CSTReg",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"[0-9]{3}",
        }
    )
    c_class_trib_reg: str = field(
        metadata={
            "name": "cClassTribReg",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"[0-9]{6}",
        }
    )


@dataclass(kw_only=True)
class TcrtclistaDocFiscalOutro:
    """

    "

    :ivar c_mun_doc_fiscal: Código do município emissor do documento
        fiscal que não se encontra no repositório nacional
    :ivar n_doc_fiscal: Número do documento fiscal que não se encontra
        no repositório nacional
    :ivar x_doc_fiscal: Descrição do documento fiscal
    """

    class Meta:
        name = "TCRTCListaDocFiscalOutro"

    c_mun_doc_fiscal: str = field(
        metadata={
            "name": "cMunDocFiscal",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "max_length": 7,
            "white_space": "preserve",
            "pattern": r"[0-9]{7}",
        }
    )
    n_doc_fiscal: str = field(
        metadata={
            "name": "nDocFiscal",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 255,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        }
    )
    x_doc_fiscal: str = field(
        metadata={
            "name": "xDocFiscal",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 255,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        }
    )


@dataclass(kw_only=True)
class TcrtclistaDocOutro:
    """

    "

    :ivar n_doc: Número do documento não fiscal
    :ivar x_doc: Descrição do documento não fiscal
    """

    class Meta:
        name = "TCRTCListaDocOutro"

    n_doc: str = field(
        metadata={
            "name": "nDoc",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 255,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        }
    )
    x_doc: str = field(
        metadata={
            "name": "xDoc",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 255,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        }
    )


@dataclass(kw_only=True)
class TcrtclocacaoImovel:
    """

    "

    :ivar p_copropriedade: Percentual de Copropriedade (Caso só haja um
        locador, cedente ou arrendador, informar o Percentual de
        Copropriedade de 100%)
    :ivar v_tot_oper: Valor total da operação com bem imóvel (Informar o
        valor total da operação de locação, cessão onerosa ou
        arrendamento de bens imóveis, associado ao aluguel, renda ou
        equivalente, conforme art. 255 da LC 214/2025). Não deverá ser
        inserido neste campo o valor proporcional do coproprietário.
    :ivar v_desc_incond_tot: Valor total do Desconto Incondicionado
        (Informar o valor total do desconto incondicionado na operação
        de locação, cessão onerosa ou arrendamento de bens imóveis)
    :ivar v_desc_cond_tot: Valor total do Desconto Condicionado
        (Informar o valor total do desconto incondicionado na operação
        de locação, cessão onerosa ou arrendamento de bens imóveis)
    :ivar d_venc_orig: Data de vencimento original Ano, Mês e Dia (AAAA-
        MM-DD) (Informar data de vencimento original do aluguel, renda
        ou equivalente na operação de locação, cessão onerosa ou
        arrendamento de bens imóveis)
    """

    class Meta:
        name = "TCRTCLocacaoImovel"

    p_copropriedade: str = field(
        metadata={
            "name": "pCopropriedade",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,2}(\.[0-9]{2})?",
        }
    )
    v_tot_oper: str = field(
        metadata={
            "name": "vTotOper",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )
    v_desc_incond_tot: Optional[str] = field(
        default=None,
        metadata={
            "name": "vDescIncondTot",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    v_desc_cond_tot: Optional[str] = field(
        default=None,
        metadata={
            "name": "vDescCondTot",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    d_venc_orig: Optional[str] = field(
        default=None,
        metadata={
            "name": "dVencOrig",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"(((20(([02468][048])|([13579][26]))-02-29))|(20[0-9][0-9])-((((0[1-9])|(1[0-2]))-((0[1-9])|(1\d)|(2[0-8])))|((((0[13578])|(1[02]))-31)|(((0[1,3-9])|(1[0-2]))-(29|30)))))",
        },
    )


@dataclass(kw_only=True)
class TcrtctotalCbscredPres:
    """

    "

    :ivar p_cred_pres_cbs: Alíquota do crédito presumido para a CBS
    :ivar v_cred_pres_cbs: Valor do Crédito Presumido da CBS
        vCredPresCBS = vBC x pCredPresCBS
    """

    class Meta:
        name = "TCRTCTotalCBSCredPres"

    p_cred_pres_cbs: str = field(
        metadata={
            "name": "pCredPresCBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,1}(\.[0-9]{2})?",
        }
    )
    v_cred_pres_cbs: str = field(
        metadata={
            "name": "vCredPresCBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )


@dataclass(kw_only=True)
class TcrtctotalIbscredPres:
    """

    "

    :ivar p_cred_pres_ibs: Alíquota do crédito presumido para o IBS
    :ivar v_cred_pres_ibs: Valor do Crédito Presumido para o IBS
        vCredPresIBS = vBC x pCredPresIBS
    """

    class Meta:
        name = "TCRTCTotalIBSCredPres"

    p_cred_pres_ibs: str = field(
        metadata={
            "name": "pCredPresIBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,1}(\.[0-9]{2})?",
        }
    )
    v_cred_pres_ibs: str = field(
        metadata={
            "name": "vCredPresIBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )


@dataclass(kw_only=True)
class TcrtctotalIbsmun:
    """

    "

    :ivar v_dif_mun: Total do Diferimento do IBS municipal vDifMun =
        vIBSMun x pDifMun
    :ivar v_ibsmun: Total valor do IBS municipal vIBSMun = vBC x
        (pIBSMun ou pAliqEfetMun)
    """

    class Meta:
        name = "TCRTCTotalIBSMun"

    v_dif_mun: Optional[str] = field(
        default=None,
        metadata={
            "name": "vDifMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    v_ibsmun: str = field(
        metadata={
            "name": "vIBSMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )


@dataclass(kw_only=True)
class TcrtctotalIbsuf:
    """

    "

    :ivar v_dif_uf: Total do Diferimento do IBS estadual vDifUF = vIBSUF
        x pDifUF
    :ivar v_ibsuf: Total valor do IBS estadual vIBSUF = vBC x (pIBSUF ou
        pAliqEfetUF)
    """

    class Meta:
        name = "TCRTCTotalIBSUF"

    v_dif_uf: Optional[str] = field(
        default=None,
        metadata={
            "name": "vDifUF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    v_ibsuf: str = field(
        metadata={
            "name": "vIBSUF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )


@dataclass(kw_only=True)
class TcrtctotalTribCompraGov:
    """

    "

    :ivar p_ibsuf: Alíquota do IBS de competência do Estado
    :ivar v_ibsuf: Valor do Tributo do IBS da UF calculado
    :ivar p_ibsmun: Alíquota do IBS de competência do Município
    :ivar v_ibsmun: Valor do Tributo do IBS do Município calculado
    :ivar p_cbs: Alíquota da CBS
    :ivar v_cbs: Valor do Tributo da CBS calculado
    """

    class Meta:
        name = "TCRTCTotalTribCompraGov"

    p_ibsuf: str = field(
        metadata={
            "name": "pIBSUF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,1}(\.[0-9]{2})?",
        }
    )
    v_ibsuf: str = field(
        metadata={
            "name": "vIBSUF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )
    p_ibsmun: str = field(
        metadata={
            "name": "pIBSMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,1}(\.[0-9]{2})?",
        }
    )
    v_ibsmun: str = field(
        metadata={
            "name": "vIBSMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )
    p_cbs: str = field(
        metadata={
            "name": "pCBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,1}(\.[0-9]{2})?",
        }
    )
    v_cbs: str = field(
        metadata={
            "name": "vCBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )


@dataclass(kw_only=True)
class TcrtctotalTribRegular:
    """

    "

    :ivar p_aliq_efe_reg_ibsuf: Alíquota efetiva de tributação regular
        do IBS estadual
    :ivar v_trib_reg_ibsuf: Valor da tributação regular do IBS estadual
        vTribRegIBSUF = vBC x pAliqEfeRegIBSUF
    :ivar p_aliq_efe_reg_ibsmun: Alíquota efetiva de tributação regular
        do IBS municipal
    :ivar v_trib_reg_ibsmun: Valor da tributação regular do IBS
        municipal vTribRegIBSMun = vBC x pAliqEfeRegIBSMun
    :ivar p_aliq_efe_reg_cbs: Alíquota efetiva de tributação regular da
        CBS
    :ivar v_trib_reg_cbs: Valor da tributação regular da CBS vTribRegCBS
        = vBC x pAliqEfeRegCBS
    """

    class Meta:
        name = "TCRTCTotalTribRegular"

    p_aliq_efe_reg_ibsuf: str = field(
        metadata={
            "name": "pAliqEfeRegIBSUF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,1}(\.[0-9]{2})?",
        }
    )
    v_trib_reg_ibsuf: str = field(
        metadata={
            "name": "vTribRegIBSUF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )
    p_aliq_efe_reg_ibsmun: str = field(
        metadata={
            "name": "pAliqEfeRegIBSMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,1}(\.[0-9]{2})?",
        }
    )
    v_trib_reg_ibsmun: str = field(
        metadata={
            "name": "vTribRegIBSMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )
    p_aliq_efe_reg_cbs: str = field(
        metadata={
            "name": "pAliqEfeRegCBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,1}(\.[0-9]{2})?",
        }
    )
    v_trib_reg_cbs: str = field(
        metadata={
            "name": "vTribRegCBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )


@dataclass(kw_only=True)
class TcrtcvaloresIbscbsfed:
    """

    "

    :ivar p_cbs: Alíquota da União para CBS parametrizada no sistema
    :ivar p_red_aliq_cbs: Percentual da redução de alíquota da CBS
    :ivar p_aliq_efet_cbs: pAliqEfetCBS = pCBS x (1 - pRedAliqCBS) x (1
        - pRedutor) Se pRedAliqCBS não for informado na DPS, então
        pAliqEfetCBS é a própria pCBS
    """

    class Meta:
        name = "TCRTCValoresIBSCBSFed"

    p_cbs: str = field(
        metadata={
            "name": "pCBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,1}(\.[0-9]{2})?",
        }
    )
    p_red_aliq_cbs: Optional[str] = field(
        default=None,
        metadata={
            "name": "pRedAliqCBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,2}(\.[0-9]{2})?",
        },
    )
    p_aliq_efet_cbs: str = field(
        metadata={
            "name": "pAliqEfetCBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,1}(\.[0-9]{2})?",
        }
    )


@dataclass(kw_only=True)
class TcrtcvaloresIbscbsmun:
    """

    "

    :ivar p_ibsmun: Alíquota do Município para IBS da localidade de
        incidência parametrizada no sistema
    :ivar p_red_aliq_mun: Percentual de redução de alíquota municipal
    :ivar p_aliq_efet_mun: pAliqEfetMun = pIBSMun x (1 - pRedAliqMun) x
        (1 - pRedutor) Se pRedAliqMun não for informado na DPS, então
        pAliqEfetMun é a própria pIBSMun
    """

    class Meta:
        name = "TCRTCValoresIBSCBSMun"

    p_ibsmun: str = field(
        metadata={
            "name": "pIBSMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,1}(\.[0-9]{2})?",
        }
    )
    p_red_aliq_mun: Optional[str] = field(
        default=None,
        metadata={
            "name": "pRedAliqMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,2}(\.[0-9]{2})?",
        },
    )
    p_aliq_efet_mun: str = field(
        metadata={
            "name": "pAliqEfetMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,1}(\.[0-9]{2})?",
        }
    )


@dataclass(kw_only=True)
class TcrtcvaloresIbscbsuf:
    """

    "

    :ivar p_ibsuf: Alíquota da UF para IBS da localidade de incidência
        parametrizada no sistema
    :ivar p_red_aliq_uf: Percentual de redução de alíquota estadual
    :ivar p_aliq_efet_uf: pAliqEfetUF = pIBSUF x (1 - pRedAliqUF) x (1 -
        pRedutor) Se pRedAliqUF não for informado na DPS, então
        pAliqEfetUF é a própria pIBSUF
    """

    class Meta:
        name = "TCRTCValoresIBSCBSUF"

    p_ibsuf: str = field(
        metadata={
            "name": "pIBSUF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,1}(\.[0-9]{2})?",
        }
    )
    p_red_aliq_uf: Optional[str] = field(
        default=None,
        metadata={
            "name": "pRedAliqUF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,2}(\.[0-9]{2})?",
        },
    )
    p_aliq_efet_uf: str = field(
        metadata={
            "name": "pAliqEfetUF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,1}(\.[0-9]{2})?",
        }
    )


@dataclass(kw_only=True)
class TctribTotalMonet:
    """

    "

    :ivar v_tot_trib_fed: Valor monetário total aproximado dos tributos
        federais (R$).
    :ivar v_tot_trib_est: Valor monetário total aproximado dos tributos
        estaduais (R$).
    :ivar v_tot_trib_mun: Valor monetário total aproximado dos tributos
        municipais (R$).
    """

    class Meta:
        name = "TCTribTotalMonet"

    v_tot_trib_fed: str = field(
        metadata={
            "name": "vTotTribFed",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )
    v_tot_trib_est: str = field(
        metadata={
            "name": "vTotTribEst",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )
    v_tot_trib_mun: str = field(
        metadata={
            "name": "vTotTribMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )


@dataclass(kw_only=True)
class TctribTotalPercent:
    """

    "

    :ivar p_tot_trib_fed: Valor percentual total aproximado dos tributos
        federais (%).
    :ivar p_tot_trib_est: Valor percentual total aproximado dos tributos
        estaduais (%).
    :ivar p_tot_trib_mun: Valor percentual total aproximado dos tributos
        municipais (%).
    """

    class Meta:
        name = "TCTribTotalPercent"

    p_tot_trib_fed: str = field(
        metadata={
            "name": "pTotTribFed",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,2}(\.[0-9]{2})?",
        }
    )
    p_tot_trib_est: str = field(
        metadata={
            "name": "pTotTribEst",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,2}(\.[0-9]{2})?",
        }
    )
    p_tot_trib_mun: str = field(
        metadata={
            "name": "pTotTribMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,2}(\.[0-9]{2})?",
        }
    )


@dataclass(kw_only=True)
class TcvdescCondIncond:
    """

    "

    :ivar v_desc_incond: Valor monetário do desconto incondicionado
        (R$). OBS1: Para os códigos de tributação nacional do subitem
        99.03, vDescIncond = pCopropriedade x vDescIncondTot OBS2: Para
        os códigos de tributação nacional do subitem 99.05
        (condomínios), vDescIncond = ∑ vDesconto do tipo (tpDesconto) 1
        - Desconto Incondicionado.
    :ivar v_desc_cond: Valor monetário do desconto condicionado (R$).
        OBS1: Para os códigos de tributação nacional do subitem 99.03,
        vDescCond = pCopropriedade x vDescCondTot OBS2: Para os códigos
        de tributação nacional do subitem 99.05 (condomínios), vDescCond
        = ∑ vDesconto do tipo (tpDesconto) 2 - Desconto Condicionado.
    """

    class Meta:
        name = "TCVDescCondIncond"

    v_desc_incond: Optional[str] = field(
        default=None,
        metadata={
            "name": "vDescIncond",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    v_desc_cond: Optional[str] = field(
        default=None,
        metadata={
            "name": "vDescCond",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )


@dataclass(kw_only=True)
class TcvservPrest:
    """

    "

    :ivar v_receb: Valor monetário recebido pelo intermediário do
        serviço (R$)
    :ivar v_serv: Valor monetário do serviço (R$). OBS1: Para os códigos
        de tributação nacional do subitem 99.03 (locações e
        equiparados), vServ = pCopropriedade x vTotOper OBS2: Para os
        códigos de tributação nacional do subitem 99.05 (condomínios),
        vServ = ∑ vCobranca.
    """

    class Meta:
        name = "TCVServPrest"

    v_receb: Optional[str] = field(
        default=None,
        metadata={
            "name": "vReceb",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    v_serv: str = field(
        metadata={
            "name": "vServ",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )


@dataclass(kw_only=True)
class TccomExterior:
    """

    "

    :ivar md_prestacao: Modo de Prestação: 0 - Desconhecido (tipo não
        informado na nota de origem); 1 - Transfronteiriço; 2 - Consumo
        no Brasil; 3 - Movimento Temporário de Pessoas Físicas; 4 -
        Consumo no Exterior; 5 - Consumo concomitante no território
        nacional e exterior;
    :ivar vinc_prest: Vínculo entre as partes no negócio: 0 - Sem
        vínculo com o Tomador/Prestador 1 - Controlada; 2 -
        Controladora; 3 - Coligada; 4 - Matriz; 5 - Filial ou sucursal;
        6 - Outro vínculo; 9 - Desconhecido (tipo não informado na nota
        de origem);
    :ivar tp_moeda: Identifica a moeda da transação comercial. O usuário
        deve informar o código da moeda.
    :ivar n_fatura: Número da identificação da fatura de serviços ou do
        documento que comprove a transação (DECRETO Nº 12.955, DE 29 DE
        ABRIL DE 2026, Art. 74 § 1º )
    :ivar v_fatura: Valor total da fatura de serviços ou do documento
        que comprove a transação, expresso na moeda identificada em
        tpMoeda (DECRETO Nº 12.955, DE 29 DE ABRIL DE 2026, Art. 74,
        §1º).
    :ivar mec_afcomex_p: Mecanismo de apoio/fomento ao Comércio Exterior
        utilizado pelo prestador do serviço: 00 - Desconhecido (tipo não
        informado na nota de origem); 01 - Nenhum; 02 - ACC -
        Adiantamento sobre Contrato de Câmbio – Redução a Zero do IR e
        do IOF; 03 - ACE – Adiantamento sobre Cambiais Entregues -
        Redução a Zero do IR e do IOF; 04 - BNDES-Exim Pós-Embarque –
        Serviços; 05 - BNDES-Exim Pré-Embarque - Serviços; 06 - FGE -
        Fundo de Garantia à Exportação; 07 - PROEX - EQUALIZAÇÃO 08 -
        PROEX - Financiamento;
    :ivar mec_afcomex_t: Mecanismo de apoio/fomento ao Comércio Exterior
        utilizado pelo tomador do serviço: 00 - Desconhecido (tipo não
        informado na nota de origem); 01 - Nenhum; 02 - Adm. Pública e
        Repr. Internacional; 03 - Alugueis e Arrend. Mercantil de
        maquinas, equip., embarc. e aeronaves; 04 - Arrendamento
        Mercantil de aeronave para empresa de transporte aéreo público;
        05 - Comissão a agentes externos na exportação; 06 - Despesas de
        armazenagem, mov. e transporte de carga no exterior; 07 -
        Eventos FIFA (subsidiária); 08 - Eventos FIFA; 09 - Fretes,
        arrendamentos de embarcações ou aeronaves e outros; 10 -
        Material Aeronáutico; 11 - Promoção de Bens no Exterior; 12 -
        Promoção de Dest. Turísticos Brasileiros; 13 - Promoção do
        Brasil no Exterior; 14 - Promoção Serviços no Exterior; 15 -
        RECINE; 16 - RECOPA; 17 - Registro e Manutenção de marcas,
        patentes e cultivares; 18 - REICOMP; 19 - REIDI; 20 - REPENEC;
        21 - REPES; 22 - RETAERO; 23 - RETID; 24 - Royalties,
        Assistência Técnica, Científica e Assemelhados; 25 - Serviços de
        avaliação da conformidade vinculados aos Acordos da OMC; 26 -
        ZPE;
    :ivar mov_temp_bens: Vínculo da Operação à Movimentação Temporária
        de Bens: 0 - Desconhecido (tipo não informado na nota de
        origem); 1 - Não; 2 - Vinculada - Declaração Única de
        Importação; 3 - Vinculada - Declaração Única de Exportação;
    :ivar n_duimp: Número da Declaração Única de Importação (DUIMP)
    :ivar n_due: Número da Declaração Única de Exportação (DU-E)
    :ivar mdic: Indicador se a NFS-e deverá ser disponibilizada ao MDIC.
        0 - Não enviar para o MDIC; 1 - Enviar para o MDIC;
    :ivar n_cont_cambio: Número da identificação do contrato de câmbio
        ou do documento que comprove o pagamento (Art. 74, § 1º, do
        DECRETO Nº 12.955, DE 29 DE ABRIL DE 2026, que Regulamenta a
        Contribuição Social sobre Bens e Serviços – CBS e dá outras
        providências.)
    """

    class Meta:
        name = "TCComExterior"

    md_prestacao: TsmodoPrestacao = field(
        metadata={
            "name": "mdPrestacao",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    vinc_prest: TsvincPrest = field(
        metadata={
            "name": "vincPrest",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    tp_moeda: str = field(
        metadata={
            "name": "tpMoeda",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "max_length": 3,
            "white_space": "preserve",
            "pattern": r"[0-9]{3}",
        }
    )
    n_fatura: Optional[str] = field(
        default=None,
        metadata={
            "name": "nFatura",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_length": 20,
            "white_space": "preserve",
            "pattern": r"[0-9]{1,20}",
        },
    )
    v_fatura: Optional[str] = field(
        default=None,
        metadata={
            "name": "vFatura",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    mec_afcomex_p: TsmecAfcomExPrest = field(
        metadata={
            "name": "mecAFComexP",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    mec_afcomex_t: TsmecAfcomExToma = field(
        metadata={
            "name": "mecAFComexT",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    mov_temp_bens: TsmovTempBens = field(
        metadata={
            "name": "movTempBens",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    n_duimp: Optional[str] = field(
        default=None,
        metadata={
            "name": "nDUIMP",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 15,
            "max_length": 15,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        },
    )
    n_due: Optional[str] = field(
        default=None,
        metadata={
            "name": "nDUE",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 14,
            "max_length": 14,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        },
    )
    mdic: TsenvMdic = field(
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    n_cont_cambio: Optional[str] = field(
        default=None,
        metadata={
            "name": "nContCambio",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_length": 20,
            "white_space": "preserve",
            "pattern": r"[0-9]{1,20}",
        },
    )


@dataclass(kw_only=True)
class TcemitRepres:
    class Meta:
        name = "TCEmitRepres"

    ind_representacao: TcemitRepresIndRepresentacao = field(
        metadata={
            "name": "indRepresentacao",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    cnpj: Optional[str] = field(
        default=None,
        metadata={
            "name": "CNPJ",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_length": 14,
            "white_space": "preserve",
            "pattern": r"[0-9A-Z]{14}",
        },
    )
    cpf: Optional[str] = field(
        default=None,
        metadata={
            "name": "CPF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_length": 11,
            "white_space": "preserve",
            "pattern": r"[0-9]{11}",
        },
    )


@dataclass(kw_only=True)
class TcenderObraEvento:
    """

    "

    :ivar cep: Número do CEP
    :ivar end_ext: Grupo de informações específicas de endereço no
        exterior
    :ivar x_lgr: Tipo e nome do logradouro da localização do imóvel
    :ivar nro: Número do imóvel
    :ivar x_cpl: Complemento do endereço
    :ivar x_bairro: Bairro
    """

    class Meta:
        name = "TCEnderObraEvento"

    cep: Optional[str] = field(
        default=None,
        metadata={
            "name": "CEP",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"[0-9]{8}",
        },
    )
    end_ext: Optional[TcenderExtSimples] = field(
        default=None,
        metadata={
            "name": "endExt",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    x_lgr: str = field(
        metadata={
            "name": "xLgr",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 255,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        }
    )
    nro: str = field(
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 60,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        }
    )
    x_cpl: Optional[str] = field(
        default=None,
        metadata={
            "name": "xCpl",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 156,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        },
    )
    x_bairro: str = field(
        metadata={
            "name": "xBairro",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 60,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        }
    )


@dataclass(kw_only=True)
class Tcendereco:
    """

    "

    :ivar end_nac: Grupo de informações específicas de endereço nacional
    :ivar end_ext: Grupo de informações específicas de endereço no
        exterior
    :ivar x_lgr: Tipo e nome do logradouro da localização do imóvel
    :ivar nro: Número do imóvel
    :ivar x_cpl: Complemento do endereço
    :ivar x_bairro: Bairro
    """

    class Meta:
        name = "TCEndereco"

    end_nac: Optional[TcenderNac] = field(
        default=None,
        metadata={
            "name": "endNac",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    end_ext: Optional[TcenderExt] = field(
        default=None,
        metadata={
            "name": "endExt",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    x_lgr: str = field(
        metadata={
            "name": "xLgr",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 255,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        }
    )
    nro: str = field(
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 60,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        }
    )
    x_cpl: Optional[str] = field(
        default=None,
        metadata={
            "name": "xCpl",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 156,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        },
    )
    x_bairro: str = field(
        metadata={
            "name": "xBairro",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 60,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        }
    )


@dataclass(kw_only=True)
class TcenderecoEmitente:
    """

    "

    :ivar x_lgr: Tipo e nome do logradouro da localização do imóvel
    :ivar nro: Número do imóvel
    :ivar x_cpl: Complemento do endereço
    :ivar x_bairro: Bairro
    :ivar c_mun: Código do município, conforme Tabela do IBGE
    :ivar uf: Sigla da unidade da federação do município do endereço do
        emitente.
    :ivar cep: Número do CEP
    """

    class Meta:
        name = "TCEnderecoEmitente"

    x_lgr: str = field(
        metadata={
            "name": "xLgr",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 255,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        }
    )
    nro: str = field(
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 60,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        }
    )
    x_cpl: Optional[str] = field(
        default=None,
        metadata={
            "name": "xCpl",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 156,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        },
    )
    x_bairro: str = field(
        metadata={
            "name": "xBairro",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 60,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        }
    )
    c_mun: str = field(
        metadata={
            "name": "cMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"[0-9]{7}",
        }
    )
    uf: Tsuf = field(
        metadata={
            "name": "UF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    cep: str = field(
        metadata={
            "name": "CEP",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"[0-9]{8}",
        }
    )


@dataclass(kw_only=True)
class TcenderecoSimples:
    """

    "

    :ivar cep: Número do CEP
    :ivar end_ext: Grupo de informações específicas de endereço no
        exterior
    :ivar x_lgr: Tipo e nome do logradouro da localização do imóvel
    :ivar nro: Número do imóvel
    :ivar x_cpl: Complemento do endereço
    :ivar x_bairro: Bairro
    """

    class Meta:
        name = "TCEnderecoSimples"

    cep: Optional[str] = field(
        default=None,
        metadata={
            "name": "CEP",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"[0-9]{8}",
        },
    )
    end_ext: Optional[TcenderExtSimples] = field(
        default=None,
        metadata={
            "name": "endExt",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    x_lgr: str = field(
        metadata={
            "name": "xLgr",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 255,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        }
    )
    nro: str = field(
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 60,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        }
    )
    x_cpl: Optional[str] = field(
        default=None,
        metadata={
            "name": "xCpl",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 156,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        },
    )
    x_bairro: str = field(
        metadata={
            "name": "xBairro",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 60,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        }
    )


@dataclass(kw_only=True)
class TcexigSuspensa:
    """

    "

    :ivar tp_susp: Opção para Exigibilidade Suspensa: 1 - Exigibilidade
        Suspensa por Decisão Judicial; 2 - Exigibilidade Suspensa por
        Processo Administrativo;
    :ivar n_processo: Número do processo judicial ou administrativo de
        suspensão da exigibilidade
    """

    class Meta:
        name = "TCExigSuspensa"

    tp_susp: TsopExigSuspensa = field(
        metadata={
            "name": "tpSusp",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    n_processo: str = field(
        metadata={
            "name": "nProcesso",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "pattern": r"[0-9]{30}",
        }
    )


@dataclass(kw_only=True)
class TcinfoCompl:
    """

    "

    :ivar id_doc_tec: Identificador de Documento de Responsabilidade
        Técnica: ART, RRT, DRT, Outros.
    :ivar doc_ref: Chave da nota, número identificador da nota, número
        do contrato ou outro identificador de documento emitido pelo
        prestador de serviços, que subsidia a emissão dessa nota pelo
        tomador do serviço ou intermediário (preenchimento obrigatório
        caso a nota esteja sendo emitida pelo Tomador ou intermediário
        do serviço).
    :ivar x_ped: Número do  pedido/ordem de compra/ordem de
        serviço/projeto que autorize a prestação do serviço em operações
        B2B - Informação de interesse do tomador do serviço para
        controle e gestão da Negociação
    :ivar g_item_ped: Grupo de itens do pedido/ordem de compra/ordem de
        serviço/projeto
    :ivar x_inf_comp: Informações complementares
    """

    class Meta:
        name = "TCInfoCompl"

    id_doc_tec: Optional[str] = field(
        default=None,
        metadata={
            "name": "idDocTec",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 40,
            "white_space": "preserve",
        },
    )
    doc_ref: Optional[str] = field(
        default=None,
        metadata={
            "name": "docRef",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 255,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        },
    )
    x_ped: Optional[str] = field(
        default=None,
        metadata={
            "name": "xPed",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 60,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        },
    )
    g_item_ped: Optional[TcinfoItemPed] = field(
        default=None,
        metadata={
            "name": "gItemPed",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    x_inf_comp: Optional[str] = field(
        default=None,
        metadata={
            "name": "xInfComp",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 2000,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        },
    )


@dataclass(kw_only=True)
class TcrtcdescontoCondominio:
    """

    "

    :ivar tp_desconto: Tipo do desconto: 1 - Desconto Incondicionado; 2
        - Desconto Condicionado;
    :ivar x_tp_desconto: Descrição do tipo do desconto aplicado pelo
        Condomínio.
    :ivar v_desconto: Valor do desconto em R$. Os valores informados em
        vDesconto devem corresponder aos valores de vDescIncond e
        vDescCond, conforme o tipo de desconto (tpDesconto) informado.
    """

    class Meta:
        name = "TCRTCDescontoCondominio"

    tp_desconto: TsrtctpDesconto = field(
        metadata={
            "name": "tpDesconto",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    x_tp_desconto: str = field(
        metadata={
            "name": "xTpDesconto",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 150,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        }
    )
    v_desconto: str = field(
        metadata={
            "name": "vDesconto",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )


@dataclass(kw_only=True)
class TcrtcdetCobrancaCondominio:
    """

    "

    :ivar tp_det_cobranca: Tipo de detalhamento da cobrança (ver domínio
        em TSRTCTpDetCobranca). A informação do grupo de detalhamento
        das cobranças (gDetCobranca) é facultativa. Contudo, caso seja
        informado, o valor de tpDetCobranca deve ter correlação com o
        valor informado em tpCobranca: - Se tpCobranca = 01 então
        tpDetCobranca = (001, 002, 003, 004, 005, 006, 018, 035, 036 ou
        999); - Se tpCobranca = 02 então tpDetCobranca = (007, 008, 009,
        010, 011, 012, 013, 014, 017, 018, 019, 023, 025, 026, 027, 029,
        031, 032, 033, 034 ou 999); - Se tpCobranca = 03 então
        tpDetCobranca = (018, 028 ou 999); - Se tpCobranca = 04 então
        tpDetCobranca = (015, 016, 020, 021, 022, 024 ou 999); - Se
        tpCobranca = 05 então tpDetCobranca = (018, 030 ou 999); - Se
        tpCobranca = 99 então tpDetCobranca pode ter qualquer valor;
    :ivar x_tp_det_cobranca: Descrição do tipo de detalhamento da
        cobrança. Somente deve ser informado quando tpDetCobranca = 999.
    :ivar v_det_cobranca: Valor detalhado da cobrança em R$ que irá
        compor vCobranca
    """

    class Meta:
        name = "TCRTCDetCobrancaCondominio"

    tp_det_cobranca: TsrtctpDetCobranca = field(
        metadata={
            "name": "tpDetCobranca",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    x_tp_det_cobranca: Optional[str] = field(
        default=None,
        metadata={
            "name": "xTpDetCobranca",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 150,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        },
    )
    v_det_cobranca: str = field(
        metadata={
            "name": "vDetCobranca",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )


@dataclass(kw_only=True)
class TcrtcinfoTributosSitClas:
    """

    "

    :ivar c_cred_pres: Código e Classificação do Crédito Presumido: IBS
        e CBS
    :ivar g_trib_regular: Grupo de informações da Tributação Regular
    :ivar g_dif: Grupo de informações relacionadas ao diferimento para
        IBS e CBS
    """

    class Meta:
        name = "TCRTCInfoTributosSitClas"

    c_cred_pres: Optional[str] = field(
        default=None,
        metadata={
            "name": "cCredPres",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"[0-9]{2}",
        },
    )
    g_trib_regular: Optional[TcrtcinfoTributosTribRegular] = field(
        default=None,
        metadata={
            "name": "gTribRegular",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    g_dif: Optional[TcrtcinfoTributosDif] = field(
        default=None,
        metadata={
            "name": "gDif",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )


@dataclass(kw_only=True)
class TcrtclistaDocDfe:
    """

    "

    :ivar tipo_chave_dfe: Documento fiscal a que se refere a chaveDfe
        que seja um dos documentos do Repositório Nacional
    :ivar x_tipo_chave_dfe: Descrição da DF-e a que se refere a chaveDfe
        que seja um dos documentos do Repositório Nacional Deve ser
        preenchido apenas quando "tipoChaveDFe = 9 (Outro)"
    :ivar chave_dfe: Chave do Documento Fiscal eletrônico do repositório
        nacional referenciado para os casos de operações já tributadas
    """

    class Meta:
        name = "TCRTCListaDocDFe"

    tipo_chave_dfe: TsrtctipoChaveDfe = field(
        metadata={
            "name": "tipoChaveDFe",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    x_tipo_chave_dfe: Optional[str] = field(
        default=None,
        metadata={
            "name": "xTipoChaveDFe",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 255,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        },
    )
    chave_dfe: str = field(
        metadata={
            "name": "chaveDFe",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 50,
            "white_space": "preserve",
        }
    )


@dataclass(kw_only=True)
class TcrtclistaDocFornec:
    """

    "

    :ivar cnpj: Número da inscrição no Cadastro Nacional de Pessoa
        Jurídica (CNPJ) do Fornecedor do serviço
    :ivar cpf: Número da inscrição no Cadastro de Pessoa Física (CPF) do
        Fornecedor do serviço
    :ivar nif: Este elemento só deverá ser preenchido para fornecedores
        não residentes no Brasil
    :ivar c_nao_nif: Motivo para não informação do NIF: 0 - Não
        informado na nota de origem; 1 - Dispensado do NIF; 2 - Não
        exigência do NIF;
    :ivar x_nome: Nome / Razão Social do do Fornecedor do serviço
    """

    class Meta:
        name = "TCRTCListaDocFornec"

    cnpj: Optional[str] = field(
        default=None,
        metadata={
            "name": "CNPJ",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_length": 14,
            "white_space": "preserve",
            "pattern": r"[0-9A-Z]{14}",
        },
    )
    cpf: Optional[str] = field(
        default=None,
        metadata={
            "name": "CPF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_length": 11,
            "white_space": "preserve",
            "pattern": r"[0-9]{11}",
        },
    )
    nif: Optional[str] = field(
        default=None,
        metadata={
            "name": "NIF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 40,
            "white_space": "preserve",
        },
    )
    c_nao_nif: Optional[TscodNaoNif] = field(
        default=None,
        metadata={
            "name": "cNaoNIF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    x_nome: str = field(
        metadata={
            "name": "xNome",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 150,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        }
    )


@dataclass(kw_only=True)
class TcrtctotalCbs:
    """

    "

    :ivar g_cbscred_pres: Grupo de valores referentes ao crédito
        presumido para CBS
    :ivar v_dif_cbs: Total do Diferimento CBS vDifCBS = vCBS x pDifCBS
    :ivar v_cbs: Total valor da CBS da União vCBS = vBC x (pCBS ou
        pAliqEfetCBS)
    """

    class Meta:
        name = "TCRTCTotalCBS"

    g_cbscred_pres: Optional[TcrtctotalCbscredPres] = field(
        default=None,
        metadata={
            "name": "gCBSCredPres",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    v_dif_cbs: Optional[str] = field(
        default=None,
        metadata={
            "name": "vDifCBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    v_cbs: str = field(
        metadata={
            "name": "vCBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )


@dataclass(kw_only=True)
class TcrtctotalIbs:
    """

    "

    :ivar v_ibstot: Valor total do IBS. vIBSTot = vIBSUF + vIBSMun
    :ivar g_ibscred_pres: Grupo de valores referentes ao crédito
        presumido para IBS
    :ivar g_ibsuftot: Grupo de valores referentes ao IBS Estadual
    :ivar g_ibsmun_tot: Grupo de valores referentes ao IBS Municipal
    """

    class Meta:
        name = "TCRTCTotalIBS"

    v_ibstot: str = field(
        metadata={
            "name": "vIBSTot",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )
    g_ibscred_pres: Optional[TcrtctotalIbscredPres] = field(
        default=None,
        metadata={
            "name": "gIBSCredPres",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    g_ibsuftot: TcrtctotalIbsuf = field(
        metadata={
            "name": "gIBSUFTot",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    g_ibsmun_tot: TcrtctotalIbsmun = field(
        metadata={
            "name": "gIBSMunTot",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )


@dataclass(kw_only=True)
class TcrtcvaloresBcimoveis:
    """

    "

    :ivar tp_ajuste_bcloc_imoveis: Tipo de parcela não integrante da
        base de cálculo do IBS e da CBS; 01 = Tributos inclusos no
        aluguel ou equivalente (Ex.: IPTU, Contribuição de melhoria) -
        apenas para NBS 1.1002.10.00 ou 1.1002.20.00; 02 = Emolumento
        incluso no aluguel ou equivalente - apenas para NBS 1.1002.10.00
        ou 1.1002.20.00; 03 = Condomínio incluso no aluguel ou
        equivalente - apenas para NBS 1.1002.10.00 ou 1.1002.20.00; 04 =
        Redutor Social - apenas para a NBS 1.1002.10.00; 99 = Outras
        parcelas inclusas no aluguel ou equivalente;
    :ivar x_tp_ajuste_bcloc_imoveis: Descrição do tipo de parcela não
        integrante da base de cálculo do IBS e da CBS quando a opção for
        "99  = Outras parcelas inclusas no aluguel ou equivalente".
    :ivar v_ajuste_bcloc_imoveis: Valor monetário utilizado para não
        inclusão na base de cálculo do IBS e da CBS da NFS-e que está
        sendo emitida (R$). (Informar o valor total da parcela não
        integrante da base de cálculo - IPTU, Condomínio, Redutor
        social, etc. -, não devendo ser inserido o valor proporcional do
        coproprietário)
    """

    class Meta:
        name = "TCRTCValoresBCImoveis"

    tp_ajuste_bcloc_imoveis: TsajusteBclocImoveis = field(
        metadata={
            "name": "tpAjusteBCLocImoveis",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    x_tp_ajuste_bcloc_imoveis: Optional[str] = field(
        default=None,
        metadata={
            "name": "xTpAjusteBCLocImoveis",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 150,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        },
    )
    v_ajuste_bcloc_imoveis: str = field(
        metadata={
            "name": "vAjusteBCLocImoveis",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )


@dataclass(kw_only=True)
class TcrtcvaloresIbscbs:
    """

    "

    :ivar v_bc: Valor da base de cálculo (BC) do IBS/CBS antes das
        reduções para cálculo do tributo bruto vBC = vServ - descIncond
        – (vCalcAjusteBCIBSCBS ou vCalcAjusteBCLocImoveis) – vISSQN +
        (vAjusteBCIBSCBSComExt) – vPIS - vCOFINS (até 2026) ou vBC =
        vServ - descIncond – (vCalcAjusteBCIBSCBS ou
        vCalcAjusteBCLocImoveis) – vISSQN + (vAjusteBCIBSCBSComExt) (a
        partir de 2027 até 2032)
    :ivar v_calc_ajuste_bcloc_imoveis: Valor monetário (R$) total
        relativo aos valores de ajuste (dedução/redução) da Base de
        Cálculo do IBS e da CBS referentes às operações de locação,
        cessão onerosa ou arrendamento de bens imóveis. Apenas para os
        subitens 99.03.
    :ivar v_calc_ajuste_bcibscbs: Valor monetário (R$) total relativo a
        glosa de serviços de saúde ou a operações de terceiros, objeto
        de reembolso, repasse ou ressarcimento pelo recebedor,
        devidamente referenciados, e que não integram da base de cálculo
        (BC) do IBS e da CBS.
    :ivar uf: Grupo de Informações relativas aos valores do IBS Estadual
    :ivar mun: Grupo de Informações relativas aos valores do IBS
        Municipal
    :ivar fed: Grupo de Informações relativas aos valores da CBS
    """

    class Meta:
        name = "TCRTCValoresIBSCBS"

    v_bc: Optional[str] = field(
        default=None,
        metadata={
            "name": "vBC",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    v_calc_ajuste_bcloc_imoveis: Optional[str] = field(
        default=None,
        metadata={
            "name": "vCalcAjusteBCLocImoveis",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    v_calc_ajuste_bcibscbs: Optional[str] = field(
        default=None,
        metadata={
            "name": "vCalcAjusteBCIBSCBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    uf: TcrtcvaloresIbscbsuf = field(
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    mun: TcrtcvaloresIbscbsmun = field(
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    fed: TcrtcvaloresIbscbsfed = field(
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )


@dataclass(kw_only=True)
class TcregTrib:
    """

    "

    :ivar op_simp_nac: Situação perante o Simples Nacional: 1 - Não
        Optante; 2 - Optante - Microempreendedor Individual (MEI); 3 -
        Optante - Microempresa ou Empresa de Pequeno Porte (ME/EPP);
    :ivar reg_ap_trib_sn: Opção para que o contribuinte optante pelo
        Simples Nacional ME/EPP (opSimpNac = 3) possa indicar, ao emitir
        o documento fiscal, em qual regime de apuração os tributos
        federais e municipal estão inseridos, caso tenha ultrapassado
        algum sublimite ou limite definido para o Simples Nacional. 1 –
        Regime de apuração dos tributos federais e municipal pelo SN; 2
        – Regime de apuração dos tributos federais pelo SN e ISSQN  por
        fora do SN conforme respectiva legislação municipal do tributo;
        3 – Regime de apuração dos tributos federais e municipal por
        fora do SN conforme respectivas legislações federal e municipal
        de cada tributo;
    :ivar reg_esp_trib: Tipos de Regimes Especiais de Tributação: 0 -
        Nenhum; 1 - Ato Cooperado (Cooperativa); 2 - Estimativa; 3 -
        Microempresa Municipal; 4 - Notário ou Registrador; 5 -
        Profissional Autônomo; 6 - Sociedade de Profissionais; 9 -
        Outros;
    """

    class Meta:
        name = "TCRegTrib"

    op_simp_nac: TsopSimpNac = field(
        metadata={
            "name": "opSimpNac",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    reg_ap_trib_sn: Optional[TsregimeApuracaoSimpNac] = field(
        default=None,
        metadata={
            "name": "regApTribSN",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    reg_esp_trib: TsregEspTrib = field(
        metadata={
            "name": "regEspTrib",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )


@dataclass(kw_only=True)
class Tcsubstituicao:
    """

    "

    :ivar ch_substda: Chave de acesso da NFS-e a ser substituída
    :ivar c_motivo: Código de justificativa para substituição de NFS-e:
        01 - Desenquadramento de NFS-e do Simples Nacional; 02 -
        Enquadramento de NFS-e no Simples Nacional; 03 - Inclusão
        Retroativa de Imunidade/Isenção para NFS-e; 04 - Exclusão
        Retroativa de Imunidade/Isenção para NFS-e; 05 - Rejeição de
        NFS-e pelo tomador ou pelo intermediário se responsável pelo
        recolhimento do tributo; 99 - Outros;
    :ivar x_motivo: Descrição do motivo da substituição da NFS-e
    """

    class Meta:
        name = "TCSubstituicao"

    ch_substda: str = field(
        metadata={
            "name": "chSubstda",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "max_length": 50,
            "white_space": "preserve",
            "pattern": r"[0-9]{9}[0-9A-Z]{14}[0-9]{22}[0-9A-Z]{4}[0-9]",
        }
    )
    c_motivo: TscodJustSubst = field(
        metadata={
            "name": "cMotivo",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    x_motivo: Optional[str] = field(
        default=None,
        metadata={
            "name": "xMotivo",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 15,
            "max_length": 255,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        },
    )


@dataclass(kw_only=True)
class TctribOutrosPisCofins:
    """

    "

    :ivar cst: Código de Situação Tributária do PIS/COFINS (CST): 00 -
        Nenhum; 01 - Operação Tributável com Alíquota Básica; 02 -
        Operação Tributável com Alíquota Diferenciada; 03 - Operação
        Tributável com Alíquota por Unidade de Medida de Produto; 04 -
        Operação Tributável monofásica - Revenda a Alíquota Zero; 05 -
        Operação Tributável por Substituição Tributária; 06 - Operação
        Tributável a Alíquota Zero; 07 - Operação Isenta da
        Contribuição; 08 - Operação sem Incidência da Contribuição; 09 -
        Operação com Suspensão da Contribuição; 49 - Outras Operações de
        Saída; 50 - Operação com Direito a Crédito – Vinculada
        Exclusivamente a Receita Tributada no Mercado Interno; 51 -
        Operação com Direito a Crédito – Vinculada Exclusivamente a
        Receita Não-Tributada no Mercado Interno; 52 - Operação com
        Direito a Crédito – Vinculada Exclusivamente a Receita de
        Exportação; 53 - Operação com Direito a Crédito – Vinculada a
        Receitas Tributadas e Não-Tributadas no Mercado Interno; 54 -
        Operação com Direito a Crédito – Vinculada a Receitas Tributadas
        no Mercado Interno e de Exportação; 55 - Operação com Direito a
        Crédito – Vinculada a Receitas Não Tributadas no Mercado Interno
        e de Exportação; 56 - Operação com Direito a Crédito – Vinculada
        a Receitas Tributadas e Não-Tributadas no Mercado Interno e de
        Exportação; 60 - Crédito Presumido – Operação de Aquisição
        Vinculada Exclusivamente a Receita Tributada no Mercado Interno;
        61 - Crédito Presumido – Operação de Aquisição Vinculada
        Exclusivamente a Receita Não-Tributada no Mercado Interno; 62 -
        Crédito Presumido – Operação de Aquisição Vinculada
        Exclusivamente a Receita de Exportação; 63 - Crédito Presumido –
        Operação de Aquisição Vinculada a Receitas Tributadas e Não-
        Tributadas no Mercado Interno; 64 - Crédito Presumido – Operação
        de Aquisição Vinculada a Receitas Tributadas no Mercado Interno
        e de Exportação; 65 - Crédito Presumido – Operação de Aquisição
        Vinculada a Receitas Não-Tributadas no Mercado Interno e de
        Exportação; 66 - Crédito Presumido – Operação de Aquisição
        Vinculada a Receitas Tributadas e Não-Tributadas no Mercado
        Interno e de Exportação; 67 - Crédito Presumido – Outras
        Operações; 70 - Operação de Aquisição sem Direito a Crédito; 71
        - Operação de Aquisição com Isenção; 72 - Operação de Aquisição
        com Suspensão; 73 - Operação de Aquisição a Alíquota Zero; 74 -
        Operação de Aquisição sem Incidência da Contribuição; 75 -
        Operação de Aquisição por Substituição Tributária; 98 - Outras
        Operações de Entrada; 99 - Outras Operações;
    :ivar v_bcpis_cofins: Valor da Base de Cálculo do PIS/COFINS,
        relativo à apuração própria (R$).
    :ivar p_aliq_pis: Alíquota do PIS, relativa à apuração própria (%).
    :ivar p_aliq_cofins: Alíquota da COFINS, relativa à apuração própria
        (%).
    :ivar v_pis: Valor do débito de PIS apuração própria (R$).
    :ivar v_cofins: Valor do débito de COFINS apuração própria (R$).
    :ivar tp_ret_pis_cofins: Tipo de retenção do PIS/COFINS: 0 -
        PIS/COFINS/CSLL Não Retidos; 1 - PIS/COFINS Retidos; 2 -
        PIS/COFINS Não Retidos; 3 - PIS/COFINS/CSLL Retidos; 4 -
        PIS/COFINS Retidos, CSLL Não Retido; 5 - PIS Retido, COFINS/CSLL
        Não Retido; 6 - COFINS Retido, PIS/CSLL Não Retido; 7 - PIS Não
        Retido, COFINS/CSLL Retidos; 8 - PIS/COFINS Não Retidos, CSLL
        Retido; 9 - COFINS Não Retido, PIS/CSLL Retidos;
    """

    class Meta:
        name = "TCTribOutrosPisCofins"

    cst: TstipoCst = field(
        metadata={
            "name": "CST",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    v_bcpis_cofins: Optional[str] = field(
        default=None,
        metadata={
            "name": "vBCPisCofins",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    p_aliq_pis: Optional[str] = field(
        default=None,
        metadata={
            "name": "pAliqPis",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,1}(\.[0-9]{2})?",
        },
    )
    p_aliq_cofins: Optional[str] = field(
        default=None,
        metadata={
            "name": "pAliqCofins",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,1}(\.[0-9]{2})?",
        },
    )
    v_pis: Optional[str] = field(
        default=None,
        metadata={
            "name": "vPis",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    v_cofins: Optional[str] = field(
        default=None,
        metadata={
            "name": "vCofins",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    tp_ret_pis_cofins: Optional[TstipoRetPiscofins] = field(
        default=None,
        metadata={
            "name": "tpRetPisCofins",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )


@dataclass(kw_only=True)
class TctribTotal:
    """

    "

    :ivar v_tot_trib: Valor monetário total aproximado dos tributos, em
        conformidade com o artigo 1o da Lei no 12.741/2012
    :ivar p_tot_trib: Valor percentual total aproximado dos tributos, em
        conformidade com o artigo 1o da Lei no 12.741/2012
    :ivar ind_tot_trib: Indicador de informação de valor total de
        tributos. Possui valor fixo igual a zero (indTotTrib=0). Não
        informar nenhum valor estimado para os Tributos (Decreto
        8.264/2014). 0 - Não;
    :ivar p_tot_trib_sn: Valor percentual aproximado do total dos
        tributos da alíquota do Simples Nacional (%)
    """

    class Meta:
        name = "TCTribTotal"

    v_tot_trib: Optional[TctribTotalMonet] = field(
        default=None,
        metadata={
            "name": "vTotTrib",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    p_tot_trib: Optional[TctribTotalPercent] = field(
        default=None,
        metadata={
            "name": "pTotTrib",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    ind_tot_trib: Optional[TstipoIndTotTrib] = field(
        default=None,
        metadata={
            "name": "indTotTrib",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    p_tot_trib_sn: Optional[str] = field(
        default=None,
        metadata={
            "name": "pTotTribSN",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,1}(\.[0-9]{2})?",
        },
    )


@dataclass(kw_only=True)
class TcvaloresNfse:
    """

    "

    :ivar v_calc_ajuste_bcissqn: Valor monetário (R$) do ajuste
        (dedução/redução) da base de cálculo (BC) do ISSQN.
    :ivar tp_bm: Tipo Benefício Municipal (BM): 1) Isenção; 2) Redução
        da BC em 'ppBM' %; 3) Redução da BC em R$ 'vInfoBM'; 4) Alíquota
        Diferenciada de 'aliqDifBM' %;
    :ivar v_calc_bm: Valor monetário (R$) do percentual de redução da
        base de cálculo (BC) do ISSQN devido a um benefício municipal
        (BM).
    :ivar v_bc: Valor da Base de Cálculo do ISSQN (R$) = Valor do
        Serviço - Desconto Incondicionado - Ajustes (Deduções/Reduções)
        - Benefício Municipal vBC = vServ - descIncond - (vAjusteBCISSQN
        + vCalcAjusteBCISSQN) - (vRedBCBM ou VCalcBM)
    :ivar p_aliq_aplic: Alíquota aplicada sobre a base de cálculo para
        apuração do ISSQN.
    :ivar v_issqn: Valor do ISSQN (R$) = Valor da Base de Cálculo x
        Alíquota ISSQN = vBC x pAliqAplic
    :ivar v_total_ret: Valor total das retenções de tributos da NFS-e.
        Valor total de retenções (R$) = Σ(vRetCP + vRetIRRF+ vRetCSLL +
        ISSQN*)
    :ivar v_liq: Valor líquido da NFS-e. Valor líquido (R$) = Valor do
        serviço - Desconto condicionado - Desconto incondicionado -
        Valores retidos
    """

    class Meta:
        name = "TCValoresNFSe"

    v_calc_ajuste_bcissqn: Optional[str] = field(
        default=None,
        metadata={
            "name": "vCalcAjusteBCISSQN",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    tp_bm: Optional[Tbmissqn] = field(
        default=None,
        metadata={
            "name": "tpBM",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    v_calc_bm: Optional[str] = field(
        default=None,
        metadata={
            "name": "vCalcBM",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    v_bc: Optional[str] = field(
        default=None,
        metadata={
            "name": "vBC",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    p_aliq_aplic: Optional[str] = field(
        default=None,
        metadata={
            "name": "pAliqAplic",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|[0-9]{1}(\.[0-9]{2})?",
        },
    )
    v_issqn: Optional[str] = field(
        default=None,
        metadata={
            "name": "vISSQN",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    v_total_ret: Optional[str] = field(
        default=None,
        metadata={
            "name": "vTotalRet",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    v_liq: str = field(
        metadata={
            "name": "vLiq",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )


@dataclass(kw_only=True)
class TcatvEvento:
    """

    "

    :ivar x_nome: Descrição do evento Artístico, Cultural, Esportivo,
        etc
    :ivar dt_ini: Data de início da atividade de evento. Ano, Mês e Dia
        (AAAA-MM-DD)
    :ivar dt_fim: Data de fim da atividade de evento. Ano, Mês e Dia
        (AAAA-MM-DD)
    :ivar c_mun: Código do município da localidade do evento. (Tabela do
        IBGE)
    :ivar id_atv_evt: Identificação da Atividade de Evento (código
        identificador de evento determinado pela Administração
        Tributária Municipal)
    :ivar end: Grupo de informações relativas ao endereço da atividade,
        evento ou local do serviço prestado
    """

    class Meta:
        name = "TCAtvEvento"

    x_nome: str = field(
        metadata={
            "name": "xNome",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 255,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        }
    )
    dt_ini: str = field(
        metadata={
            "name": "dtIni",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"(((20(([02468][048])|([13579][26]))-02-29))|(20[0-9][0-9])-((((0[1-9])|(1[0-2]))-((0[1-9])|(1\d)|(2[0-8])))|((((0[13578])|(1[02]))-31)|(((0[1,3-9])|(1[0-2]))-(29|30)))))",
        }
    )
    dt_fim: str = field(
        metadata={
            "name": "dtFim",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"(((20(([02468][048])|([13579][26]))-02-29))|(20[0-9][0-9])-((((0[1-9])|(1[0-2]))-((0[1-9])|(1\d)|(2[0-8])))|((((0[13578])|(1[02]))-31)|(((0[1,3-9])|(1[0-2]))-(29|30)))))",
        }
    )
    c_mun: Optional[str] = field(
        default=None,
        metadata={
            "name": "cMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"[0-9]{7}",
        },
    )
    id_atv_evt: Optional[str] = field(
        default=None,
        metadata={
            "name": "idAtvEvt",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 30,
            "white_space": "preserve",
        },
    )
    end: Optional[TcenderecoSimples] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )


@dataclass(kw_only=True)
class Tcemitente:
    """

    "

    :ivar cnpj: Número do CNPJ do emitente da NFS-e.
    :ivar cpf: Número do CPF do emitente da NFS-e.
    :ivar im: Número da inscrição municipal
    :ivar x_nome: Nome / Razão Social do emitente.
    :ivar x_fant: Nome / Fantasia do emitente.
    :ivar ender_nac: Grupo de informações do endereço nacional do
        Emitente da NFS-e
    :ivar fone: Número do telefone do emitente. (Preencher com o Código
        DDD + número do telefone. Nas operações com exterior é permitido
        informar o código do país + código da localidade + número do
        telefone)
    :ivar email: E-mail do emitente.
    """

    class Meta:
        name = "TCEmitente"

    cnpj: Optional[str] = field(
        default=None,
        metadata={
            "name": "CNPJ",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_length": 14,
            "white_space": "preserve",
            "pattern": r"[0-9A-Z]{14}",
        },
    )
    cpf: Optional[str] = field(
        default=None,
        metadata={
            "name": "CPF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_length": 11,
            "white_space": "preserve",
            "pattern": r"[0-9]{11}",
        },
    )
    im: Optional[str] = field(
        default=None,
        metadata={
            "name": "IM",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 15,
            "white_space": "preserve",
        },
    )
    x_nome: str = field(
        metadata={
            "name": "xNome",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 300,
            "white_space": "preserve",
        }
    )
    x_fant: Optional[str] = field(
        default=None,
        metadata={
            "name": "xFant",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 150,
            "white_space": "preserve",
        },
    )
    ender_nac: TcenderecoEmitente = field(
        metadata={
            "name": "enderNac",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    fone: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"[0-9]{6,20}",
        },
    )
    email: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 80,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        },
    )


@dataclass(kw_only=True)
class TcinfoObra:
    """

    "

    :ivar insc_imob_fisc: Inscrição imobiliária fiscal (código fornecido
        pela Prefeitura Municipal para a identificação da obra ou para
        fins de recolhimento do IPTU)
    :ivar c_obra: Número de identificação da obra. Cadastro Nacional de
        Obras (CNO) ou Cadastro Específico do INSS (CEI).
    :ivar c_cib: Código do Cadastro Imobiliário Brasileiro - CIB.
    :ivar end: Grupo de informações do endereço da obra do serviço
        prestado
    """

    class Meta:
        name = "TCInfoObra"

    insc_imob_fisc: Optional[str] = field(
        default=None,
        metadata={
            "name": "inscImobFisc",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 30,
            "white_space": "preserve",
        },
    )
    c_obra: Optional[str] = field(
        default=None,
        metadata={
            "name": "cObra",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 30,
            "white_space": "preserve",
        },
    )
    c_cib: Optional[str] = field(
        default=None,
        metadata={
            "name": "cCIB",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "length": 8,
            "white_space": "preserve",
        },
    )
    end: Optional[TcenderObraEvento] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )


@dataclass(kw_only=True)
class TcinfoPessoa:
    """Informações das pessoas envolvidas na NFS-e.

    Pode ser o tomador, o intermediário ou o fornecedor
    (dedução/redução)
    "

    :ivar cnpj: Número do CNPJ
    :ivar cpf: Número do CPF
    :ivar nif: Número de Identificação Fiscal fornecido por órgão de
        administração tributária no exterior
    :ivar c_nao_nif: Motivo para não informação do NIF: 0 - Não
        informado na nota de origem; 1 - Dispensado do NIF; 2 - Não
        exigência do NIF;
    :ivar caepf: Número do Cadastro de Atividade Econômica da Pessoa
        Física (CAEPF)
    :ivar im: Número da inscrição municipal
    :ivar x_nome: Nome/Nome Empresarial
    :ivar end: Dados de endereço
    :ivar fone: Número do telefone do prestador: Preencher com o Código
        DDD + número do telefone. Nas operações com exterior é permitido
        informar o código do país + código da localidade + número do
        telefone)
    :ivar email: E-mail
    """

    class Meta:
        name = "TCInfoPessoa"

    cnpj: Optional[str] = field(
        default=None,
        metadata={
            "name": "CNPJ",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_length": 14,
            "white_space": "preserve",
            "pattern": r"[0-9A-Z]{14}",
        },
    )
    cpf: Optional[str] = field(
        default=None,
        metadata={
            "name": "CPF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_length": 11,
            "white_space": "preserve",
            "pattern": r"[0-9]{11}",
        },
    )
    nif: Optional[str] = field(
        default=None,
        metadata={
            "name": "NIF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 40,
            "white_space": "preserve",
        },
    )
    c_nao_nif: Optional[TscodNaoNif] = field(
        default=None,
        metadata={
            "name": "cNaoNIF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    caepf: Optional[str] = field(
        default=None,
        metadata={
            "name": "CAEPF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_length": 14,
            "white_space": "preserve",
            "pattern": r"[0-9]{14}",
        },
    )
    im: Optional[str] = field(
        default=None,
        metadata={
            "name": "IM",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 15,
            "white_space": "preserve",
        },
    )
    x_nome: Optional[str] = field(
        default=None,
        metadata={
            "name": "xNome",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 300,
            "white_space": "preserve",
        },
    )
    end: Optional[Tcendereco] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    fone: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"[0-9]{6,20}",
        },
    )
    email: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 80,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        },
    )


@dataclass(kw_only=True)
class TcinfoPrestador:
    """Informações do prestador da NFS-e.

    Difere das demais pessoas por causa das informações de regimes de
    tributação
    "

    :ivar cnpj: Número do CNPJ
    :ivar cpf: Número do CPF
    :ivar nif: Número de Identificação Fiscal fornecido por órgão de
        administração tributária no exterior
    :ivar c_nao_nif: Motivo para não informação do NIF: 0 - Não
        informado na nota de origem; 1 - Dispensado do NIF; 2 - Não
        exigência do NIF;
    :ivar caepf: Número do Cadastro de Atividade Econômica da Pessoa
        Física (CAEPF) do prestador do serviço.
    :ivar im: Número da inscrição municipal
    :ivar x_nome: Nome/Nome Empresarial do prestador
    :ivar end: Dados de endereço do prestador
    :ivar fone: Número do telefone do prestador: Preencher com o Código
        DDD + número do telefone. Nas operações com exterior é permitido
        informar o código do país + código da localidade + número do
        telefone)
    :ivar email: E-mail
    :ivar reg_trib: Grupo de informações relativas aos regimes de
        tributação do prestador de serviços
    """

    class Meta:
        name = "TCInfoPrestador"

    cnpj: Optional[str] = field(
        default=None,
        metadata={
            "name": "CNPJ",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_length": 14,
            "white_space": "preserve",
            "pattern": r"[0-9A-Z]{14}",
        },
    )
    cpf: Optional[str] = field(
        default=None,
        metadata={
            "name": "CPF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_length": 11,
            "white_space": "preserve",
            "pattern": r"[0-9]{11}",
        },
    )
    nif: Optional[str] = field(
        default=None,
        metadata={
            "name": "NIF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 40,
            "white_space": "preserve",
        },
    )
    c_nao_nif: Optional[TscodNaoNif] = field(
        default=None,
        metadata={
            "name": "cNaoNIF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    caepf: Optional[str] = field(
        default=None,
        metadata={
            "name": "CAEPF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_length": 14,
            "white_space": "preserve",
            "pattern": r"[0-9]{14}",
        },
    )
    im: Optional[str] = field(
        default=None,
        metadata={
            "name": "IM",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 15,
            "white_space": "preserve",
        },
    )
    x_nome: Optional[str] = field(
        default=None,
        metadata={
            "name": "xNome",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 300,
            "white_space": "preserve",
        },
    )
    end: Optional[Tcendereco] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    fone: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"[0-9]{6,20}",
        },
    )
    email: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 80,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        },
    )
    reg_trib: TcregTrib = field(
        metadata={
            "name": "regTrib",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )


@dataclass(kw_only=True)
class TcrtccobrancaCondominio:
    """

    "

    :ivar tp_cobranca: Tipo da cobrança: 01 - Condomínio Ordinário; 02 -
        Condomínio Privativo; 03 - Fundo De Promoção E Propaganda (FPP);
        04 - Impostos e Taxas; 05 - Fundo de Reserva; 99 - Outra
        Cobrança;
    :ivar x_tp_cobranca: Descrição do tipo da cobrança. Somente deve ser
        informado quando tpCobranca = 99 (Outra Cobrança).
    :ivar v_cobranca: Valor da cobrança em R$. O somatório dos valores
        informados em vCobranca resultará no valor da operação (vServ).
        vCobranca = ∑ vDetCobranca (quando informado)
    :ivar g_det_cobranca: Grupo de informações relativas ao detalhamento
        das cobranças.
    """

    class Meta:
        name = "TCRTCCobrancaCondominio"

    tp_cobranca: TsrtctpCobranca = field(
        metadata={
            "name": "tpCobranca",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    x_tp_cobranca: Optional[str] = field(
        default=None,
        metadata={
            "name": "xTpCobranca",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 150,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        },
    )
    v_cobranca: str = field(
        metadata={
            "name": "vCobranca",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )
    g_det_cobranca: List[TcrtcdetCobrancaCondominio] = field(
        default_factory=list,
        metadata={
            "name": "gDetCobranca",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_occurs": 20,
        },
    )


@dataclass(kw_only=True)
class TcrtcinfoDest:
    """

    "

    :ivar cnpj: Código da inscrição no Cadastro Nacional de Pessoa
        Jurídica (CNPJ) do destinatário de serviço
    :ivar cpf: Número da inscrição no Cadastro Nacional de Pessoa Física
        (CPF) do destinatário do serviço
    :ivar nif: Número de identificação fiscal fornecido por órgão de
        administração tributária no exterior
    :ivar c_nao_nif: Motivo para não informação do NIF: 0 - Não
        informado na nota de origem; 1 - Dispensado do NIF; 2 - Não
        exigência do NIF;
    :ivar x_nome: Nome / Nome Empresarial do destinatário
    :ivar end: Grupo de informações do endereço do destinatário do
        serviço.
    :ivar fone: Número do telefone do destinatário. (Preencher com o
        Código DDD + número do telefone. Nas operações com exterior é
        permitido informar o código do país + código da localidade +
        número do telefone)
    :ivar email: E-mail do destinatário.
    """

    class Meta:
        name = "TCRTCInfoDest"

    cnpj: Optional[str] = field(
        default=None,
        metadata={
            "name": "CNPJ",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_length": 14,
            "white_space": "preserve",
            "pattern": r"[0-9A-Z]{14}",
        },
    )
    cpf: Optional[str] = field(
        default=None,
        metadata={
            "name": "CPF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_length": 11,
            "white_space": "preserve",
            "pattern": r"[0-9]{11}",
        },
    )
    nif: Optional[str] = field(
        default=None,
        metadata={
            "name": "NIF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 40,
            "white_space": "preserve",
        },
    )
    c_nao_nif: Optional[TscodNaoNif] = field(
        default=None,
        metadata={
            "name": "cNaoNIF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    x_nome: str = field(
        metadata={
            "name": "xNome",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 150,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        }
    )
    end: Optional[Tcendereco] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    fone: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"[0-9]{6,20}",
        },
    )
    email: Optional[str] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 80,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        },
    )


@dataclass(kw_only=True)
class TcrtcinfoTribIbscbs:
    """

    "

    :ivar cst: Código de Situação Tributária do IBS e da CBS
    :ivar c_class_trib: Código de Classificação Tributária do IBS e da
        CBS
    :ivar g_ibscbs: Grupo de informações relacionadas ao IBS e à CBS
    """

    class Meta:
        name = "TCRTCInfoTribIBSCBS"

    cst: str = field(
        metadata={
            "name": "CST",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"[0-9]{3}",
        }
    )
    c_class_trib: str = field(
        metadata={
            "name": "cClassTrib",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"[0-9]{6}",
        }
    )
    g_ibscbs: Optional[TcrtcinfoTributosSitClas] = field(
        default=None,
        metadata={
            "name": "gIBSCBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )


@dataclass(kw_only=True)
class TcrtctotalCibs:
    """

    "

    :ivar v_tot_nf: Valor Total da NF considerando os impostos por fora:
        IBS e CBS O IBS e a CBS são por fora, por isso seus valores
        devem ser adicionados ao valor total da NF vTotNF = vLiq (em
        2026) vTotNF = vLiq + vCBS + vIBSTot (a partir de 2027)
    :ivar g_ibs: Grupo de valores referentes ao IBS
    :ivar g_cbs: Grupo de valores referentes à CBS
    :ivar g_trib_regular: Grupo de informações de tributação regular
    :ivar g_trib_compra_gov: Grupo de informações da composição do valor
        do IBS e da CBS em compras governamentais
    """

    class Meta:
        name = "TCRTCTotalCIBS"

    v_tot_nf: str = field(
        metadata={
            "name": "vTotNF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )
    g_ibs: Optional[TcrtctotalIbs] = field(
        default=None,
        metadata={
            "name": "gIBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    g_cbs: Optional[TcrtctotalCbs] = field(
        default=None,
        metadata={
            "name": "gCBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    g_trib_regular: Optional[TcrtctotalTribRegular] = field(
        default=None,
        metadata={
            "name": "gTribRegular",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    g_trib_compra_gov: Optional[TcrtctotalTribCompraGov] = field(
        default=None,
        metadata={
            "name": "gTribCompraGov",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )


@dataclass(kw_only=True)
class TcrtcunidadesImobiliarias:
    """

    "

    :ivar insc_imob_fisc: Inscrição imobiliária fiscal (código fornecido
        pela Prefeitura Municipal para a identificação da obra ou para
        fins de recolhimento do IPTU)
    :ivar c_cib: Código do Cadastro Imobiliário Brasileiro - CIB
    :ivar end: Grupo de informações do endereço do imóvel.
    :ivar g_ajuste_bcloc_imoveis: Grupo de informações relativas a
        valores de ajuste (dedução/redução) da Base de Cálculo do IBS e
        da CBS referentes às operações de locação, cessão onerosa ou
        arrendamento de bens imóveis
    """

    class Meta:
        name = "TCRTCUnidadesImobiliarias"

    insc_imob_fisc: Optional[str] = field(
        default=None,
        metadata={
            "name": "inscImobFisc",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 30,
            "white_space": "preserve",
        },
    )
    c_cib: Optional[str] = field(
        default=None,
        metadata={
            "name": "cCIB",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "length": 8,
            "white_space": "preserve",
        },
    )
    end: Optional[TcenderImovel] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    g_ajuste_bcloc_imoveis: List[TcrtcvaloresBcimoveis] = field(
        default_factory=list,
        metadata={
            "name": "gAjusteBCLocImoveis",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_occurs": 10,
        },
    )


@dataclass(kw_only=True)
class TctribFederal:
    """

    "

    :ivar piscofins: Grupo de informações dos tributos PIS/COFINS
    :ivar v_ret_cp: Valor monetário do CP(R$).
    :ivar v_ret_irrf: Valor monetário do IRRF (R$).
    :ivar v_ret_csll: Valor monetário do CSLL (R$).
    """

    class Meta:
        name = "TCTribFederal"

    piscofins: Optional[TctribOutrosPisCofins] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    v_ret_cp: Optional[str] = field(
        default=None,
        metadata={
            "name": "vRetCP",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    v_ret_irrf: Optional[str] = field(
        default=None,
        metadata={
            "name": "vRetIRRF",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    v_ret_csll: Optional[str] = field(
        default=None,
        metadata={
            "name": "vRetCSLL",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )


@dataclass(kw_only=True)
class TctribMunicipal:
    """

    "

    :ivar trib_issqn: Tributação do ISSQN sobre o serviço prestado: 1 -
        Operação tributável; 2 - Imunidade; 3 - Exportação de serviço; 4
        - Não Incidência;
    :ivar c_pais_result: Código do país onde se verficou o resultado da
        prestação do serviço para o caso de Exportação de
        Serviço.(Tabela de Países ISO)
    :ivar tp_imunidade: Identificação da Imunidade do ISSQN – somente
        para o caso de Imunidade. Tipos de Imunidades: 0 - Imunidade
        (tipo não informado na nota de origem); 1 - Patrimônio, renda ou
        serviços, uns dos outros (CF88, Art 150, VI, a); 2 - Templos de
        qualquer culto (CF88, Art 150, VI, b); 3 - Patrimônio, renda ou
        serviços dos partidos políticos, inclusive suas fundações, das
        entidades sindicais dos trabalhadores, das instituições de
        educação e de assistência social, sem fins lucrativos, atendidos
        os requisitos da lei (CF88, Art 150, VI, c); 4 - Livros,
        jornais, periódicos e o papel destinado a sua impressão (CF88,
        Art 150, VI, d); 5 - Fonogramas e videofonogramas musicais
        produzidos no Brasil contendo obras musicais ou literomusicais
        de autores brasileiros e/ou obras em geral interpretadas por
        artistas brasileiros bem como os suportes materiais ou arquivos
        digitais que os contenham, salvo na etapa de replicação
        industrial de mídias ópticas de leitura a laser.   (CF88, Art
        150, VI, e);
    :ivar exig_susp: Informações para a suspensão da Exigibilidade do
        ISSQN
    :ivar bm: Tributação do ISSQN sobre o serviço prestado: 1 - Operação
        tributável; 2 - Exportação de serviço; 3 - Não Incidência; 4 -
        Imunidade;
    :ivar tp_ret_issqn: Tipo de retencao do ISSQN: 1 - Não Retido; 2 -
        Retido pelo Tomador; 3 - Retido pelo Intermediario;
    :ivar p_aliq: Valor da alíquota (%) do serviço prestado relativo ao
        município sujeito ativo (município de incidência) do ISSQN. Se o
        município de incidência pertence ao Sistema Nacional NFS-e a
        alíquota estará parametrizada e, portanto, será fornecida pelo
        sistema. Se o município de incidência não pertence ao Sistema
        Nacional NFS-e a alíquota não estará parametrizada e, por isso,
        deverá ser fornecida pelo emitente.
    """

    class Meta:
        name = "TCTribMunicipal"

    trib_issqn: TstribIssqn = field(
        metadata={
            "name": "tribISSQN",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    c_pais_result: Optional[str] = field(
        default=None,
        metadata={
            "name": "cPaisResult",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"[A-Z]{2}",
        },
    )
    tp_imunidade: Optional[TstipoImunidadeIssqn] = field(
        default=None,
        metadata={
            "name": "tpImunidade",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    exig_susp: Optional[TcexigSuspensa] = field(
        default=None,
        metadata={
            "name": "exigSusp",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    bm: Optional[TcbeneficioMunicipal] = field(
        default=None,
        metadata={
            "name": "BM",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    tp_ret_issqn: TstipoRetIssqn = field(
        metadata={
            "name": "tpRetISSQN",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    p_aliq: Optional[str] = field(
        default=None,
        metadata={
            "name": "pAliq",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|[0-9]{1}(\.[0-9]{2})?",
        },
    )


@dataclass(kw_only=True)
class TcdocAjusteBc:
    """

    "

    :ivar tp_ajuste_bc: Tipo de Ajuste
    :ivar x_tp_ajuste_bc: Descrição do ajuste quando o tipo informado
        exige detalhamento
    :ivar v_tot_doc: Valor monetário total do documento informado (R$)
    :ivar v_ajuste_aplic: Valor monetário efetivamente utilizado para
        ajuste de base(s) de cálculo do valor do serviço da NFS-e que
        está sendo emitida (R$)
    :ivar dt_emi_doc: Data da emissão do documento dedutível. Ano, mês e
        dia (AAAA-MM-DD)
    :ivar dt_comp_doc: Data da competência do documento dedutível. Ano,
        mês e dia (AAAA-MM-DD)
    :ivar d_fe_nacional: Grupo de informações de documentos fiscais
        eletrônicos que se encontram no repositório nacional
    :ivar doc_fiscal_outro: Grupo de informações de documento fiscais,
        eletrônicos ou não, que não se encontram no repositório nacional
    :ivar doc_outro: Grupo de informações de documento não fiscal
    :ivar fornec: Grupo de informações do fornecedor do serviço prestado
    """

    class Meta:
        name = "TCDocAjusteBC"

    tp_ajuste_bc: TsrtctpAjusteBc = field(
        metadata={
            "name": "tpAjusteBC",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    x_tp_ajuste_bc: Optional[str] = field(
        default=None,
        metadata={
            "name": "xTpAjusteBC",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 150,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        },
    )
    v_tot_doc: str = field(
        metadata={
            "name": "vTotDoc",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )
    v_ajuste_aplic: str = field(
        metadata={
            "name": "vAjusteAplic",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        }
    )
    dt_emi_doc: Optional[str] = field(
        default=None,
        metadata={
            "name": "dtEmiDoc",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"(((20(([02468][048])|([13579][26]))-02-29))|(20[0-9][0-9])-((((0[1-9])|(1[0-2]))-((0[1-9])|(1\d)|(2[0-8])))|((((0[13578])|(1[02]))-31)|(((0[1,3-9])|(1[0-2]))-(29|30)))))",
        },
    )
    dt_comp_doc: Optional[str] = field(
        default=None,
        metadata={
            "name": "dtCompDoc",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"(((20(([02468][048])|([13579][26]))-02-29))|(20[0-9][0-9])-((((0[1-9])|(1[0-2]))-((0[1-9])|(1\d)|(2[0-8])))|((((0[13578])|(1[02]))-31)|(((0[1,3-9])|(1[0-2]))-(29|30)))))",
        },
    )
    d_fe_nacional: Optional[TcrtclistaDocDfe] = field(
        default=None,
        metadata={
            "name": "dFeNacional",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    doc_fiscal_outro: Optional[TcrtclistaDocFiscalOutro] = field(
        default=None,
        metadata={
            "name": "docFiscalOutro",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    doc_outro: Optional[TcrtclistaDocOutro] = field(
        default=None,
        metadata={
            "name": "docOutro",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    fornec: Optional[TcinfoPessoa] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )


@dataclass(kw_only=True)
class TcinfoTributacao:
    """

    "

    :ivar trib_mun: Grupo de informações relacionados ao Imposto Sobre
        Serviços de Qualquer Natureza - ISSQN
    :ivar trib_fed: Grupo de informações de outros tributos relacionados
        ao serviço prestado
    :ivar tot_trib: Grupo de informações para totais aproximados dos
        tributos relacionados ao serviço prestado
    """

    class Meta:
        name = "TCInfoTributacao"

    trib_mun: TctribMunicipal = field(
        metadata={
            "name": "tribMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    trib_fed: Optional[TctribFederal] = field(
        default=None,
        metadata={
            "name": "tribFed",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    tot_trib: TctribTotal = field(
        metadata={
            "name": "totTrib",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )


@dataclass(kw_only=True)
class Tcrtcibscbs:
    """

    "

    :ivar c_localidade_incid: Código IBGE da localidade de incidência do
        IBS/CBS (local da operação)
    :ivar x_localidade_incid: Nome da localidade de incidência do
        IBS/CBS
    :ivar p_redutor: Percentual de redução de aliquota em compra
        governamental
    :ivar valores: Grupo de valores brutos referentes ao IBS/CBS
    :ivar tot_cibs: Grupo de Totalizadores
    """

    class Meta:
        name = "TCRTCIBSCBS"

    c_localidade_incid: Optional[str] = field(
        default=None,
        metadata={
            "name": "cLocalidadeIncid",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"[0-9]{7}",
        },
    )
    x_localidade_incid: Optional[str] = field(
        default=None,
        metadata={
            "name": "xLocalidadeIncid",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 600,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        },
    )
    p_redutor: Optional[str] = field(
        default=None,
        metadata={
            "name": "pRedutor",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,1}(\.[0-9]{2})?",
        },
    )
    valores: Optional[TcrtcvaloresIbscbs] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    tot_cibs: TcrtctotalCibs = field(
        metadata={
            "name": "totCIBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )


@dataclass(kw_only=True)
class TcrtcinfoCondominios:
    """

    "

    :ivar d_venc_orig: Data de vencimento original Ano, Mês e Dia (AAAA-
        MM-DD) (Informar a data de vencimento original das taxas e
        demais valores condominiais cobrados do condômino)
    :ivar g_cobranca: Grupo de informações das cobranças das taxas e
        demais valores condominiais cobrados do condômino.
    :ivar g_desconto: Grupo de informações dos descontos concedidos nas
        taxas e demais valores condominiais cobrados do condômino.
    """

    class Meta:
        name = "TCRTCInfoCondominios"

    d_venc_orig: str = field(
        metadata={
            "name": "dVencOrig",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"(((20(([02468][048])|([13579][26]))-02-29))|(20[0-9][0-9])-((((0[1-9])|(1[0-2]))-((0[1-9])|(1\d)|(2[0-8])))|((((0[13578])|(1[02]))-31)|(((0[1,3-9])|(1[0-2]))-(29|30)))))",
        }
    )
    g_cobranca: List[TcrtccobrancaCondominio] = field(
        default_factory=list,
        metadata={
            "name": "gCobranca",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_occurs": 1,
            "max_occurs": 20,
        },
    )
    g_desconto: List[TcrtcdescontoCondominio] = field(
        default_factory=list,
        metadata={
            "name": "gDesconto",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_occurs": 10,
        },
    )


@dataclass(kw_only=True)
class TcrtcinfoImovel:
    """

    "

    :ivar c_mun: Código do município do endereço do imóvel (Tabela do
        IBGE)
    :ivar g_locacao: Grupo de informações relativas às operações de
        locação, cessão onerosa ou arrendamento de bens imóveis
    :ivar g_unid_imob: Grupo de informações relativas às unidades
        imobiliárias objeto da operação
    """

    class Meta:
        name = "TCRTCInfoImovel"

    c_mun: str = field(
        metadata={
            "name": "cMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"[0-9]{7}",
        }
    )
    g_locacao: Optional[TcrtclocacaoImovel] = field(
        default=None,
        metadata={
            "name": "gLocacao",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    g_unid_imob: List[TcrtcunidadesImobiliarias] = field(
        default_factory=list,
        metadata={
            "name": "gUnidImob",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_occurs": 99,
        },
    )


@dataclass(kw_only=True)
class TcrtcinfoValoresIbscbs:
    """

    "

    :ivar trib: Grupo de informações de tributação do IBS e da CBS
    """

    class Meta:
        name = "TCRTCInfoValoresIBSCBS"

    trib: TcrtcinfoTribIbscbs = field(
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )


@dataclass(kw_only=True)
class Tcserv:
    """

    "

    :ivar loc_prest: Grupo de informações relativas ao local da
        prestação do serviço
    :ivar c_serv: Grupo de informações relativas ao código do serviço
        prestado
    :ivar com_ext: Grupo de informações relativas à
        exportação/importação de serviço prestado
    :ivar obra: Grupo de informações do DPS relativas à serviço de obra
    :ivar atv_evento: Grupo de informações do DPS relativas à Evento
    :ivar info_compl: Grupo de informações complementares disponível
        para todos os serviços prestados
    """

    class Meta:
        name = "TCServ"

    loc_prest: TclocPrest = field(
        metadata={
            "name": "locPrest",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    c_serv: Tccserv = field(
        metadata={
            "name": "cServ",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    com_ext: Optional[TccomExterior] = field(
        default=None,
        metadata={
            "name": "comExt",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    obra: Optional[TcinfoObra] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    atv_evento: Optional[TcatvEvento] = field(
        default=None,
        metadata={
            "name": "atvEvento",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    info_compl: Optional[TcinfoCompl] = field(
        default=None,
        metadata={
            "name": "infoCompl",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )


@dataclass(kw_only=True)
class TclistaDocAjusteBc:
    """

    "

    :ivar doc_ajuste_bc: Grupo de informações de documento utilizado
        para ajuste dos valores de base de cálculo (ISSQN e/ou IBS/CBS)
    """

    class Meta:
        name = "TCListaDocAjusteBC"

    doc_ajuste_bc: List[TcdocAjusteBc] = field(
        default_factory=list,
        metadata={
            "name": "docAjusteBC",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_occurs": 1,
            "max_occurs": 1000,
        },
    )


@dataclass(kw_only=True)
class TcrtcinfoIbscbs:
    """

    "

    :ivar ind_final: Indica operação de uso ou consumo pessoal (art. 57)
    :ivar c_ind_op: Código indicador da operação de fornecimento,
        conforme tabela "código indicador de operação"
    :ivar tp_oper: Tipo de Operação com Entes Governamentais ou outros
        serviços sobre bens imóveis
    :ivar g_ref_nfse: Grupo de NFS-e referenciadas
    :ivar tp_ente_gov: Tipo de ente governamental
    :ivar imovel: Grupo de informações de operações relacionadas a bens
        imóveis, exceto obras
    :ivar bens_moveis: Grupo de informações relativas aos bens móveis
        objetos de locação
    :ivar condominios: Grupo de informações relativas às operações de
        condomínios. Grupo só é admitido quando se tratar de atividades
        de condomínio - subitem 99.05 do cTribNac.
    :ivar valores: Grupo de informações relativas aos valores do serviço
        prestado para IBS e CBS
    """

    class Meta:
        name = "TCRTCInfoIBSCBS"

    ind_final: Optional[TsrtcindFinal] = field(
        default=None,
        metadata={
            "name": "indFinal",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    c_ind_op: Optional[str] = field(
        default=None,
        metadata={
            "name": "cIndOp",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"[0-9]{6}",
        },
    )
    tp_oper: Optional[TsrtctpOper] = field(
        default=None,
        metadata={
            "name": "tpOper",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    g_ref_nfse: Optional[TcinfoRefNfse] = field(
        default=None,
        metadata={
            "name": "gRefNFSe",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    tp_ente_gov: Optional[TsrtctpEnteGov] = field(
        default=None,
        metadata={
            "name": "tpEnteGov",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    imovel: Optional[TcrtcinfoImovel] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    bens_moveis: List[TcrtcinfoBensMoveis] = field(
        default_factory=list,
        metadata={
            "name": "bensMoveis",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_occurs": 1000,
        },
    )
    condominios: Optional[TcrtcinfoCondominios] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    valores: TcrtcinfoValoresIbscbs = field(
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )


@dataclass(kw_only=True)
class TcinfoAjusteBc:
    """

    "

    :ivar p_ajuste_bcissqn: Valor percentual padrão para ajuste dos
        valores de base de cálculo do ISSQN
    :ivar v_ajuste_bcissqn: Valor monetário padrão para ajuste dos
        valores de base de cálculo do ISSQN
    :ivar documentos: Grupo de informações de documento utilizado para
        ajuste dos valores de base de cálculo (ISSQN e/ou IBS/CBS)
    :ivar v_ajuste_bcibscbscom_ext: Valor monetário padrão para ajuste
        dos valores de base de cálculo do IBS/CBS nos casos de Comércio
        Exterior.
    """

    class Meta:
        name = "TCInfoAjusteBC"

    p_ajuste_bcissqn: Optional[str] = field(
        default=None,
        metadata={
            "name": "pAjusteBCISSQN",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,2}(\.[0-9]{2})?",
        },
    )
    v_ajuste_bcissqn: Optional[str] = field(
        default=None,
        metadata={
            "name": "vAjusteBCISSQN",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?",
        },
    )
    documentos: Optional[TclistaDocAjusteBc] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    v_ajuste_bcibscbscom_ext: Optional[str] = field(
        default=None,
        metadata={
            "name": "vAjusteBCIBSCBSComExt",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"-?(0|0\.[0-9]{2}|[1-9]{1}[0-9]{0,14}(\.[0-9]{2})?)",
        },
    )


@dataclass(kw_only=True)
class TcinfoValores:
    """

    "

    :ivar v_serv_prest: Grupo de informações relativas aos valores do
        serviço prestado
    :ivar v_desc_cond_incond: Grupo de informações relativas aos
        descontos condicionados e incondicionados
    :ivar v_ajuste_bc: Grupo de informações relativas ao valores para
        ajuste dos valores de base de cálculo
    :ivar trib: Grupo de informações relacionados aos tributos
        relacionados ao serviço prestado
    """

    class Meta:
        name = "TCInfoValores"

    v_serv_prest: TcvservPrest = field(
        metadata={
            "name": "vServPrest",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    v_desc_cond_incond: Optional[TcvdescCondIncond] = field(
        default=None,
        metadata={
            "name": "vDescCondIncond",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    v_ajuste_bc: Optional[TcinfoAjusteBc] = field(
        default=None,
        metadata={
            "name": "vAjusteBC",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    trib: Optional[TcinfoTributacao] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )


@dataclass(kw_only=True)
class TcinfDps:
    """

    "

    :ivar tp_amb: Identificação do Ambiente: 1 - Produção; 2 -
        Homologação
    :ivar dh_emi: Data e hora da emissão do DPS. Data e hora no formato
        UTC (Universal Coordinated Time): AAAA-MM-DDThh:mm:ssTZD
    :ivar ver_aplic: Versão do aplicativo que gerou o DPS
    :ivar serie: Número do equipamento emissor do DPS ou série do DPS
    :ivar n_dps: Número do DPS
    :ivar d_compet: Data em que se iniciou a prestação do serviço: Dia,
        mês e ano (AAAAMMDD)
    :ivar tp_emit: Emitente da DPS: 1 - Prestador; 2 - Tomador; 3 -
        Intermediário
    :ivar c_motivo_emis_ti: Motivo da Emissão da DPS pelo
        Tomador/Intermediário: 1 - Importação de Serviço; 2 -
        Tomador/Intermediário obrigado a emitir NFS-e por legislação
        municipal; 3 - Tomador/Intermediário emitindo NFS-e por recusa
        de emissão pelo prestador; 4 - Tomador/Intermediário emitindo
        por rejeitar a NFS-e emitida pelo prestador;
    :ivar fin_nfse: Indicador da finalidade da emissão de NFS-e
    :ivar ch_nfse_rej: Chave de Acesso da NFS-e rejeitada pelo
        Tomador/Intermediário.
    :ivar c_loc_emi: O código de município utilizado pelo Sistema
        Nacional NFS-e é o código definido para cada município
        pertencente ao ""Anexo V – Tabela de Código de Municípios do
        IBGE"", que consta ao final do Manual de Orientação ao
        Contribuinte do ISSQN para a Sefin Nacional NFS-e. O município
        emissor da NFS-e é aquele município em que o emitente da DPS
        está cadastrado e autorizado a "emitir uma NFS-e", ou seja,
        emitir uma DPS para que o sistema nacional valide as informações
        nela prestadas e gere a NFS-e correspondente para o emitente.
        Para que o sistema nacional emita a NFS-e o município emissor
        deve ser conveniado e estar ativo no sistema nacional. Além
        disso o convênio do município deve permitir que os contribuintes
        do município utilize os emissores públicos do Sistema Nacional
        NFS-e
    :ivar subst: Dados da NFS-e a ser substituída
    :ivar prest: Grupo de informações do DPS relativas ao Prestador de
        Serviços
    :ivar toma: Grupo de informações do DPS relativas ao Tomador de
        Serviços
    :ivar ind_dest: A respeito do Destinatário dos serviços
    :ivar dest: Grupo de informações relativas ao Destinatário
    :ivar interm: Grupo de informações do DPS relativas ao Intermediário
        de Serviços
    :ivar serv: Grupo de informações do DPS relativas ao Serviço
        Prestado
    :ivar valores: Grupo de informações relativas à valores do serviço
        prestado
    :ivar ibscbs: Grupo de informações declaradas pelo emitente
        referentes ao IBS e à CBS
    :ivar id:
    """

    class Meta:
        name = "TCInfDPS"

    tp_amb: TstipoAmbiente = field(
        metadata={
            "name": "tpAmb",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    dh_emi: str = field(
        metadata={
            "name": "dhEmi",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"(((20(([02468][048])|([13579][26]))-02-29))|(20[0-9][0-9])-((((0[1-9])|(1[0-2]))-((0[1-9])|(1\d)|(2[0-8])))|((((0[13578])|(1[02]))-31)|(((0[13-9])|(1[0-2]))-(29|30)))))T(20|21|22|23|[0-1]\d):[0-5]\d:[0-5]\d([-+](0[0-9]|10|11):00|([\+](12):00))",
        }
    )
    ver_aplic: str = field(
        metadata={
            "name": "verAplic",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 20,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        }
    )
    serie: str = field(
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "max_length": 5,
            "white_space": "preserve",
            "pattern": r"[0-9]{1,4}|[0-8][0-9]{4}",
        }
    )
    n_dps: str = field(
        metadata={
            "name": "nDPS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "max_length": 15,
            "white_space": "preserve",
            "pattern": r"[1-9]{1}[0-9]{0,14}",
        }
    )
    d_compet: str = field(
        metadata={
            "name": "dCompet",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"(((20(([02468][048])|([13579][26]))-02-29))|(20[0-9][0-9])-((((0[1-9])|(1[0-2]))-((0[1-9])|(1\d)|(2[0-8])))|((((0[13578])|(1[02]))-31)|(((0[1,3-9])|(1[0-2]))-(29|30)))))",
        }
    )
    tp_emit: TsemitenteDps = field(
        metadata={
            "name": "tpEmit",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    c_motivo_emis_ti: Optional[TsmotivoEmisTi] = field(
        default=None,
        metadata={
            "name": "cMotivoEmisTI",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    fin_nfse: TsrtcfinNfse = field(
        metadata={
            "name": "finNFSe",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    ch_nfse_rej: Optional[str] = field(
        default=None,
        metadata={
            "name": "chNFSeRej",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "max_length": 50,
            "white_space": "preserve",
            "pattern": r"[0-9]{9}[0-9A-Z]{14}[0-9]{22}[0-9A-Z]{4}[0-9]",
        },
    )
    c_loc_emi: str = field(
        metadata={
            "name": "cLocEmi",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"[0-9]{7}",
        }
    )
    subst: Optional[Tcsubstituicao] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    prest: TcinfoPrestador = field(
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    toma: Optional[TcinfoPessoa] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    ind_dest: TsrtcindDest = field(
        metadata={
            "name": "indDest",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    dest: Optional[TcrtcinfoDest] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    interm: Optional[TcinfoPessoa] = field(
        default=None,
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    serv: Tcserv = field(
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    valores: TcinfoValores = field(
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    ibscbs: Optional[TcrtcinfoIbscbs] = field(
        default=None,
        metadata={
            "name": "IBSCBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    id: str = field(
        metadata={
            "name": "Id",
            "type": "Attribute",
            "required": True,
            "max_length": 45,
            "white_space": "preserve",
            "pattern": r"DPS[0-9]{7}(1[0-9]{14}|2[0-9A-Z]{14})[0-9]{20}",
        }
    )


@dataclass(kw_only=True)
class Tcdps:
    class Meta:
        name = "TCDPS"

    inf_dps: TcinfDps = field(
        metadata={
            "name": "infDPS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    signature: Optional[Signature] = field(
        default=None,
        metadata={
            "name": "Signature",
            "type": "Element",
            "namespace": "http://www.w3.org/2000/09/xmldsig#",
        },
    )
    versao: str = field(
        metadata={
            "type": "Attribute",
            "required": True,
            "max_length": 4,
            "white_space": "preserve",
            "pattern": r"1\.02",
        }
    )


@dataclass(kw_only=True)
class TcinfNfse:
    """

    "

    :ivar x_loc_emi: Descrição do código do IBGE do município emissor da
        NFS-e.
    :ivar x_loc_prestacao: Descrição do local da prestação do serviço.
    :ivar n_nfse: Número sequencial por tipo de emitente da NFS-e. A
        Sefin Nacional NFS-e irá gerar o número da NFS-e de forma
        sequencial por emitente. Por se tratar de um ambiente altamente
        transacional, a Sefin Nacional NFS-e não irá reutilizar números
        inutilizados durante a geração da NFS-e.
    :ivar c_loc_incid: O código de município utilizado pelo Sistema
        Nacional NFS-e é o código definido para cada município
        pertencente ao ""Anexo V – Tabela de Código de Municípios do
        IBGE"", que consta ao final do Manual de Orientação ao
        Contribuinte do ISSQN para a Sefin Nacional NFS-e. O município
        de incidência do ISSQN é determinado automaticamente pelo
        sistema, conforme regras do aspecto espacial da lei complementar
        federal (LC 116/03) que são válidas para todos  os municípios.
        http://www.planalto.gov.br/ccivil_03/Leis/LCP/Lcp116.htm
    :ivar x_loc_incid: A descrição do código de município utilizado pelo
        Sistema Nacional NFS-e é o nome de cada município pertencente ao
        "Anexo V – Tabela de Código de Municípios do IBGE", que consta
        ao final do Manual de Orientação ao Contribuinte do ISSQN para a
        Sefin Nacional NFS-e.
    :ivar x_trib_nac: Descrição do código de tributação nacional do
        ISSQN.
    :ivar x_trib_mun: Descrição do código de tributação municipal do
        ISSQN.
    :ivar x_nbs: Descrição do código da NBS.
    :ivar ver_aplic: Versão do aplicativo que gerou a NFS-e
    :ivar amb_ger: Ambiente gerador da NFS-e
    :ivar ver_calc_ibscbs: Versão da Calculadora de Tributos (IBS/CBS)
        que gerou a NFS-e.
    :ivar tp_emis: Processo de Emissão da DPS: 1 - Emissão com
        aplicativo do contribuinte (via Web Service); 2 - Emissão com
        aplicativo disponibilizado pelo fisco (Web); 3 - Emissão com
        aplicativo disponibilizado pelo fisco (App);
    :ivar proc_emi: Processo de Emissão da DPS: 1 - Emissão com
        aplicativo do contribuinte (via Web Service); 2 - Emissão com
        aplicativo disponibilizado pelo fisco (Web); 3 - Emissão com
        aplicativo disponibilizado pelo fisco (App);
    :ivar c_stat: Código do Status da mensagem
    :ivar dh_proc: Data/Hora da validação da DPS e geração da NFS-e.
        Data e hora no formato UTC (Universal Coordinated Time):AAAA-MM-
        DDThh:mm:ssTZD
    :ivar n_dfse: Número sequencial do documento gerado por ambiente
        gerador de DFSe do múnicípio.
    :ivar emit: Grupo de informações da DPS relativas ao emitente da
        NFS-e
    :ivar emit_repres: Grupo de informações do representante do
        emitente.
    :ivar valores: Grupo de valores referentes ao Serviço Prestado
    :ivar x_out_inf: Uso da Administração Tributária Municipal.
    :ivar ibscbs: Grupo de informações geradas pelo sistema referentes
        ao IBS e à CBS
    :ivar dps: Grupo de informações da DPS relativas ao serviço prestado
    :ivar id:
    """

    class Meta:
        name = "TCInfNFSe"

    x_loc_emi: str = field(
        metadata={
            "name": "xLocEmi",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 150,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        }
    )
    x_loc_prestacao: str = field(
        metadata={
            "name": "xLocPrestacao",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 150,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        }
    )
    n_nfse: str = field(
        metadata={
            "name": "nNFSe",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "max_length": 13,
            "white_space": "preserve",
            "pattern": r"[1-9]{1}[0-9]{0,12}",
        }
    )
    c_loc_incid: Optional[str] = field(
        default=None,
        metadata={
            "name": "cLocIncid",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "white_space": "preserve",
            "pattern": r"[0-9]{7}",
        },
    )
    x_loc_incid: Optional[str] = field(
        default=None,
        metadata={
            "name": "xLocIncid",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 150,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        },
    )
    x_trib_nac: str = field(
        metadata={
            "name": "xTribNac",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 600,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        }
    )
    x_trib_mun: Optional[str] = field(
        default=None,
        metadata={
            "name": "xTribMun",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 600,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        },
    )
    x_nbs: Optional[str] = field(
        default=None,
        metadata={
            "name": "xNBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 600,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        },
    )
    ver_aplic: str = field(
        metadata={
            "name": "verAplic",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "min_length": 1,
            "max_length": 20,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        }
    )
    amb_ger: TsambGeradorNfse = field(
        metadata={
            "name": "ambGer",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    ver_calc_ibscbs: Optional[str] = field(
        default=None,
        metadata={
            "name": "verCalcIBSCBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 20,
            "white_space": "preserve",
            "pattern": r"[!-ÿ]{1}[ -ÿ]{0,}[!-ÿ]{1}|[!-ÿ]{1}",
        },
    )
    tp_emis: TstipoEmissao = field(
        metadata={
            "name": "tpEmis",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    proc_emi: Optional[TsprocEmissao] = field(
        default=None,
        metadata={
            "name": "procEmi",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    c_stat: Tstat = field(
        metadata={
            "name": "cStat",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    dh_proc: str = field(
        metadata={
            "name": "dhProc",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "white_space": "preserve",
            "pattern": r"(((20(([02468][048])|([13579][26]))-02-29))|(20[0-9][0-9])-((((0[1-9])|(1[0-2]))-((0[1-9])|(1\d)|(2[0-8])))|((((0[13578])|(1[02]))-31)|(((0[13-9])|(1[0-2]))-(29|30)))))T(20|21|22|23|[0-1]\d):[0-5]\d:[0-5]\d([-+](0[0-9]|10|11):00|([\+](12):00))",
        }
    )
    n_dfse: str = field(
        metadata={
            "name": "nDFSe",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
            "max_length": 13,
            "white_space": "preserve",
            "pattern": r"[1-9]{1}[0-9]{0,12}",
        }
    )
    emit: Tcemitente = field(
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    emit_repres: Optional[TcemitRepres] = field(
        default=None,
        metadata={
            "name": "emitRepres",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    valores: TcvaloresNfse = field(
        metadata={
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    x_out_inf: Optional[str] = field(
        default=None,
        metadata={
            "name": "xOutInf",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "min_length": 1,
            "max_length": 2000,
            "white_space": "preserve",
            "pattern": r"[\s\S]*[^\s][\s\S]*",
        },
    )
    ibscbs: Optional[Tcrtcibscbs] = field(
        default=None,
        metadata={
            "name": "IBSCBS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
        },
    )
    dps: Tcdps = field(
        metadata={
            "name": "DPS",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    id: str = field(
        metadata={
            "name": "Id",
            "type": "Attribute",
            "required": True,
            "max_length": 53,
            "white_space": "preserve",
            "pattern": r"NFS[0-9]{9}[0-9A-Z]{14}[0-9]{22}[0-9A-Z]{4}[0-9]",
        }
    )


@dataclass(kw_only=True)
class Tcnfse:
    class Meta:
        name = "TCNFSe"

    inf_nfse: TcinfNfse = field(
        metadata={
            "name": "infNFSe",
            "type": "Element",
            "namespace": "http://www.sped.fazenda.gov.br/nfse",
            "required": True,
        }
    )
    signature: Signature = field(
        metadata={
            "name": "Signature",
            "type": "Element",
            "namespace": "http://www.w3.org/2000/09/xmldsig#",
            "required": True,
        }
    )
    versao: str = field(
        metadata={
            "type": "Attribute",
            "required": True,
            "max_length": 4,
            "white_space": "preserve",
            "pattern": r"1\.02",
        }
    )
