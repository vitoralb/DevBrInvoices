from datetime import date
from decimal import Decimal
from django.test import SimpleTestCase

from core.nfse.nacional.rtc_simples import (
    ATIVIDADES_SIMPLES_NFSE,
    AliquotasAnexoSimples,
    DestinoValorSimples,
    EstadoItemSimples,
    InsumoCalculoSimples,
    LinhaAliquotasSimples,
    MotivoNaoCalculoSimples,
    MotivoResolucaoAliquota,
    ParAliquotasSimples,
    REGIMES_APURACAO,
    RegimeCalculoSimples,
    RegraAliquotaSimples,
    TP_DOC_NFE,
    TP_DOC_NFSE,
    TipoAliquotaSimples,
    avaliar_campos_iss_nfse,
    aviso_par_sem_redistribuicao_ausente,
    calcular_item_simples,
    escolher_par_aliquotas,
    fator_r_qualifies,
    get_atividade_simples,
    get_fator_transicao_compra_gov,
    get_tipo_receita_bruta,
    is_c_atv_sn_admissible,
    normalize_c_atv_sn,
    resolve_tp_rbsn,
    round_fiscal_value,
    round_rate,
    validate_c_atv_sn_and_c_class_trib,
    validate_nfse_document_limits,
    validate_nfse_regime,
)


class AtividadeCatalogAndNormalizationTests(SimpleTestCase):
    def test_nfse_catalog_has_all_9_official_activities_and_metadata(self):
        self.assertEqual(
            set(ATIVIDADES_SIMPLES_NFSE.keys()),
            {"07", "08", "09", "10", "11", "12", "13", "14", "90"},
        )
        # Activity 09 is the only activity subject to Fator R
        atv09 = ATIVIDADES_SIMPLES_NFSE["09"]
        self.assertEqual(atv09.anexo_sem_fator_r, "V")
        self.assertEqual(atv09.anexo_com_fator_r, "III")
        self.assertTrue(atv09.iss_no_simples)
        self.assertFalse(atv09.admite_beneficio_municipal)

        # Activities 08 and 11 do not collect ISS inside Simples
        self.assertFalse(ATIVIDADES_SIMPLES_NFSE["08"].iss_no_simples)
        self.assertFalse(ATIVIDADES_SIMPLES_NFSE["11"].iss_no_simples)

        # Activities 12 and 13 admit municipal benefit (7.02/7.05)
        self.assertTrue(ATIVIDADES_SIMPLES_NFSE["12"].admite_beneficio_municipal)
        self.assertTrue(ATIVIDADES_SIMPLES_NFSE["13"].admite_beneficio_municipal)
        self.assertEqual(ATIVIDADES_SIMPLES_NFSE["12"].anexo_sem_fator_r, "III")
        self.assertEqual(ATIVIDADES_SIMPLES_NFSE["13"].anexo_sem_fator_r, "IV")

        # Non-taxable activity 90
        atv90 = ATIVIDADES_SIMPLES_NFSE["90"]
        self.assertIsNone(atv90.anexo_sem_fator_r)
        self.assertIsNone(atv90.anexo_com_fator_r)
        self.assertFalse(atv90.iss_no_simples)
        self.assertTrue(atv90.nao_tributavel)

    def test_zero_padding_normalization_and_admissibility(self):
        self.assertEqual(normalize_c_atv_sn("9", zero_pad=True), "09")
        self.assertEqual(normalize_c_atv_sn("09", zero_pad=False), "9")
        self.assertEqual(normalize_c_atv_sn(" 7 ", zero_pad=True), "07")
        self.assertEqual(normalize_c_atv_sn("07", zero_pad=False), "7")
        self.assertEqual(normalize_c_atv_sn("90", zero_pad=False), "90")
        self.assertEqual(normalize_c_atv_sn("   "), "")
        self.assertEqual(normalize_c_atv_sn(None), "")

        self.assertIs(get_atividade_simples("9"), ATIVIDADES_SIMPLES_NFSE["09"])
        self.assertTrue(is_c_atv_sn_admissible("9", TP_DOC_NFSE))
        self.assertTrue(is_c_atv_sn_admissible("09", TP_DOC_NFSE))
        self.assertTrue(is_c_atv_sn_admissible("90", TP_DOC_NFSE))
        # Activities 01..04 (NF-e/NFC-e) and 05..06 (no linked DFe) are inadmissible in NFS-e
        self.assertFalse(is_c_atv_sn_admissible("01", TP_DOC_NFSE))
        self.assertTrue(is_c_atv_sn_admissible("01", TP_DOC_NFE))
        self.assertFalse(is_c_atv_sn_admissible("05", TP_DOC_NFSE))
        self.assertFalse(is_c_atv_sn_admissible("99", TP_DOC_NFSE))


