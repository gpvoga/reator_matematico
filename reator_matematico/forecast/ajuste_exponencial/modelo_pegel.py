import pandas as pd
from sklearn import metrics
import math

from reator_matematico import EstatisticaDescritiva

class modelo_pegel(object):
    """
    Matriz de analise de suavizaÇão exponencial
    a1  a2  a3
    b1  b2  b3
    c1  c2  c3

    a1 -> tendencia = 0 & sazonalidade = 0
    a2 -> tendencia = 0 & sazonalidade aditiva
    a3 -> tendencia = 0 & sazonalidade multiplicativa
    b1 -> tendencia = aditiva & sazonalidade = 0
    b2 -> tendencia = aditiva & sazonalidade aditiva
    b3 -> tendencia = aditiva &  sazonalidade multiplicativa
    c1 -> tendencia multiplicativa & sazonalidade = 0
    c2 -> tendencia multiplicativa & sazonalidade aditiva
    c3 -> tendencia multiplicativa &  sazonalidade multiplicativa
    """

    def __init__(self):
        #  lista de valores padrao
        self.alfa = 0.5
        self.beta = 0.5
        self.gama = 0.5
        self.periodo = 10
        self.m = 1
        self.funcao_lista = [
            "media_a1",
            "media_a2",
            "media_a3",
            "media_b1",
            "media_b2",
            "media_b3",
            "media_c1",
            "media_c2",
            "media_c3",
        ]

        self.classe_estatistica = EstatisticaDescritiva()

    def modelo_pegel_lista(
        self,
        vetor_dados,
        pos=0,
        funcao_lista=None,
        Parametros_lista=None,
        entropia_true=True,
        criterio="r2",
    ):

        if not funcao_lista:
            funcao_lista = self.funcao_lista

        vetor_df = pd.DataFrame(vetor_dados)
        Y_exp = vetor_df[pos]

        ajuste_lista = {}
        for funcao in funcao_lista:
            Parametros = Parametros_lista[funcao]

            if funcao == "media_a1":
                Y_calc = self.media_a1(vetor_dados, pos, Parametros)

            elif funcao == "media_a2":
                Y_calc = self.media_a2(vetor_dados, pos, Parametros)

            elif funcao == "media_a3":
                Y_calc = self.media_a3(vetor_dados, pos, Parametros)

            elif funcao == "media_b1":
                Y_calc = self.media_b1(vetor_dados, pos, Parametros)

            elif funcao == "media_b2":
                Y_calc = self.media_b2(vetor_dados, pos, Parametros)

            elif funcao == "media_b3":
                Y_calc = self.media_b3(vetor_dados, pos, Parametros)

            elif funcao == "media_c1":
                Y_calc = self.media_c1(vetor_dados, pos, Parametros)

            elif funcao == "media_c1":
                Y_calc = self.media_c1(vetor_dados, pos, Parametros)

            elif funcao == "media_c2":
                Y_calc = self.media_c2(vetor_dados, pos, Parametros)

            elif funcao == "media_c3":
                Y_calc = self.media_c3(vetor_dados, pos, Parametros)

            else:
                Y_calc = self.media_b2(vetor_dados)

            Y_exp_calc = pd.DataFrame({"y_exp": Y_exp[1:], "y_calc": Y_calc[:-1]})

            r2 = metrics.r2_score(Y_exp[1:], Y_calc[:-1])

            correcalaco = Y_exp_calc.corr()

            erro_lista = []
            erro2_lista = []
            for i, z in Y_exp_calc.iterrows():
                erro_lista.append((z["y_exp"] - z["y_calc"]))
                erro2_lista.append((z["y_exp"] - z["y_calc"]) ** 2)

            n = len(erro_lista)
            erro = sum(erro_lista) / n if n > 0 else 0
            desvio = math.sqrt(sum(erro2_lista) / n) if n > 0 else 0

            # seleciona o calculo da entropia
            if entropia_true:
                distribuicao = self.classe_estatistica.distribuicao(
                    erro_lista, n_faixa=200, passo_teste=0, agrupa=True
                )

                entropia = 0
                for di in distribuicao.values():
                    p = di["frequencia"]
                    entropia += -p * math.log(p) if p > 0.0 else 1
            else:
                entropia = 0

            ajuste_lista[funcao] = {
                "funcao": funcao,
                "y_calc": Y_calc,
                "r2": r2,
                "corr": correcalaco["y_exp"]["y_calc"],
                "erro": erro,
                "desvio": desvio,
                "entropia": entropia,
            }

            # faz uma indicacao com base no criterio de decisao do modelo mais preciso o

            funcao0 = ajuste_lista[funcao_lista[0]]["funcao"]
            referencia0 = ajuste_lista[funcao_lista[0]][criterio]
            for ajuste_i in ajuste_lista.values():
                funcao_decisor = ajuste_i["funcao"]
                valor_decisor = ajuste_i[criterio]
                if criterio == "r2" or criterio == "entropia":
                    if valor_decisor > referencia0:
                        funcao0 = funcao_decisor
                        referencia0 = valor_decisor
                elif criterio == "erro" or criterio == "desvio":
                    if valor_decisor < referencia0:
                        funcao0 = funcao_decisor
                        referencia0 = valor_decisor
                elif criterio == "corr":
                    if abs(valor_decisor) > abs(referencia0):
                        funcao0 = funcao_decisor
                        referencia0 = valor_decisor

            ajuste_lista.update({"referencia": ajuste_lista[funcao0]})

        return ajuste_lista

    # calcula  nivel medio de umq serie temporal
    def media_a1(self, vetor_dados, pos=0, Parametros=None):
        """
        suavização exponencal sem tendencia  e sem sazonalidade
        :param vetor_dados:
        :param pos:
        :param Parametros:
        :return:  P_lista = lista de previsões
        """
        if Parametros is None:
            Parametros = {"alfa": self.alfa}

        alfa = Parametros.get("alfa")
        # beta = Parametros.get('beta')
        # gama = Parametros.get('gama')

        vetor_df = pd.DataFrame(vetor_dados)
        valor_serie = vetor_df[pos]

        F_lista = []
        L_lista = []  # nivel médio
        # b_lista = []  # tendencia media
        # S_lista = []  # sazonalidade média

        for Y in valor_serie:
            # parametros do ajuste
            Pi = Y
            Qi = L_lista[-1] if L_lista else 0

            # caluco suavizado
            Li = alfa * Pi + (1 - alfa) * Qi
            #  bi = Ri*beta + (1 - beta)*Bi_1       # tendencia
            #  Si = Ti*gama + (1 - gama)*Si_n       # sazonalidade

            Fi = Li
            L_lista.append(Li)
            F_lista.append(Fi)

        return F_lista

    # calculo tendencia nula + sazonalidade aditiva
    def media_a2(self, vetor_dados, pos=0, Parametros=None):
        """
        suavização exponencal sem tendencia  e sem sazonalidade
        :param vetor_dados:
        :param pos:
        :param Parametros:
        :return:  P_lista = lista de previsões
        """
        if Parametros is None:
            Parametros = {"alfa": self.alfa, "gama": self.gama}

        alfa = Parametros.get("alfa")
        # beta = Parametros.get('beta')
        gama = Parametros.get("gama")

        p = Parametros["periodo"] if "periodo" in Parametros else self.periodo

        vetor_df = pd.DataFrame(vetor_dados)
        valor_serie = vetor_df[pos]

        F_lista = []
        L_lista = []  # nivel médio
        # b_lista = []  # tendencia media
        S_lista = []  # sazonalidade média

        for Yi in valor_serie:
            # parametros do ajuste
            Si_p = S_lista[-p] if len(S_lista) >= p else 0

            Qi = L_lista[-1] if L_lista else 0
            Pi = Yi - Si_p

            Li = alfa * Pi + (1 - alfa) * Qi

            Ti = Yi - Li

            Si = gama * Ti + (1 - gama) * Si_p  # sazonalidade
            #  bi = Ri*beta + (1 - beta)*Bi_1  # tendencia

            Fi = Li + Si
            L_lista.append(Li)
            S_lista.append(Si)
            F_lista.append(Fi)

        return F_lista

    # calculo tendencia nula + sazonalidade multiplicativa
    def media_a3(self, vetor_dados, pos=0, Parametros=None):
        """
        suavização exponencal sem tendencia  e sem sazonalidade
        :param vetor_dados:
        :param pos:
        :param Parametros:
        :return:  P_lista = lista de previsões
        """
        if Parametros is None:
            Parametros = {
                "alfa": self.alfa,
                "gama": self.beta,
            }

        alfa = Parametros.get("alfa")
        # beta = Parametros.get('beta')
        gama = Parametros.get("gama")

        p = Parametros.get("periodo")

        vetor_df = pd.DataFrame(vetor_dados)
        valor_serie = vetor_df[pos]

        F_lista = []
        L_lista = []  # nivel médio
        # b_lista = []  # tendencia media
        S_lista = []  # sazonalidade média

        for Yi in valor_serie:
            # parametros do ajuste
            Si_p = S_lista[-p] if len(S_lista) >= p else 0

            Qi = L_lista[-1] if L_lista else 0
            Pi = Yi / Si_p if Si_p != 0 else 1

            Li = alfa * Pi + (1 - alfa) * Qi

            Ti = Yi / Li if Li != 0 else 1

            Si = gama * Ti + (1 - gama) * Si_p  # sazonalidade
            # caluco suavizado
            #  bi = Ri*beta + (1 - beta)*Bi_1
            #  Si = Ti*gama + (1 - gama)*Si_n

            Fi = Li * Si
            L_lista.append(Li)
            S_lista.append(Si)
            F_lista.append(Fi)

        return F_lista

    # calcula  tendencia aditiva + sazonalidade nula
    def media_b1(self, vetor_dados, pos=0, Parametros=None):
        """
        suavização exponencal sem tendencia  e sem sazonalidade
        :param vetor_dados:
        :param pos:
        :param Parametros:
        :return:  P_lista = lista de previsões
        """
        if Parametros is None:
            Parametros = {"alfa": self.alfa}

        alfa = Parametros.get("alfa")
        beta = Parametros.get("beta")
        # gama = Parametros.get('gama')

        vetor_df = pd.DataFrame(vetor_dados)
        valor_serie = vetor_df[pos]

        F_lista = []
        L_lista = []  # nivel médio
        b_lista = []  # tendencia media
        # S_lista = []  # sazonalidade média

        for Y in valor_serie:
            Pi = Y
            Qi = L_lista[-1] + b_lista[-1] if (L_lista and b_lista) else 0

            Li = alfa * Pi + (1 - alfa) * Qi

            Ri = Li - L_lista[-1] if L_lista else 0
            Bi_1 = b_lista[-1] if b_lista else 0

            bi = Ri * beta + (1 - beta) * Bi_1
            #  Si = Ti*gama + (1 - gama)*Si_n    # sazonalidade

            Fi = Li + self.m * bi
            L_lista.append(Li)
            b_lista.append(bi)

            F_lista.append(Fi)

        return F_lista

    # calculo tendencia aditiva + sazonalidade aditiva
    def media_b2(self, vetor_dados, pos=0, Parametros=None):
        """
        suavização exponencal sem tendencia  e sem sazonalidade
        :param vetor_dados:
        :param pos:
        :param Parametros:
        :return:  P_lista = lista de previsões
        """
        if Parametros is None:
            Parametros = {"alfa": self.alfa, "beta": self.beta, "gama": self.gama}

        alfa = Parametros.get("alfa")
        beta = Parametros.get("beta")
        gama = Parametros.get("gama")

        p = Parametros.get("periodo")

        vetor_df = pd.DataFrame(vetor_dados)
        valor_serie = vetor_df[pos]

        F_lista = []
        L_lista = []  # nivel médio
        b_lista = []  # tendencia media
        S_lista = []  # sazonalidade média

        for Yi in valor_serie:
            # parametros do ajuste
            Si_p = S_lista[-p] if len(S_lista) >= p else 0
            Bi_1 = b_lista[-1] if b_lista else 0
            Qi = L_lista[-1] + b_lista[-1] if (L_lista and b_lista) else 0

            Pi = Yi - Si_p
            Li = alfa * Pi + (1 - alfa) * Qi  # do nivel da serie
            Ri = Li - L_lista[-1] if L_lista else 0

            Ti = Yi - Li

            Si = gama * Ti + (1 - gama) * Si_p  # sazonalidade

            bi = Ri * beta + (1 - beta) * Bi_1  # tendencia

            Fi = Li + self.m * bi + Si

            L_lista.append(Li)
            S_lista.append(Si)
            b_lista.append(bi)
            F_lista.append(Fi)

        return F_lista

    # calculo tendencia aditiva + sazonalidade multiplicativa
    def media_b3(self, vetor_dados, pos=0, Parametros=None):
        """
        suavização exponencal sem tendencia  e sem sazonalidade
        :param vetor_dados:
        :param pos:
        :param Parametros:
        :return:  P_lista = lista de previsões
        """
        if Parametros is None:
            Parametros = {
                "alfa": self.alfa,
                "beta": self.beta,
                "gama": self.beta,
            }

        alfa = Parametros.get("alfa")
        beta = Parametros.get("beta")
        gama = Parametros.get("gama")

        p = Parametros.get("periodo")

        vetor_df = pd.DataFrame(vetor_dados)
        valor_serie = vetor_df[pos]

        F_lista = []
        L_lista = []  # nivel médio
        b_lista = []  # tendencia media
        S_lista = []  # sazonalidade média

        for Yi in valor_serie:
            # parametros do ajuste
            Si_p = S_lista[-p] if len(S_lista) >= p else 0
            Qi = L_lista[-1] + b_lista[-1] if (L_lista and b_lista) else 0
            Pi = Yi / Si_p if Si_p != 0 else 1

            Li = alfa * Pi + (1 - alfa) * Qi  # nivel da serie

            Ri = Li - L_lista[-1] if L_lista else 0
            Bi_1 = b_lista[-1] if b_lista else 0

            Ti = Yi / Li if Li != 0 else 1

            Si = gama * Ti + (1 - gama) * Si_p  # sazonalidade
            bi = Ri * beta + (1 - beta) * Bi_1  # tendencia

            Fi = (Li + bi) * Si

            L_lista.append(Li)
            b_lista.append(bi)
            S_lista.append(Si)
            F_lista.append(Fi)

        return F_lista

    # calcula  tendencia multiplicativa + sazonalidade nula
    def media_c1(self, vetor_dados, pos=0, Parametros=None):
        """
        suavização exponencal sem tendencia  e sem sazonalidade
        :param vetor_dados:
        :param pos:
        :param Parametros:
        :return:  P_lista = lista de previsões
        """
        if Parametros is None:
            Parametros = {"alfa": self.alfa}

        alfa = Parametros.get("alfa")
        beta = Parametros.get("beta")
        #  gama = Parametros.get('gama')

        vetor_df = pd.DataFrame(vetor_dados)
        valor_serie = vetor_df[pos]

        F_lista = []
        L_lista = []  # nivel médio
        b_lista = []  # tendencia media
        # S_lista = []  # sazonalidade média

        for Y in valor_serie:
            Pi = Y
            Qi = L_lista[-1] * b_lista[-1] if (L_lista and b_lista) else 0

            Li = alfa * Pi + (1 - alfa) * Qi

            Ri = Li / L_lista[-1] if L_lista and L_lista[-1] != 0 else 0
            Bi_1 = b_lista[-1] if b_lista else 0

            bi = Ri * beta + (1 - beta) * Bi_1
            #  Si = Ti*gama + (1 - gama)*Si_n    # sazonalidade

            Fi = Li + self.m * bi
            L_lista.append(Li)
            b_lista.append(bi)

            F_lista.append(Fi)

        return F_lista

    # calculo tendencia multiplicativa + sazonalidade aditiva
    def media_c2(self, vetor_dados, pos=0, Parametros=None):
        """
        suavização exponencal sem tendencia  e sem sazonalidade
        :param vetor_dados:
        :param pos:
        :param Parametros:
        :return:  P_lista = lista de previsões
        """
        if Parametros is None:
            Parametros = {"alfa": self.alfa, "beta": self.beta, "gama": self.gama}

        alfa = Parametros.get("alfa")
        beta = Parametros.get("beta")
        gama = Parametros.get("gama")

        p = Parametros.get("periodo")

        vetor_df = pd.DataFrame(vetor_dados)
        valor_serie = vetor_df[pos]

        F_lista = []
        L_lista = []  # nivel médio
        b_lista = []  # tendencia media
        S_lista = []  # sazonalidade média

        for Yi in valor_serie:
            # parametros do ajuste
            Si_p = S_lista[-p] if len(S_lista) >= p else 0
            Bi_1 = b_lista[-1] if b_lista else 0
            Qi = L_lista[-1] * b_lista[-1] if (L_lista and b_lista) else 0

            Pi = Yi - Si_p
            Li = alfa * Pi + (1 - alfa) * Qi  # do nivel da serie
            Ri = Li / L_lista[-1] if L_lista and L_lista[-1] != 0 else 0

            Ti = Yi - Li

            Si = gama * Ti + (1 - gama) * Si_p  # sazonalidade

            bi = Ri * beta + (1 - beta) * Bi_1  # tendencia

            Fi = Li * self.m * bi + Si

            L_lista.append(Li)
            S_lista.append(Si)
            b_lista.append(bi)
            F_lista.append(Fi)

        return F_lista

    # calculo tendencia aditiva + sazonalidade multiplicativa
    def media_c3(self, vetor_dados, pos=0, Parametros=None):
        """
        suavização exponencal sem tendencia  e sem sazonalidade
        :param vetor_dados:
        :param pos:
        :param Parametros:
        :return:  P_lista = lista de previsões
        """
        if Parametros is None:
            Parametros = {
                "alfa": self.alfa,
                "beta": self.beta,
                "gama": self.beta,
            }

        alfa = Parametros.get("alfa")
        beta = Parametros.get("beta")
        gama = Parametros.get("gama")

        p = Parametros.get("periodo")

        vetor_df = pd.DataFrame(vetor_dados)
        valor_serie = vetor_df[pos]

        F_lista = []
        L_lista = []  # nivel médio
        b_lista = []  # tendencia media
        S_lista = []  # sazonalidade média

        for Yi in valor_serie:
            # parametros do ajuste
            Si_p = S_lista[-p] if len(S_lista) >= p else 0
            Qi = L_lista[-1] * b_lista[-1] if (L_lista and b_lista) else 0
            Pi = Yi / Si_p if Si_p != 0 else 1

            Li = alfa * Pi + (1 - alfa) * Qi  # nivel da serie

            Ri = Li / L_lista[-1] if L_lista and L_lista[-1] != 0 else 0
            Bi_1 = b_lista[-1] if b_lista else 0

            Ti = Yi / Li if Li != 0 else 1

            Si = gama * Ti + (1 - gama) * Si_p  # sazonalidade
            bi = Ri * beta + (1 - beta) * Bi_1  # tendencia

            Fi = (Li * bi) * Si

            L_lista.append(Li)
            b_lista.append(bi)
            S_lista.append(Si)
            F_lista.append(Fi)

        return F_lista
