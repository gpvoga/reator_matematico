import pandas as pd
from sklearn import linear_model, metrics
import math

from reator_matematico import EstatisticaDescritiva

class media_movel(object):
    def __init__(self):
        self.funcao_lista = [
            "media_movel_simples",
            "media_movel_derivada",
            "media_movel_derivada2",
            "media_movel_auto",
        ]

        self.classe_estatistica = EstatisticaDescritiva()

    # calcula uma lista de modelos e calcula o erro, desvio, correlacao, r2 e entropia do ajuste realizado
    def modelo_media_lista(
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

            if funcao == "media_movel_simples":
                Y_calc = self.media_movel_simples(vetor_dados, pos, Parametros)

            elif funcao == "media_movel_derivada":
                Y_calc = self.media_movel_derivada(vetor_dados, pos, Parametros)

            elif funcao == "media_movel_derivada2":
                Y_calc = self.media_movel_derivada2(vetor_dados, pos, Parametros)

            elif funcao == "media_movel_auto":
                Y_calc = self.media_movel_auto(vetor_dados, pos, Parametros)

            elif funcao == "media_movel_derivada2_regressao":
                Y_calc = self.media_movel_derivada2_regressao(
                    vetor_dados, pos, Parametros
                )

            else:
                Y_calc = self.media_movel_simples(vetor_dados)

            Y_exp_calc = pd.DataFrame({"y_exp": Y_exp[1:], "y_calc": Y_calc[:-1]})

            r2 = metrics.r2_score(Y_exp[1:], Y_calc[:-1])

            correcalaco = Y_exp_calc.corr()

            erro_lista = []
            erro2_lista = []
            for i, z in Y_exp_calc.iterrows():
                erro_lista.append((z["y_exp"] - z["y_calc"]))
                erro2_lista.append((z["y_exp"] - z["y_calc"]) ** 2)

            # calculo do erro e do desvio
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

    # calculo de media movel simples
    @staticmethod
    def media_movel_simples(vetor_dados, pos=0, Parametros=None):

        if Parametros is None:
            Parametros = {"alfa": 0.5}

        alfa = Parametros.get("alfa")

        vetor_df = pd.DataFrame(vetor_dados)
        valor_serie = vetor_df[pos]
        media_movel_x = float(valor_serie[0])
        media_movel_lista = []
        for valor in valor_serie:
            media_movel_x = float(valor * alfa + (1 - alfa) * media_movel_x)
            media_movel_lista.append(media_movel_x)
        return media_movel_lista

    # calculo de media movel mais derivada primeira
    @staticmethod
    def media_movel_derivada(vetor_dados, pos=0, Parametros=None):
        if Parametros is None:
            Parametros = {"alfa": 0.9, "beta": 0.9}

        alfa = Parametros.get("alfa")
        beta = Parametros.get("beta")

        vetor_df = pd.DataFrame(vetor_dados)
        valor_serie = vetor_df[pos]
        valor_old = float(valor_serie[0])

        mx = float(valor_serie[0])
        d1 = 0
        dx = 0

        media_movel_lista = []
        mx_lista = []
        dx_lista = []
        i = 0
        for valor in valor_serie:
            mx = valor * alfa + (1 - alfa) * mx
            dx = d1 * beta + (1 - beta) * dx
            media_movel_x = mx + dx

            d1 = valor - valor_old if i > 0 else 0
            valor_old = valor

            media_movel_lista.append(media_movel_x)
            mx_lista.append(mx)
            dx_lista.append(dx)
            i += 1

        return media_movel_lista, mx_lista, dx_lista

    # ajuste de medias movel mais correcao de derivada primeira e derivada 2
    @staticmethod
    def media_movel_derivada2(vetor_dados, pos=0, Parametros=None):
        if Parametros is None:
            Parametros = {"alfa": 0.9, "beta": 0.9, "gama": 0.9}

        a = Parametros.get("alfa")
        b = Parametros.get("beta")
        c = Parametros.get("gama")

        vetor_df = pd.DataFrame(vetor_dados)
        valor_serie = vetor_df[pos]
        valor_old = float(valor_serie[0])
        d1 = 0
        d2 = 0

        mx = float(valor_serie[0])
        dx = 0
        dx2 = 0

        media_movel_lista = []
        mx_lista = []
        dx_lista = []
        dx2_lista = []
        i = 0

        for valor in valor_serie:
            mx = valor * a + (1 - a) * mx
            dx = d1 * b + (1 - b) * dx
            dx2 = d2 * c + (1 - c) * dx2

            media_movel_x = mx + dx + dx2

            d2 = (valor - valor_old) - d1 if i > 0 else 0
            d1 = valor - valor_old if i > 0 else 0

            valor_old = valor

            media_movel_lista.append(media_movel_x)
            mx_lista.append(mx)
            dx_lista.append(dx)
            dx2_lista.append(dx2)
            i += 1

        return media_movel_lista, mx_lista, dx_lista, dx2_lista

    # calcula a media movel simpes autoadaptada
    # Pagina 156  (FORECASTING)
    @staticmethod
    def media_movel_auto(vetor_dados, pos=0, Parametros=None):

        if Parametros is None:
            Parametros = {"beta": 0.29}

        beta = Parametros.get("beta")

        vetor_df = pd.DataFrame(vetor_dados)
        valor_serie = vetor_df[pos]
        mx = float(valor_serie[0])
        ai = 0
        mi = 0
        media_movel_lista = []
        for valor in valor_serie:
            # ajuste do alfa pelo erro do ajuste
            Ei = mx - valor
            ai = Ei * beta + (1 - beta) * ai
            mi = abs(Ei) * beta + (1 - beta) * mi
            alfa = abs(ai / mi) if mi > 0 else 0
            mx = float(valor * alfa + (1 - alfa) * mx)
            media_movel_lista.append(mx)
        return media_movel_lista

    # modelo de previsao de media movel ajustada por derivada 1 e 2 calculadas pela regressao
    # de periodo p
    @staticmethod
    def media_movel_derivada2_regressao(vetor_dados, pos=0, Parametros=None):
        if Parametros is None:
            Parametros = {"alfa": 0.50, "beta": 0.50, "gama": 0.5, "periodo": 7}

        a = Parametros.get("alfa")
        b = Parametros.get("beta")
        c = Parametros.get("gama")
        p = Parametros.get("periodo")
        x_lista = [k for k in range(p)]

        vetor_df = pd.DataFrame(vetor_dados)
        valor_serie = vetor_df[pos]
        valor_old = float(valor_serie[0])
        d1 = 0
        d2 = 0

        mx = float(valor_serie[0])
        dx = 0
        d2x = 0

        media_movel_lista = []
        mx_lista = []
        dx_lista = []
        d2x_lista = []
        i = 0

        for valor in valor_serie:
            mx = valor * a + (1 - a) * mx
            dx = d1 * b + (1 - b) * dx
            d2x = d2 * c + (1 - c) * d2x

            d2 = (valor - valor_old) - d1 if i > 0 else 0
            d1 = valor - valor_old if i > 0 else 0

            valor_old = valor

            mx_lista.append(mx)
            dx_lista.append(dx)
            d2x_lista.append(d2x)
            i_old = max(i - p, 0)

            if i > p:
                regressao_lista = {
                    "x": x_lista,
                    "mx": mx_lista[i_old:i],
                    "dx": dx_lista[i_old:i],
                    "d2x": d2x_lista[i_old:i],
                }
                regressao_df = pd.DataFrame(regressao_lista)

                x = regressao_df["x"].values.reshape(-1, 1)
                y_media = regressao_df["mx"].values.reshape(-1, 1)
                dy_media = regressao_df["dx"].values.reshape(-1, 1)
                d2y_media = regressao_df["d2x"].values.reshape(-1, 1)

                regressao_y_media = linear_model.LinearRegression().fit(x, y_media)
                regressao_dy_media = linear_model.LinearRegression().fit(x, dy_media)
                regressao_d2y_media = linear_model.LinearRegression().fit(x, d2y_media)

                y_forecast = regressao_y_media.predict(x)
                dy_forecast = regressao_dy_media.predict([[p]])
                dy2forecast = regressao_d2y_media.predict([[p]])

                print(y_forecast)

                media = y_forecast[0][0] + dy_forecast[0][0] + dy2forecast[0][0]

            else:
                media = valor

            media_movel_lista.append(media)
            i += 1

        return media_movel_lista, mx_lista, dx_lista, d2x_lista