class TpRbsnAndCrossFieldValidationTests(SimpleTestCase):
    def test_tp_rbsn_effects_differ_between_nfse_and_crt(self):
        # tpRBSN=3 (direct export): composes gross revenue, factor=0, forbids 90
        export_nfse = get_tipo_receita_bruta(3, "NFSE")
        self.assertIsNotNone(export_nfse)
        self.assertTrue(export_nfse.compoe_receita)
        self.assertEqual(export_nfse.fator_receita, Decimal("0.0"))
        self.assertFalse(export_nfse.exige_aliquota)
        self.assertTrue(export_nfse.vedado_nao_tributavel)

        # tpRBSN=4 and 5: non-zero / suspended on CRT, overridden to 0 on NFS-e (V0071)
        ind_crt = get_tipo_receita_bruta(4, "CRT")
        ind_nfse = get_tipo_receita_bruta(4, "NFSE")
        self.assertEqual(ind_crt.fator_receita, Decimal("1.0"))
        self.assertTrue(ind_crt.pendente_suspenso)
        self.assertTrue(ind_crt.exige_aliquota)
        self.assertEqual(ind_nfse.fator_receita, Decimal("0.0"))
        self.assertFalse(ind_nfse.pendente_suspenso)
        self.assertFalse(ind_nfse.exige_aliquota)

        mix_crt = get_tipo_receita_bruta(5, "CRT")
        mix_nfse = get_tipo_receita_bruta(5, "NFSE")
        self.assertEqual(mix_crt.fator_receita, Decimal("0.5"))
        self.assertEqual(mix_nfse.fator_receita, Decimal("0.0"))

        # tpRBSN=0: does not compose revenue, allows 90
        zero_nfse = get_tipo_receita_bruta(0, "NFSE")
        self.assertFalse(zero_nfse.compoe_receita)
        self.assertFalse(zero_nfse.vedado_nao_tributavel)

    def test_ub14_90_rejects_c_atv_sn_90_for_export_and_taxable(self):
        self.assertEqual(resolve_tp_rbsn("410004"), 3)
        self.assertEqual(resolve_tp_rbsn("000001"), 1)
        self.assertEqual(resolve_tp_rbsn("410001"), 0)
        self.assertEqual(resolve_tp_rbsn("410999"), 0)

        err_export = validate_c_atv_sn_and_c_class_trib("90", "410004")
        self.assertEqual(len(err_export), 1)
        self.assertEqual(err_export[0].code, "VSN-023")

        err_tax = validate_c_atv_sn_and_c_class_trib("90", "000001")
        self.assertEqual(len(err_tax), 1)
        self.assertEqual(err_tax[0].code, "VSN-023")

        # Allowed combinations
        self.assertEqual(validate_c_atv_sn_and_c_class_trib("9", "410004"), [])
        self.assertEqual(validate_c_atv_sn_and_c_class_trib("09", "000001"), [])
        self.assertEqual(validate_c_atv_sn_and_c_class_trib("90", "410001"), [])

    def test_nfse_regime_validation_rules(self):
        for (op, reg_ibscbs), expected in (
            ((3, 1), RegimeCalculoSimples.SN_PLENO),
            ((3, 2), RegimeCalculoSimples.SN_SUBLIMITE),
            ((3, 3), RegimeCalculoSimples.SOMENTE_RECEITA),
            ((4, 1), RegimeCalculoSimples.PENDENTE),
            ((4, 2), RegimeCalculoSimples.PENDENTE_SUBLIMITE),
            ((4, 3), RegimeCalculoSimples.SOMENTE_RECEITA),
        ):
            regime, errors = validate_nfse_regime(op, reg_ibscbs, 1)
            self.assertEqual(errors, [])
            self.assertEqual(regime, expected)

        # Invalid opSimpNac -> VSN-030
        _, errs = validate_nfse_regime(5, 1, 1)
        self.assertEqual([e.code for e in errs], ["VSN-030"])

        # Out of SN scope (op=1 or 2 without regime fields) -> VSN-019
        _, errs = validate_nfse_regime(1, None, None)
        self.assertEqual([e.code for e in errs], ["VSN-019"])

        # op=1/2 with regApIBSCBSSN/regApTribSN -> VSN-031, VSN-032
        _, errs = validate_nfse_regime(2, 1, 1)
        self.assertEqual({e.code for e in errs}, {"VSN-031", "VSN-032"})

        # op=3 missing regApIBSCBSSN or regApTribSN -> VSN-031 / VSN-032
        _, errs = validate_nfse_regime(3, None, None)
        self.assertEqual({e.code for e in errs}, {"VSN-031", "VSN-032"})

    def test_iss_cross_field_evaluation_and_warnings(self):
        atv09 = ATIVIDADES_SIMPLES_NFSE["09"]
        # Missing tribISSQN when iss_no_simples=True -> VSN-036
        res_missing = avaliar_campos_iss_nfse(atv09)
        self.assertEqual([e.code for e in res_missing.errors], ["VSN-036"])

        # tribISSQN=1 without tpRetISSQN -> VSN-037
        res_ret_missing = avaliar_campos_iss_nfse(atv09, trib_issqn=1)
        self.assertEqual([e.code for e in res_ret_missing.errors], ["VSN-037"])

        # tribISSQN=3 with tpRetISSQN=1 -> disregarded with E0580 warning
        res_exp = avaliar_campos_iss_nfse(atv09, trib_issqn=3, tp_ret_issqn=1)
        self.assertEqual(res_exp.errors, ())
        self.assertIsNone(res_exp.tp_ret_issqn)
        self.assertTrue(any("E0580" in w for w in res_exp.warnings))

        # tpBM on non-7.02/7.05 activity -> disregarded with E0536 warning
        res_bm_dis = avaliar_campos_iss_nfse(atv09, trib_issqn=1, tp_ret_issqn=1, tp_bm=1)
        self.assertEqual(res_bm_dis.errors, ())
        self.assertIsNone(res_bm_dis.tp_bm)
        self.assertTrue(any("E0536" in w for w in res_bm_dis.warnings))

        # Activity 12 with tpBM=1 and tpRetISSQN=2 -> E0594 warning
        atv12 = ATIVIDADES_SIMPLES_NFSE["12"]
        res_bm_ret = avaliar_campos_iss_nfse(atv12, trib_issqn=1, tp_ret_issqn=2, tp_bm=1)
        self.assertEqual(res_bm_ret.errors, ())
        self.assertEqual(res_bm_ret.tp_bm, 1)
        self.assertTrue(any("E0594" in w for w in res_bm_ret.warnings))

        # Invalid tpBM on activity 12 -> VSN-038
        res_bm_bad = avaliar_campos_iss_nfse(atv12, trib_issqn=1, tp_ret_issqn=1, tp_bm=9)
        self.assertEqual([e.code for e in res_bm_bad.errors], ["VSN-038"])

    def test_document_limits_validation(self):
        self.assertEqual(validate_nfse_document_limits(item_count=1, valor_imposto_seletivo=None), [])
        self.assertEqual(validate_nfse_document_limits(item_count=1, valor_imposto_seletivo=Decimal("0.00")), [])

        errs = validate_nfse_document_limits(
            item_count=2, valor_imposto_seletivo=Decimal("10.00")
        )
        self.assertEqual({e.code for e in errs}, {"VSN-034", "VSN-035"})


