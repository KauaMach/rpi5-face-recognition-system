"""Testes do sistema (I5) com detector e extrator falsos: cadastro, galeria, eventos e paridade entre os modos.

O detector falso acha um rosto numa imagem uniforme de valor v > 0 (caixa de lado proporcional a v) e nenhum em
v = 0; com v ≥ 200, acha dois rostos (o segundo maior). O extrator falso devolve um vetor que depende do valor do
recorte, de modo que imagens de mesmo valor dão o mesmo *embedding*.
"""
import numpy as np
import pytest

from frpi.gallery import DESCONHECIDO
from frpi.sistema import ConfigSistema, Sistema, eventos, gravar_registro, maior_rosto, resumo_trilhas
from frpi import vis

T0 = {"det_pre": 1, "det_inf": 1, "det_pos": 1}


class DetFalso:
    def detectar(self, img):
        v = int(img[5, 5, 0])
        if v == 0:
            return np.zeros((0, 4), np.float32), np.zeros(0, np.float32), np.zeros((0, 5, 2), np.float32), dict(T0)
        def rosto(x, y, lado):
            cx, cy = x + lado / 2, y + lado / 2
            pts = np.array([[cx - lado * .2, cy - lado * .1], [cx + lado * .2, cy - lado * .1], [cx, cy + lado * .05],
                            [cx - lado * .15, cy + lado * .25], [cx + lado * .15, cy + lado * .25]], np.float32)
            return np.array([x, y, x + lado, y + lado], np.float32), pts
        rostos = [rosto(10, 10, 40)]
        if v >= 200:
            rostos.append(rosto(70, 10, 60))
        c = np.stack([r[0] for r in rostos]); p = np.stack([r[1] for r in rostos])
        return c, np.ones(len(rostos), np.float32), p, dict(T0)


class ExtFalso:
    def extrair(self, rec):
        v = int(round(float(rec[56, 56].mean())))
        e = np.full(512, 0.01, np.float32); e[v % 512] = 1.0
        return e / np.linalg.norm(e), {"ext_pre": 1, "ext_inf": 1, "ext_pos": 1}


def sistema(**kw):
    return Sistema(ConfigSistema(**kw), criar_detector=lambda threads, entrada: DetFalso(), criar_extrator=lambda threads: ExtFalso())


def img(v, h=128, w=160):
    return np.full((h, w, 3), v, np.uint8)


def test_config_padrao_e_yaml():
    from frpi.config import RAIZ_REPO
    c = ConfigSistema.de_yaml(RAIZ_REPO / "configs" / "sistema.yaml")
    assert c == ConfigSistema()
    with pytest.raises(ValueError):
        ConfigSistema(modo="rapido").validar()


def test_maior_rosto():
    assert maior_rosto(np.array([[0, 0, 10, 10], [0, 0, 30, 20], [5, 5, 8, 8]])) == 1


def test_cadastro_template_norma_1_e_falhas():
    s = sistema()
    rel = s.cadastrar("ana", [img(0), img(50), img(50), img(0)])
    assert rel.aceito and rel.usadas == 2 and rel.falhas == 2
    T, ids = s.matriz()
    assert ids == ["ana"] and np.isclose(np.linalg.norm(T[0]), 1.0)


def test_cadastro_recusado_sem_rosto_nao_muda_galeria():
    s = sistema()
    rel = s.cadastrar("bia", [img(0), img(0)])
    assert not rel.aceito and len(s) == 0


def test_cadastro_usa_no_maximo_k_max_imagens():
    s = sistema(k_max=2)
    rel = s.cadastrar("caio", [img(40)] * 5)
    assert rel.usadas == 2 and len(rel.tempos) == 2


def test_cadastro_escolhe_o_maior_rosto():
    s = sistema()
    rel = s.cadastrar("duda", [img(210)])
    _, x1, y1, x2, y2, n = rel.caixas[0]
    assert n == 2 and (x2 - x1) == 60


def test_remover_recadastrar_salvar_carregar(tmp_path):
    s = sistema()
    s.cadastrar("ana", [img(50)]); s.cadastrar("bia", [img(90), img(90)])
    assert s.remover("ana") and not s.remover("ana")
    s.cadastrar("ana", [img(60)])
    arq = tmp_path / "g.npz"
    s.salvar(arq)
    s2 = sistema().carregar(arq)
    T1, i1 = s.matriz(); T2, i2 = s2.matriz()
    assert i1 == i2 == ["bia", "ana"] and np.array_equal(T1, T2) and s2._k == {"bia": 2, "ana": 1}


def test_eventos_e_resumo_por_trilha():
    caixas = [(1, q, 0, 0, 0, 10, 10) for q in range(0, 40)] + [(1, q, 1, 0, 0, 10, 10) for q in range(5, 10)]
    hist = {(1, 0): [(0, DESCONHECIDO, 0.2, 0), (15, 3, 0.5, 0), (30, 3, 0.6, 0)], (1, 1): [(5, 1, 0.7, 0)]}
    ids = ["a", "b", "c", "d"]
    ev = eventos(caixas, hist, ids)
    t0 = [e["evento"] for e in ev if e["trilha"] == 0]
    assert t0 == ["nasce", "decide", "troca", "reconfere", "morre"]
    r = resumo_trilhas({"caixas": caixas, "historico": hist, "ids": ids})
    a = next(x for x in r if x["trilha"] == 0)
    assert a["trocas"] == 1 and a["decisao"] == "d" and a["quadros_ate_1a"] == 0 and a["quadros_ate_final"] == 15