class EscolhaParAliquotasTests(SimpleTestCase):
    def setUp(self):
        self.par_com_iii = ParAliquotasSimples(Decimal("1.10"), Decimal("0.90"))
        self.par_sem_iii = ParAliquotasSimples(Decimal("0.80"), Decimal("0.70"))
        self.par_com_v = ParAliquotasSimples(Decimal("1.50"), Decimal("1.20"))
        self.par_sem_v = ParAliquotasSimples(Decimal("1.00"), Decimal("0.95"))
        self.par_anexo_i = ParAliquotasSimples(Decimal("0.60"), Decimal("0.50"))
        self.linha = LinhaAliquotasSimples(
            anexos={
                "I": AliquotasAnexoSimples(par=self.par_anexo_i),
                "III": AliquotasAnexoSimples(
                    par=self.par_com_iii,
                    sem_redistribuicao_iss=self.par_sem_iii,
                ),
                "V": AliquotasAnexoSimples(
                    par=self.par_com_v,
                    sem_redistribuicao_iss=self.par_sem_v,
                ),
            },
            fator_r=True,
        )

    def test_9_rules_priority_order(self):
        # Rule 1: DOCUMENTO (activity 01 inadmissible in NFS-e)
        r1 = escolher_par_aliquotas(
            get_atividade_simples("01"), linha=self.linha, tp_doc=TP_DOC_NFSE
        )
        self.assertEqual(r1.regra, RegraAliquotaSimples.DOCUMENTO)
        self.assertEqual(
            r1.motivo, MotivoResolucaoAliquota.ATIVIDADE_INADMISSIVEL_NO_DOCUMENTO
        )

        # Rule 2: ATIVIDADE_NAO_TRIBUTADA (90)
        r2 = escolher_par_aliquotas(get_atividade_simples("90"), linha=self.linha)
        self.assertEqual(r2.regra, RegraAliquotaSimples.ATIVIDADE_NAO_TRIBUTADA)
        self.assertEqual(r2.tipo_aliquota, TipoAliquotaSimples.SEM_ALIQUOTA)
        self.assertEqual(r2.motivo, MotivoResolucaoAliquota.ATIVIDADE_SEM_ANEXO)

        # Rule 3: ANEXO_SEM_ISS (Anexo I on NF-e)
        r3 = escolher_par_aliquotas(
            get_atividade_simples("01"), linha=self.linha, tp_doc=TP_DOC_NFE
        )
        self.assertEqual(r3.regra, RegraAliquotaSimples.ANEXO_SEM_ISS)
        self.assertEqual(r3.tipo_aliquota, TipoAliquotaSimples.PAR_UNICO)
        self.assertEqual(r3.par, self.par_anexo_i)

        # Rule 4: ISS_FORA_DO_SIMPLES (impedimentoSublimite or regApIBSCBSSN=2 or regApTribSN in {2,3})
        r4 = escolher_par_aliquotas(
            get_atividade_simples("09"),
            linha=LinhaAliquotasSimples(
                anexos=self.linha.anexos, fator_r=True, impedimento_sublimite=True
            ),
            fatos={"tribISSQN": 1, "tpRetISSQN": 1},
        )
        self.assertEqual(r4.regra, RegraAliquotaSimples.ISS_FORA_DO_SIMPLES)
        self.assertEqual(r4.tipo_aliquota, TipoAliquotaSimples.SEM_REDISTRIBUICAO)
        self.assertEqual(r4.par, self.par_sem_iii)

        r4_reg = escolher_par_aliquotas(
            get_atividade_simples("09"),
            linha=self.linha,
            fatos={"regApIBSCBSSN": 2},
        )
        self.assertEqual(r4_reg.regra, RegraAliquotaSimples.ISS_FORA_DO_SIMPLES)

        # Rule 5: ATIVIDADE_SEM_ISS (08 or 11)
        r5 = escolher_par_aliquotas(get_atividade_simples("08"), linha=self.linha)
        self.assertEqual(r5.regra, RegraAliquotaSimples.ATIVIDADE_SEM_ISS)
        self.assertEqual(r5.tipo_aliquota, TipoAliquotaSimples.SEM_REDISTRIBUICAO)
        self.assertEqual(r5.par, self.par_sem_iii)

        # Rule 6: ISS_NAO_INCIDE (tribISSQN in {2,3,4}) takes priority over tpBM/tpRetISSQN
        r6 = escolher_par_aliquotas(
            get_atividade_simples("09"),
            linha=self.linha,
            fatos={"tribISSQN": 3},
        )
        self.assertEqual(r6.regra, RegraAliquotaSimples.ISS_NAO_INCIDE)
        self.assertEqual(r6.tipo_aliquota, TipoAliquotaSimples.SEM_REDISTRIBUICAO)
        self.assertEqual(r6.par, self.par_sem_iii)

        # Rule 7: ISENCAO_MUNICIPAL (tpBM=1) beats tpRetISSQN
        r7 = escolher_par_aliquotas(
            get_atividade_simples("12"),
            linha=self.linha,
            fatos={"tribISSQN": 1, "tpBM": 1, "tpRetISSQN": 2},
        )
        self.assertEqual(r7.regra, RegraAliquotaSimples.ISENCAO_MUNICIPAL)
        self.assertEqual(r7.par, self.par_sem_iii)

        # Rule 8: ISS_RETIDO (tpRetISSQN in {2,3})
        r8 = escolher_par_aliquotas(
            get_atividade_simples("09"),
            linha=self.linha,
            fatos={"tribISSQN": 1, "tpRetISSQN": 2},
        )
        self.assertEqual(r8.regra, RegraAliquotaSimples.ISS_RETIDO)
        self.assertEqual(r8.par, self.par_sem_iii)

        # Rule 9: PADRAO -> COM_REDISTRIBUICAO
        r9 = escolher_par_aliquotas(
            get_atividade_simples("09"),
            linha=self.linha,
            fatos={"tribISSQN": 1, "tpRetISSQN": 1},
        )
        self.assertEqual(r9.regra, RegraAliquotaSimples.PADRAO)
        self.assertEqual(r9.tipo_aliquota, TipoAliquotaSimples.COM_REDISTRIBUICAO)
        self.assertEqual(r9.par, self.par_com_iii)

    def test_fator_r_selection_and_missing_sem_redistribuicao_fallback(self):
        self.assertTrue(fator_r_qualifies(Decimal("0.28")))
        self.assertFalse(fator_r_qualifies(Decimal("0.2799")))
        self.assertIsNone(fator_r_qualifies(None))

        # Activity 09 without fator_r -> FATOR_R_AUSENTE
        res_none = escolher_par_aliquotas(
            get_atividade_simples("09"),
            linha=LinhaAliquotasSimples(anexos=self.linha.anexos, fator_r=None),
        )
        self.assertEqual(res_none.motivo, MotivoResolucaoAliquota.FATOR_R_AUSENTE)

        # Activity 09 with fator_r=False -> Anexo V
        res_v = escolher_par_aliquotas(
            get_atividade_simples("09"),
            linha=LinhaAliquotasSimples(anexos=self.linha.anexos, fator_r=False),
            fatos={"tribISSQN": 1, "tpRetISSQN": 1},
        )
        self.assertEqual(res_v.anexo, "V")
        self.assertEqual(res_v.par, self.par_com_v)

        # Fallback to par when semRedistribuicaoISS is absent + warning
        linha_no_sem = LinhaAliquotasSimples(
            anexos={"III": AliquotasAnexoSimples(par=self.par_com_iii, sem_redistribuicao_iss=None)},
            fator_r=True,
        )
        res_fallback = escolher_par_aliquotas(
            get_atividade_simples("09"),
            linha=linha_no_sem,
            fatos={"tribISSQN": 3},
        )
        self.assertTrue(res_fallback.sem_redistribuicao_ausente)
        self.assertEqual(res_fallback.par, self.par_com_iii)
        self.assertEqual(res_fallback.aviso, aviso_par_sem_redistribuicao_ausente("III"))


class SimplesNacionalCalculoEngineTests(SimpleTestCase):
    def test_half_even_rounding_and_nfse_2dp_rate_rounding(self):
        # ABNT NBR 5891 HALF_EVEN tie-to-even checks
        self.assertEqual(round_fiscal_value(Decimal("1.005")), Decimal("1.00"))
        self.assertEqual(round_fiscal_value(Decimal("1.015")), Decimal("1.02"))
        self.assertEqual(round_rate(Decimal("1.235"), 2), Decimal("1.24"))
        self.assertEqual(round_rate(Decimal("1.225"), 2), Decimal("1.22"))

        # tpEnteGov=2 (Estado) with 2029 factor=0.10 shifts rates BEFORE 2dp NFS-e rounding:
        # pIBS_raw = 0.80 + 0.10 * 1.25 = 0.925 -> 2dp HALF_EVEN -> 0.92
        # pCBS_raw = 0.90 * 1.25 = 1.125 -> 2dp HALF_EVEN -> 1.12
        self.assertEqual(get_fator_transicao_compra_gov(date(2029, 6, 1)), Decimal("0.10"))
        res = calcular_item_simples(
            InsumoCalculoSimples(
                regime=REGIMES_APURACAO[RegimeCalculoSimples.SN_PLENO],
                tipo_receita_bruta=get_tipo_receita_bruta(1, "NFSE"),
                base_calculo=Decimal("1000.00"),
                p_ibs_sn=Decimal("0.80"),
                p_cbs_sn=Decimal("1.25"),
                tp_ente_gov=2,
                fator_transicao_compra_gov=get_fator_transicao_compra_gov(date(2029, 6, 1)),
                casas_aliquota_calculo=2,
            )
        )
        self.assertEqual(res.estado_item, EstadoItemSimples.CALCULADO)
        self.assertEqual(res.tributos.p_ibs_sn, Decimal("0.92"))
        self.assertEqual(res.tributos.p_cbs_sn, Decimal("1.12"))
        self.assertEqual(res.tributos.v_ibs_sn, Decimal("9.20"))
        self.assertEqual(res.tributos.v_cbs_sn, Decimal("11.20"))
        self.assertEqual(res.tributos.total_item, Decimal("20.40"))

    def test_tp_ente_gov_uniao_and_transition_dates(self):
        self.assertIsNone(get_fator_transicao_compra_gov(date(2026, 12, 31)))
        self.assertEqual(get_fator_transicao_compra_gov(date(2027, 1, 1)), Decimal("0.00"))
        self.assertEqual(get_fator_transicao_compra_gov(date(2030, 5, 1)), Decimal("0.20"))
        self.assertEqual(get_fator_transicao_compra_gov(date(2031, 5, 1)), Decimal("0.30"))
        self.assertEqual(get_fator_transicao_compra_gov(date(2032, 5, 1)), Decimal("0.40"))
        self.assertEqual(get_fator_transicao_compra_gov(date(2033, 1, 1)), Decimal("1.00"))

        # União (tpEnteGov=1): pCBS' = pCBS + pIBS, pIBS' = 0
        res = calcular_item_simples(
            InsumoCalculoSimples(
                regime=REGIMES_APURACAO[RegimeCalculoSimples.SN_PLENO],
                tipo_receita_bruta=get_tipo_receita_bruta(1, "NFSE"),
                base_calculo=Decimal("1000.00"),
                p_ibs_sn=Decimal("0.80"),
                p_cbs_sn=Decimal("0.70"),
                tp_ente_gov=1,
            )
        )
        self.assertEqual(res.tributos.p_ibs_sn, Decimal("0.00"))
        self.assertEqual(res.tributos.p_cbs_sn, Decimal("1.50"))
        self.assertEqual(res.tributos.v_ibs_sn, Decimal("0.00"))
        self.assertEqual(res.tributos.v_cbs_sn, Decimal("15.00"))

    def test_all_5_regimes_precedence_and_export_zero(self):
        # SOMENTE_RECEITA overrides item-level motivo_nao_calculo
        res_sr = calcular_item_simples(
            InsumoCalculoSimples(
                regime=REGIMES_APURACAO[RegimeCalculoSimples.SOMENTE_RECEITA],
                tipo_receita_bruta=get_tipo_receita_bruta(3, "NFSE"),
                base_calculo=Decimal("1000.00"),
                motivo_nao_calculo=MotivoNaoCalculoSimples.CATIVSN_AUSENTE,
            )
        )
        self.assertEqual(res_sr.estado_item, EstadoItemSimples.NAO_CALCULADO)
        self.assertEqual(
            res_sr.motivo_estado, MotivoNaoCalculoSimples.REGIME_SOMENTE_RECEITA
        )
        self.assertEqual(res_sr.tributos.v_rbsn_item, Decimal("1000.00"))

        # SN_SUBLIMITE suppresses IBS fields
        res_sub = calcular_item_simples(
            InsumoCalculoSimples(
                regime=REGIMES_APURACAO[RegimeCalculoSimples.SN_SUBLIMITE],
                tipo_receita_bruta=get_tipo_receita_bruta(1, "NFSE"),
                base_calculo=Decimal("1000.00"),
                p_ibs_sn=Decimal("0.80"),
                p_cbs_sn=Decimal("0.70"),
            )
        )
        self.assertIsNone(res_sub.tributos.p_ibs_sn)
        self.assertIsNone(res_sub.tributos.v_ibs_sn)
        self.assertEqual(res_sub.tributos.v_cbs_sn, Decimal("7.00"))
        self.assertEqual(res_sub.tributos.total_item, Decimal("7.00"))

        # PENDENTE_SUBLIMITE sends CBS to pendente/suspenso and total_item=0.00
        res_psub = calcular_item_simples(
            InsumoCalculoSimples(
                regime=REGIMES_APURACAO[RegimeCalculoSimples.PENDENTE_SUBLIMITE],
                tipo_receita_bruta=get_tipo_receita_bruta(1, "NFSE"),
                base_calculo=Decimal("1000.00"),
                p_ibs_sn=Decimal("0.80"),
                p_cbs_sn=Decimal("0.70"),
            )
        )
        self.assertIsNone(res_psub.tributos.v_ibs_sn)
        self.assertEqual(res_psub.tributos.v_cbs_sn, Decimal("0.00"))
        self.assertEqual(res_psub.tributos.v_cbs_pend_susp, Decimal("7.00"))
        self.assertEqual(res_psub.tributos.total_item, Decimal("0.00"))

        # PENDENTE + CRT indirect export (tpRBSN=4) -> ZERO destination for pendente_suspenso
        res_p_crt = calcular_item_simples(
            InsumoCalculoSimples(
                regime=REGIMES_APURACAO[RegimeCalculoSimples.PENDENTE],
                tipo_receita_bruta=get_tipo_receita_bruta(4, "CRT"),
                base_calculo=Decimal("1000.00"),
                p_ibs_sn=Decimal("0.80"),
                p_cbs_sn=Decimal("0.70"),
                casas_aliquota_calculo=None,
            )
        )
        self.assertEqual(res_p_crt.tributos.v_ibs_pend_susp, Decimal("0.00"))
        self.assertEqual(res_p_crt.tributos.v_cbs_pend_susp, Decimal("0.00"))
        self.assertEqual(res_p_crt.tributos.total_item, Decimal("0.00"))

        # NFS-e direct export (tpRBSN=3): vRBSNitem=1000.00, vBC=0.00, zero taxes
        res_exp = calcular_item_simples(
            InsumoCalculoSimples(
                regime=REGIMES_APURACAO[RegimeCalculoSimples.SN_PLENO],
                tipo_receita_bruta=get_tipo_receita_bruta(3, "NFSE"),
                base_calculo=Decimal("1000.00"),
                p_ibs_sn=Decimal("0.80"),
                p_cbs_sn=Decimal("0.70"),
            )
        )
        self.assertEqual(res_exp.tributos.v_rbsn_item, Decimal("1000.00"))
        self.assertEqual(res_exp.tributos.v_bc, Decimal("0.00"))
        self.assertEqual(res_exp.tributos.v_ibs_sn, Decimal("0.00"))
        self.assertEqual(res_exp.tributos.v_cbs_sn, Decimal("0.00"))
        self.assertEqual(res_exp.tributos.total_item, Decimal("0.00"))