def _video():
    # uma pessoa cadastrada (valor 50) entra e sai; depois um desconhecido (valor 120)
    return [img(0)] * 3 + [img(50)] * 40 + [img(0)] * 10 + [img(120)] * 30 + [img(0)] * 5


def test_executar_identifica_e_rejeita():
    s = sistema(tau=0.5)
    s.cadastrar("ana", [img(50)])
    s.cadastrar("bia", [img(90)])
    r = s.executar(_video())
    finais = sorted((t["decisao"]) for t in resumo_trilhas(r))
    assert finais == ["ana", "desconhecido"]
    assert {e["evento"] for e in r["eventos"]} >= {"nasce", "decide", "reconfere", "morre"}


def test_paridade_resposta_vazao():
    s = sistema(tau=0.5)
    s.cadastrar("ana", [img(50)])
    a = s.executar(_video(), modo="resposta")
    b = s.executar(_video(), modo="vazao")
    assert a["decisao"] == b["decisao"]
    assert [(e["quadro"], e["trilha"], e["evento"], e["id"]) for e in a["eventos"]] == \
           [(e["quadro"], e["trilha"], e["evento"], e["id"]) for e in b["eventos"]]


def test_sessao_quadro_a_quadro_igual_ao_executar():
    s = sistema(tau=0.5)
    s.cadastrar("ana", [img(50)])
    sess = s.sessao()
    ev = [e for q in _video() for e in sess.passo(q)]
    dec = [(e["quadro"], e["trilha"], e["id"]) for e in ev if e["evento"] in ("decide", "reconfere", "troca")]
    r = s.executar(_video())
    dec_r = [(e["quadro"], e["trilha"], e["id"]) for e in r["eventos"] if e["evento"] in ("decide", "reconfere", "troca")]
    assert dec == dec_r


def test_sessao_grava_o_mesmo_registro_que_o_video(tmp_path):
    s = sistema(tau=0.5)
    s.cadastrar("ana", [img(50)], dados={"nome": "Ana"})
    sess = s.sessao()
    for q in _video():
        sess.passo(q)
    r = s.executar(_video())
    gravar_registro(sess.resultado(), tmp_path / "cam")
    gravar_registro(r, tmp_path / "vid")
    for arq in ("eventos.csv", "caixas.csv", "trilhas.csv", "pessoas.csv"):
        assert (tmp_path / "cam" / arq).exists()
    ler = lambda p: [l.split(",")[:5] for l in (p / "trilhas.csv").read_text().splitlines()]  # noqa: E731
    assert ler(tmp_path / "cam") == ler(tmp_path / "vid")


def test_galeria_vazia_recusa_execucao():
    with pytest.raises(ValueError):
        sistema().executar([img(50)])


def test_vis_desenha_sem_alterar_o_quadro():
    q = img(80)
    caixas = {0: [(0, 10, 10, 50, 50)]}
    dec = {0: [(0, "ck_0004", 0.71)]}
    out = vis.desenhar(q, 0, caixas, dec, borrar="todos", painel="Pi 5")
    assert (q == 80).all() and not np.array_equal(out, q)
    assert vis.decisao_em(dec, 0, 5) == ("ck_0004", 0.71) and vis.decisao_em(dec, 1, 5) is None


def test_nome_e_dados(tmp_path):
    s = sistema()
    s.cadastrar("ana", [img(50)], {"nome": "Ana Lima", "setor": "TI"})
    s.cadastrar("bia", [img(90)])
    assert s.nome("ana") == "Ana Lima" and s.dados("ana")["setor"] == "TI"
    assert s.nome("bia") == "bia" and s.dados("bia") == {}
    s.salvar(tmp_path / "g.npz")
    s2 = sistema().carregar(tmp_path / "g.npz")
    assert s2.dados("ana") == {"nome": "Ana Lima", "setor": "TI"}
    s2.remover("ana")
    assert s2.dados("ana") == {}


def test_registro_mostra_nome_cadastrado(tmp_path):
    from frpi import vis
    from frpi.sistema import gravar_registro
    s = sistema(tau=0.5)
    s.cadastrar("ana", [img(50)], {"nome": "Ana Lima"})
    gravar_registro(s.executar(_video()), tmp_path)
    _, dec = vis.ler_registro(tmp_path)
    nomes = {i for v in dec.values() for _, i, _ in v}
    assert "Ana Lima" in nomes and "ana" not in nomes


def test_subamostrar_mantem_segmentos_reais():
    from frpi.pipeline.video import segmentos, subamostrar
    nums = list(range(0, 10)) + list(range(50, 60))  # duas passagens, com uma lacuna real
    q, g, n = subamostrar(list(range(20)), [None] * 20, nums, 3)
    assert q == list(range(0, 20, 3)) and len(n) == len(q)
    assert len(segmentos(n)) == 2  # a lacuna real continua abrindo segmento; o passo não abre


def test_ritmo_nao_muda_decisoes():
    s = sistema(tau=0.5)
    s.cadastrar("ana", [img(50)])
    a = s.executar(_video(), modo="resposta")
    b = s.executar(_video(), modo="resposta", ritmo_hz=500.0)
    assert a["decisao"] == b["decisao"]
