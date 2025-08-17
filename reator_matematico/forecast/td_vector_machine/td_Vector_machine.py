import statistics as st
from datetime import datetime
from dateutil.relativedelta import relativedelta
from sklearn import linear_model, metrics
import pandas as pd


from reator_matematico import EstatisticaDescritiva
# from reator_matematico.data_read.read_csv import read_csv  # apenas para teste



# maquina vetorial de deconvolucao estatistica temporal
# Temporal Deconvolution Vector Machine (TD_Vector_machine)
# distribuicao {geral, semanal, mensal}


class TD_Vector_Machine(object):
    def __init__(
        self,
        distribuicao_nome="geral",
        modelo_nome="linear",
        n_faixa=200,
        passo_teste=0,
    ):

        self.modelo_nome = modelo_nome
        self.distribuicao_nome = distribuicao_nome
        self.n_faixa = n_faixa
        self.passo_teste = passo_teste

        self.estatistica = estatistica_descritiva.EstatisticaDescritiva()

    def training_TD_vector_machine(
        self,
        dados,
        periodo_tipo="mensal",
        pos_time=0,
        pos_dado=1,
        periodo_max=3,
        previsao_max=3,
        metodo="media",  # {media, linear, parabolico}
        inferencia=None,
        inferencia_ref=0,
        derived_fit=False,
        formato="index",
    ):

        # calcula a distribuicao geral dos dados
        distribuicao = self.distribuicao_referencial(
            dados, pos_time=pos_time, pos_dado=pos_dado
        )

        df_distribuicao = pd.DataFrame(distribuicao.values())
        df_distribuicao.to_excel("distribuicao.xlsx", index=False)

        desempenho_i = {
            "periodo": 0,
            "previsao": 0,
            "erro_media": 1e10,
            "erro_media_abs": 1e10,
            "r2": 0,
        }

        previsao_highlander = {"distribuicao_teorica": None, "vetor_forecast": None}

        for periodo in range(
            3, periodo_max + 1, 1
        ):  # define o periodo de coleta de dados (taamanho da janela de treinamento)

            if previsao_max and previsao_max > 1:
                for previsao in range(
                    1, previsao_max + 1, 1
                ):  # define quantas previsoes serao feita para o futuro
                    distribuicao_temporal, data_key_lista = self.agrupamento_temporal(
                        dados,
                        distribuicao,
                        periodo_tipo=periodo_tipo,
                        pos_time=pos_time,
                        pos_dado=pos_dado,
                        previsao=previsao,
                    )

                    if metodo == "media":
                        distribuicao_teorica, vetor_forecast = self.ajuste_media(
                            distribuicao,
                            distribuicao_temporal,
                            data_key_lista,
                            periodo=periodo,
                            inferencia=inferencia,
                            # define o tipo {max, min, 1, -1 ou 0}
                            inferencia_ref=inferencia_ref,
                            # define  valor de suporte(inferenciaa minima) ou ressistencia (inferencia maxima)
                            derived_fit=derived_fit,
                        )

            # otimiza apenas a janela
            else:
                previsao = 1
                # elif metodo == 'linear':
                #     distribuicao_teorica, vetor_forecast = self.ajuste_linear(distribuicao,
                #                                                               distribuicao_temporal,
                #                                                               data_key_lista,
                #                                                               periodo=periodo,
                #                                                               inferencia=inferencia,
                #                                                               # define o tipo {max, min, 1, -1 ou 0}
                #                                                               inferencia_ref=inferencia_ref,
                #                                                               # define  valor de suporte(inferenciaa minima) ou ressistencia (inferencia maxima)
                #                                                               acumulador=acumulador)

                # avaliacao de desempenho
                df_vetor_forecast = pd.DataFrame(vetor_forecast.values()).dropna()

                df_selecao = df_vetor_forecast["valor"] != 0
                erro_media = df_vetor_forecast[df_selecao]["erro_p"].mean()
                erro_media_abs = df_vetor_forecast[df_selecao]["erro_p"].abs().mean()

                df_valor = df_vetor_forecast[df_selecao]["valor"]
                df_forecast = df_vetor_forecast[df_selecao]["forecast"]

                r2_score = metrics.r2_score(df_valor.values, df_forecast.values)

                desempenho_j = {
                    "periodo": periodo,
                    "previsao": previsao,
                    "erro_media": erro_media,
                    "erro_media_abs": erro_media_abs,
                    "r2": r2_score,
                }
                print(desempenho_j)
                print(desempenho_i)
                print(" ")

                distancia = (
                    (abs(desempenho_j["erro_media"]) - abs(desempenho_i["erro_media"]))
                    + (desempenho_j["erro_media_abs"] - desempenho_i["erro_media_abs"])
                    + (desempenho_i["r2"] - desempenho_j["r2"])
                )
                # print('analise', periodo, previsao, distancia, desempenho_j, desempenho_i)

                if distancia < 0:
                    desempenho_i = desempenho_j

                    previsao_highlander = {
                        "periodo": periodo,
                        "distribuicao_teorica": distribuicao_teorica,
                        "vetor_forecast": vetor_forecast,
                    }

                # if desempenho_j['erro_media_abs'] < desempenho_i['erro_media_abs']:
                #     desempenho_i = desempenho_j
                #     previsao_highlander = {'periodo':periodo,
                #                            'distribuicao_teorica': distribuicao_teorica,
                #                            'vetor_forecast': vetor_forecast}
                # #
                # if desempenho_j['r2'] > desempenho_i['r2']:
                #     desempenho_i = desempenho_j
                #     previsao_highlander = {'periodo':periodo,
                #                            'distribuicao_teorica': distribuicao_teorica,
                #                            'vetor_forecast': vetor_forecast}
                #
                # if abs(desempenho_j['erro_media']) < abs(desempenho_i['erro_media']):
                #     desempenho_i = desempenho_j
                #     previsao_highlander = {'periodo':periodo,
                #                            'distribuicao_teorica': distribuicao_teorica,
                #                            'vetor_forecast': vetor_forecast}

        if not previsao_highlander:
            desempenho_i = desempenho_j
            previsao_highlander = {
                "periodo": periodo,
                "distribuicao_teorica": distribuicao_teorica,
                "vetor_forecast": vetor_forecast,
            }

        if formato == "data":
            vetor_forecast_data = {}
            for forecast in previsao_highlander["vetor_forecast"].values():
                vetor_forecast_data[forecast["data"]] = forecast

            previsao_highlander.update({"vetor_forecast": vetor_forecast_data})

        return (
            previsao_highlander["distribuicao_teorica"],
            previsao_highlander["vetor_forecast"],
            desempenho_i,
        )

    # máquina vetorial de deconvolucao  estatistiva temporal (TD_Vector_M)
    # faz o treinamento do meodelo de deconvolução
    # etapa 1 -> calcula a distribuição geral
    # etapa 2 > separa os valores por data
    # etapa 3 -> calcula a quantidade  de cada  faixa para cada periodo de tempo
    # etapa 4 -> calcula a funcao de ajuste de cada faixa, etipulando a quantiadde que cada faixa contem para ser  pprevista
    # etapa 5 ->
    # etapa 6 -> Retorna os termos do modelo treinada para uso de modelos de ajunte mediio ou previsão

    # o termo inferencia define se o valor previsto tem umm maximo 0 ou minimo 0
    def deconvolucao_estatistica_temporal(
        self,
        dados,
        pos_time=0,
        pos_dado=1,
        periodo=3,
        previsao=3,
        metodo="media",  # {media, linear, parabolico}
        derived_fit=False,
        inferencia=None,
        inferencia_ref=0,
        formato="index",
    ):  # {index, data}

        distribuicao = self.distribuicao_referencial(
            dados, pos_time=pos_time, pos_dado=pos_dado
        )

        distribuicao_temporal, data_key_lista = self.agrupamento_temporal(
            dados,
            distribuicao,
            periodo_tipo="mensal",
            pos_time=pos_time,
            pos_dado=pos_dado,
            previsao=previsao,
        )

        if metodo == "media":
            distribuicao_teorica, vetor_forecast = self.ajuste_media(
                distribuicao,
                distribuicao_temporal,
                data_key_lista,
                periodo=periodo,
                inferencia=inferencia,
                # define o tipo {max, min, 1, -1 ou 0}
                inferencia_ref=inferencia_ref,
                # define  valor de suporte(inferenciaa minima) ou ressistencia (inferencia maxima)
                derived_fit=derived_fit,
            )

        # avaliacao de desempenho
        df_vetor_forecast = pd.DataFrame(vetor_forecast.values()).dropna()
        df_selecao = df_vetor_forecast["valor"] != 0
        erro_media = df_vetor_forecast[df_selecao]["erro_p"].mean()
        erro_media_abs = df_vetor_forecast[df_selecao]["erro_p"].abs().mean()

        df_valor = df_vetor_forecast[df_selecao]["valor"]
        df_forecast = df_vetor_forecast[df_selecao]["forecast"]

        r2_score = metrics.r2_score(df_valor.values, df_forecast.values)

        desempenho = {
            "erro_media": erro_media,
            "erro_media_abs": erro_media_abs,
            "r2": r2_score,
        }

        if formato == "data":
            vetor_forecast_data = {}
            for forecast in vetor_forecast.values():
                vetor_forecast_data[forecast["data"]] = forecast
            vetor_forecast = vetor_forecast_data

        return distribuicao_teorica, vetor_forecast, desempenho

    # calcula a distribuicao que sera utilizada como referencia para a deconvolucao peridica
    # ex {0: {'key': 0, 'tamanho': 22, 'frequencia': 0.039927, 'frequencia_acu': 0.039927, 'media': 1720097.909,
    #       'variancia': 212528085161.229, 'desvio': 461007.684, 'variacao': -0.922934, 'desvio_relativo': 0.268012,
    #       'maximo': 2142614, 'minimo': 1001000}

    def distribuicao_referencial(self, dados, pos_time=0, pos_dado=1):

        if self.distribuicao_nome == "geral":
            dado_lista = [j[pos_dado] for j in dados]
            distribuicao = self.estatistica.distribuicao(
                dado_lista, n_faixa=self.n_faixa, passo_teste=0, agrupa=True
            )

        elif self.distribuicao_nome == "semanal":
            distribuicao = self.estatistica.distribuicao_semanal(
                dados, pos_data=pos_time, pos_valor=pos_dado
            )

        elif self.distribuicao_nome == "mensal":
            distribuicao = self.estatistica.distribuicao_mensal(
                dados, pos_time=pos_time, pos_dado=pos_dado
            )
        return distribuicao

    #
    # cria agrupamento mensais que utilizam como chave o index da distrubuicao de referencia
    # segue o mesmo padrao da distribuicao
    # {datetime.date(2021, 8, 1): {{'media': 16847562.625, 'qty': 8,
    #                               0: {'key': 0, 'tamanho': 22, 'frequencia': 0.039927, 'frequencia_acu': 0.039927, 'media': 1720097.909,
    #                                   'variancia': 212528085161.229, 'desvio': 461007.684, 'variacao': -0.922934, 'desvio_relativo': 0.268012,
    #                                   'maximo': 2142614, 'minimo': 1001000}...
    #                               }
    # }

    @staticmethod
    def agrupamento_temporal(
        dados, distribuicao, periodo_tipo="mensal", pos_time=0, pos_dado=1, previsao=1
    ):
        agrupamento = {}
        i = 0
        k = 0

        data_lista = []
        for D1 in dados:
            data = D1[pos_time]
            if periodo_tipo == "mensal":
                ano = data.year
                mes = data.month
                data_index = datetime(year=ano, month=mes, day=1).date()
                if data_index not in data_lista:
                    data_lista.append(data_index)

            elif periodo_tipo == "bimestre":
                ano = data.year
                mes = data.month
                Mes_resto = mes % 2
                if Mes_resto == 1:
                    data_index = datetime(year=ano, month=mes, day=1).date()
                else:
                    mes1 = mes - 1
                    data_index = datetime(year=ano, month=mes1, day=1).date()

                if data_index not in data_lista:
                    data_lista.append(data_index)

            elif periodo_tipo == "quinzena":
                ano = data.year
                mes = data.month
                dia = data.day
                if dia < 16:
                    data_index = datetime(year=ano, month=mes, day=1).date()
                else:
                    data_index = datetime(year=ano, month=mes, day=16).date()

                if data_index not in data_lista:
                    data_lista.append(data_index)

            elif periodo_tipo == "diario":
                data_index = data.strftime("%Y-%m-%d")
                if data not in data_lista:
                    data_lista.append(data)

            i += 1
            valor = D1[pos_dado]

            # encontra a faixa a qual pertence o dado
            for n in distribuicao:
                if "maximo" in distribuicao[n]:
                    maximo = distribuicao[n]["maximo"]
                    minimo = distribuicao[n]["minimo"]

                    if minimo <= valor <= maximo:
                        k += 1

                        if data_index in agrupamento:
                            if n in agrupamento[data_index]["lista"]:
                                agrupamento[data_index]["lista"][n].append(valor)
                            else:
                                agrupamento[data_index]["lista"].update({n: [valor]})
                        else:
                            agrupamento[data_index] = {"lista": {n: [valor]}}

        # cria a lista de indices de previsao
        # cada data ordenada corresponde a ium indice que sera utilizado do x da funcao de ajuste
        # 2020-01 -> 01
        # 2020-02 -> 02
        # ...
        # 2021-01 -> 13

        i = 0
        key_lista = {}
        data_lista = sorted(data_lista)
        for d1 in data_lista:
            key_lista[i] = d1
            i += 1

        # cria uma lista das datas que serao previstas previsao, pos o periodo dos dados
        data_last = d1

        for n_previsao in range(1, previsao + 1):
            if periodo_tipo == "mensal":
                data_forecast = data_last + relativedelta(months=n_previsao)
            elif periodo_tipo == "bimestre":
                data_forecast = data_last + relativedelta(months=n_previsao)
            elif periodo_tipo == "quinzena":
                delta_mes = n_previsao * 15 // 30
                delta_dia = 15 * n_previsao % 30
                dia15 = 0 if delta_dia == 0 else 15
                data_forecast = data_last + relativedelta(months=delta_mes, days=dia15)

            elif periodo_tipo == "diario":
                data_forecast = data_last + relativedelta(days=n_previsao)

            key_lista[i] = data_forecast
            i += 1

        # para cada data define quais faixa da distribuicao tem representacao
        # ex data 20180-04-01 -> {8: [12891963], 1: [2578393]}
        # grupo_estatistica= {'media': 7735178.0, 'qty': 2, 0: {'key': 0, 'media': 0, 'tamanho': 0, 'frequencia': 0.0},
        #                                                   1: {'key': 1, 'media': 2578393, 'tamanho': 1, 'frequencia': 0.5},
        #                                                   2: {'key': 2, 'media': 0, 'tamanho': 0, 'frequencia': 0.0},
        #                                                   3: {'key': 3, 'media': 0, 'tamanho': 0, 'frequencia': 0.0},
        #                                                   4: {'key': 4, 'media': 0, 'tamanho': 0, 'frequencia': 0.0},
        #                                                   5: {'key': 5, 'media': 0, 'tamanho': 0, 'frequencia': 0.0},
        #                                                   6: {'key': 6, 'media': 0, 'tamanho': 0, 'frequencia': 0.0},
        #                                                   7: {'key': 7, 'media': 0, 'tamanho': 0, 'frequencia': 0.0},
        #                                                   8: {'key': 8, 'media': 12891963, 'tamanho': 1, 'frequencia': 0.5}}

        for data_grupo in agrupamento:
            grupo = agrupamento[data_grupo]["lista"]
            qty_total = 0
            soma = 0
            for n_x in grupo:
                qty_total += len(grupo[n_x])
                soma += sum(grupo[n_x])
            media = soma / qty_total
            grupo_estatistica = {"media": media, "qty": qty_total}
            for m in distribuicao:
                if m in grupo:
                    media_m = sum(grupo[m])
                    qty = len(grupo[m])
                else:
                    media_m = 0
                    qty = 0

                frequencia = qty / qty_total
                grupo_estatistica.update(
                    {
                        m: {
                            "key": m,
                            "media": media_m,
                            "tamanho": qty,
                            "frequencia": frequencia,
                        }
                    }
                )

            agrupamento[data_grupo] = grupo_estatistica

        # ordena por data
        data_ordem_lista = sorted(agrupamento.keys())
        agrupamento_ordem = {}
        for data_x in data_ordem_lista:
            agrupamento_ordem[data_x] = agrupamento[data_x]

        return agrupamento_ordem, key_lista

    # faz um ajuste linear para cada chave de distribuicao agrupadapa
    # coleta a mesa chave para todas as datas
    # faz a regressao linear
    # faz a previsão desta chave
    # volta no loop para as demais chaves

    @staticmethod
    def ajuste_linear(
        distribuicao,
        agrupamento,
        data_key_lista,
        periodo=0,
        inferencia=None,
        inferencia_ref=0,
        acumulador=False,
    ):

        distribuicao_teorica = {}

        n_data_max = len(agrupamento.keys()) - 1

        # recolhe todas os valores da mesma faixa
        for n in distribuicao:
            # coleta os valores a chave n e cria as listas de dados
            i_lista = []
            valor_lista = []
            valor_real_lista = []
            frequencia_lista = []
            tamanho_lista = []
            i = 0

            # n_data corresponde ao indice da data
            for n_data in data_key_lista:
                i_lista2 = [ik for ik in range(min(periodo, n_data + 1))]
                data_grupo = data_key_lista[n_data]
                # faz os ajuste quanto a data futura não chega
                if int(n_data) <= n_data_max:

                    grupo = agrupamento[data_grupo]

                    i_lista.append(i)
                    valor_lista.append(grupo[n]["media"])

                    if grupo[n]["media"] != 0:
                        valor_real_lista.append(grupo[n]["media"])

                    frequencia_lista.append(grupo[n]["frequencia"])
                    tamanho_lista.append(grupo[n]["tamanho"])

                    # restringe o tamanho do vetor que sera ajustado para o periodo > 0
                    if periodo > 0:
                        if len(i_lista) > periodo:
                            del i_lista[0]

                        if len(valor_lista) > periodo:
                            del valor_lista[0]

                        if len(frequencia_lista) > periodo:
                            del frequencia_lista[0]

                        if len(tamanho_lista) > periodo:
                            del tamanho_lista[0]

                    i += 1

                    # acumulo historico de cada faixa da distribuicao
                    if n_data not in distribuicao_teorica:
                        distribuicao_teorica[n_data] = {}

                        distribuicao_teorica[n_data][n] = {
                            "i": n_data,
                            "periodo": periodo,
                            "valor": sum(valor_real_lista),
                            "media_real": sum(valor_real_lista) / len(valor_real_lista)
                            if len(valor_real_lista) > 0
                            else 0,
                        }
                    elif (
                        n_data in distribuicao_teorica
                        and n in distribuicao_teorica[n_data]
                    ):
                        distribuicao_teorica[n_data][n].update(
                            {
                                "i": n_data,
                                "periodo": periodo,
                                "valor": sum(valor_real_lista),
                                "media_real": sum(valor_real_lista)
                                / len(valor_real_lista)
                                if len(valor_real_lista) > 0
                                else 0,
                            }
                        )
                    # preenche a data que ja foi prevista
                    elif (
                        n_data in distribuicao_teorica
                        and n not in distribuicao_teorica[n_data]
                    ):
                        distribuicao_teorica[n_data][n] = {
                            "i": n_data,
                            "periodo": periodo,
                            "valor": sum(valor_real_lista),
                            "media_real": sum(valor_real_lista) / len(valor_real_lista)
                            if len(valor_real_lista) > 0
                            else 0,
                        }

                    # cria as faviaveis de ajuste
                    d = {
                        "i": i_lista2,
                        "valor": valor_lista,
                        "frequencia": frequencia_lista,
                        "tamanho": tamanho_lista,
                    }

                    dataframe = pd.DataFrame(data=d)
                    X = dataframe["i"].values.reshape(-1, 1)
                    Y_media_data = dataframe["valor"].values.reshape(-1, 1)
                    Y_frequencia_data = dataframe["frequencia"].values.reshape(-1, 1)
                    Y_tamanho_data = dataframe["tamanho"].values.reshape(-1, 1)

                    # faz a regressao linear
                    modelo_media = linear_model.LinearRegression().fit(X, Y_media_data)
                    modelo_tamanho = linear_model.LinearRegression().fit(
                        X, Y_tamanho_data
                    )
                    modelo_frequencia = linear_model.LinearRegression().fit(
                        X, Y_frequencia_data
                    )

                    n_max = len(agrupamento.keys()) + 1
                    n_previsao = n_data + 1
                    previsao_media = modelo_media.predict([[n_max]])
                    previsao_tamanho = modelo_tamanho.predict([[n_max]])
                    previsao_frequencia = modelo_frequencia.predict([[n_max]])

                    # identifica o limite maximo, minimo ou nulo para uma previsao
                    # assim, não ocorrem discrepancias de previsões esdruxulas

                    if inferencia == "max" or inferencia == 1:
                        previsao_media = max(previsao_media[-1][0], 0)
                        previsao_tamanho = max(previsao_tamanho[-1][0], inferencia_ref)
                        previsao_frequencia = max(previsao_frequencia[-1][0], 0)

                    elif inferencia == "min" or inferencia == -1:
                        previsao_media = min(previsao_media[-1][0], 0)
                        previsao_tamanho = min(previsao_tamanho[-1][0], inferencia_ref)
                        previsao_frequencia = max(previsao_frequencia[-1][0], 0)
                    else:
                        previsao_media = previsao_media[-1][0]
                        previsao_tamanho = previsao_tamanho[-1][0]
                        previsao_frequencia = previsao_frequencia[-1][0]

                    if acumulador:
                        forecast = (
                            sum(valor_real_lista) + previsao_media * previsao_tamanho
                        )
                    else:
                        forecast = previsao_media * previsao_tamanho

                    if n_previsao not in distribuicao_teorica:
                        distribuicao_teorica[n_previsao] = {}

                        distribuicao_teorica[n_previsao][n] = {
                            "i": n_previsao,
                            "media": previsao_media,
                            "tamanho": previsao_tamanho,
                            "frequencia": previsao_frequencia,
                            "forecast": forecast,
                        }

                    elif (
                        n_previsao in distribuicao_teorica
                        and n in distribuicao_teorica[n_previsao]
                    ):
                        distribuicao_teorica[n_previsao][n].update(
                            {
                                "i": n_previsao,
                                "media": previsao_media,
                                "tamanho": previsao_tamanho,
                                "frequencia": previsao_frequencia,
                                "forecast": forecast,
                            }
                        )
                    elif (
                        n_previsao in distribuicao_teorica
                        and n not in distribuicao_teorica[n_previsao]
                    ):
                        distribuicao_teorica[n_previsao][n] = {
                            "i": n_previsao,
                            "media": previsao_media,
                            "tamanho": previsao_tamanho,
                            "frequencia": previsao_frequencia,
                            "forecast": forecast,
                        }

                ########################################################################################################
                # apenas previsao
                else:  # if int(n_data) <= n_data_max:
                    n_previsao_regressao = n_data + 1
                    n_previsao = periodo
                    previsao_media = modelo_media.predict([[n_previsao_regressao]])
                    previsao_tamanho = modelo_tamanho.predict([[n_previsao_regressao]])
                    previsao_frequencia = modelo_frequencia.predict(
                        [[n_previsao_regressao]]
                    )

                    # identifica o limite maximo, minimo ou nulo para uma previsao
                    # assim, não ocorrem discrepancias de previsões esdruxulas
                    if inferencia == "max" or inferencia == 1:
                        previsao_media = max(previsao_media[-1][0], 0)
                        previsao_tamanho = max(previsao_tamanho[-1][0], inferencia_ref)
                        previsao_frequencia = max(previsao_frequencia[-1][0], 0)

                    elif inferencia == "min" or inferencia == -1:
                        previsao_media = min(previsao_media[-1][0], 0)
                        previsao_tamanho = min(previsao_tamanho[-1][0], inferencia_ref)
                        previsao_frequencia = max(previsao_frequencia[-1][0], 0)
                    else:
                        previsao_media = previsao_media[-1][0]
                        previsao_tamanho = previsao_tamanho[-1][0]
                        previsao_frequencia = previsao_frequencia[-1][0]

                    if acumulador:
                        forecast = (
                            sum(valor_real_lista) + previsao_media * previsao_tamanho
                        )
                    else:
                        forecast = previsao_media * previsao_tamanho

                    valor_real_lista.append(previsao_media * previsao_tamanho)

                    if n_previsao not in distribuicao_teorica:
                        distribuicao_teorica[n_previsao] = {}
                        distribuicao_teorica[n_previsao][n] = {
                            "i": n_previsao,
                            "media": previsao_media,
                            "tamanho": previsao_tamanho,
                            "frequencia": previsao_frequencia,
                            "forecast": forecast,
                        }

                    elif (
                        n_previsao in distribuicao_teorica
                        and n in distribuicao_teorica[n_previsao]
                    ):
                        distribuicao_teorica[n_previsao][n].update(
                            {
                                "i": n_previsao,
                                "media": previsao_media,
                                "tamanho": previsao_tamanho,
                                "frequencia": previsao_frequencia,
                                "forecast": forecast,
                            }
                        )

                    elif (
                        n_previsao in distribuicao_teorica
                        and n not in distribuicao_teorica[n_previsao]
                    ):
                        distribuicao_teorica[n_previsao][n] = {
                            "i": n_previsao,
                            "media": previsao_media,
                            "tamanho": previsao_tamanho,
                            "frequencia": previsao_frequencia,
                            "forecast": forecast,
                        }

        vetor_forecast = {}
        for n_data_x in distribuicao_teorica:
            forecast = 0
            forecast_media = 0
            qty = 0
            valor = 0
            if data_key_lista.get(n_data_x):

                for n_faixa in distribuicao_teorica[n_data_x]:
                    dados_faixa = distribuicao_teorica[n_data_x][n_faixa]

                    qty_n = dados_faixa.get("tamanho", 0)
                    frequencia = dados_faixa.get("frequencia", 0)
                    media = dados_faixa.get("media", 0)
                    forecast_faixa = dados_faixa.get("forecast", 0)
                    forecast_media += media * frequencia

                    valor += dados_faixa.get("valor", 0)
                    qty += qty_n
                    forecast += forecast_faixa

                erro_p = (valor - forecast) / valor if valor != 0 else 1

                data_x = data_key_lista[n_data_x]

                vetor_forecast[n_data_x] = {
                    "n": n_data_x,
                    "data": data_x,
                    "qty": qty if qty else None,
                    "valor": valor if qty else None,
                    "forecast": forecast,
                    "erro_abs": valor - forecast if qty else None,
                    "erro_p": erro_p if qty else 0,
                    "forecast_media": forecast_media,
                }

        return distribuicao_teorica, vetor_forecast

    @staticmethod
    def ajuste_media(
        distribuicao,
        agrupamento,
        data_key_lista,
        periodo=0,
        inferencia=None,
        inferencia_ref=0,
        derived_fit=False,
    ):

        distribuicao_teorica = {}

        # data maxima que contem dados historicos
        # n_data_max = len(agrupamento.keys()) - 1

        # recolhe todas os valores da mesma faixa
        # n corresponde a faixa da distribuicao geral
        # distribuicao_teorica = {n: {n_data_0: {previsao, dado_real}
        #                             n_data_1: {pprevisao, dado_real}
        #                             n_data_2: {previsao, dado_real}},
        #                         n+1: {n_data_0: {previsao, dado_real}
        #                               n_data_1: {pprevisao, dado_real}
        #                               n_data_2: {previsao, dado_real}}
        #                           }
        for n in distribuicao:
            # coleta os valores a chave n e cria as listas de dados
            i_lista = []
            valor_lista = []
            valor_real_lista = []
            frequencia_lista = []
            tamanho_lista = []

            i = 0

            # vai calcular todas as previsoes para os valores da faixa n da distribuicao

            # n_data corresponde ao indice da data
            for n_data in data_key_lista:
                qty_real = 0

                data_grupo = data_key_lista[n_data]

                # faz os ajuste até a data maxima da lista de agrupamentos
                if data_grupo in agrupamento:

                    grupo = agrupamento[data_grupo]

                    valor = grupo[n][
                        "media"
                    ]  # coleta o valor que sera usado na previsao
                    qty_real += grupo[n]["tamanho"]
                    i_lista.append(i)
                    valor_lista.append(grupo[n]["media"])

                    if grupo[n]["media"] != 0:
                        valor_real_lista.append(grupo[n]["media"])

                    frequencia_lista.append(grupo[n]["frequencia"])
                    tamanho_lista.append(grupo[n]["tamanho"])

                    # restringe o tamanho do vetor que sera ajustado para o periodo > 0
                    # se o periodo por um valor a lista de treino sera uma lista de tamanho = periodo
                    # apenas as lista de treinamento são reconfiguradas  a lista valor_real_sempre cresce
                    if periodo > 0:
                        if len(i_lista) > periodo:
                            del i_lista[0]

                        if len(valor_lista) > periodo:
                            del valor_lista[0]

                        if len(frequencia_lista) > periodo:
                            del frequencia_lista[0]

                        if len(tamanho_lista) > periodo:
                            del tamanho_lista[0]

                    i += 1

                    taxa_qty_lista = []
                    d1 = tamanho_lista[0]
                    taxa_qty = 0

                    if derived_fit and len(tamanho_lista) > 1:
                        for n_d2 in range(1, len(tamanho_lista)):
                            d2 = tamanho_lista[n_d2]
                            tx = d2 - d1
                            d1 = d2
                            taxa_qty_lista.append(tx)

                        taxa_qty_desvio = (
                            st.stdev(taxa_qty_lista) if len(taxa_qty_lista) > 1 else 0
                        )

                        taxa_qty = st.mean(taxa_qty_lista)
                        desvio_p = taxa_qty_desvio / taxa_qty if taxa_qty != 0 else 0

                        taxa_qty = taxa_qty * desvio_p

                    # adiciona os valorer reais na previsão que é realizada mais adiante
                    # # com esta adicão fica a acuracia pode ser calculada
                    if n_data not in distribuicao_teorica:
                        distribuicao_teorica[n_data] = {}

                        distribuicao_teorica[n_data][n] = {
                            "n_data": n_data,
                            "n_faixa": n,
                            "periodo": periodo,
                            "valor": valor,
                            "data": data_grupo,
                            "qty_real": qty_real,
                            "media_real": sum(valor_real_lista) / len(valor_real_lista)
                            if len(valor_real_lista) > 0
                            else 0,
                            "only_forecast": False,
                        }
                    elif (
                        n_data in distribuicao_teorica
                        and n in distribuicao_teorica[n_data]
                    ):
                        distribuicao_teorica[n_data][n].update(
                            {
                                "n_data": n_data,
                                "n_faixa": n,
                                "periodo": periodo,
                                "data": data_grupo,
                                "valor": valor,
                                "qty_real": qty_real,
                                "media_real": sum(valor_real_lista)
                                / len(valor_real_lista)
                                if len(valor_real_lista) > 0
                                else 0,
                                "only_forecast": False,
                            }
                        )
                    # preenche a data que ja foi prevista
                    elif (
                        n_data in distribuicao_teorica
                        and n not in distribuicao_teorica[n_data]
                    ):
                        distribuicao_teorica[n_data][n] = {
                            "n_data": n_data,
                            "n_faixa": n,
                            "periodo": periodo,
                            "data": data_grupo,
                            "valor": valor,
                            "qty_real": qty_real,
                            "media_real": sum(valor_real_lista) / len(valor_real_lista)
                            if len(valor_real_lista) > 0
                            else 0,
                            "only_forecast": False,
                        }

                    # calculo da pprevisão baseada na média
                    # 1/3 ajuste

                    modelo_media = st.mean(
                        valor_lista
                    )  # linear_model.LinearRegression().fit(X, Y_media_data)
                    modelo_tamanho = st.mean(
                        tamanho_lista
                    )  # linear_model.LinearRegression().fit(X, Y_tamanho_data)
                    modelo_frequencia = st.mean(
                        frequencia_lista
                    )  # linear_model.LinearRegression().fit(X, Y_frequencia_data)

                    # 2/3 previsao
                    n_previsao = n_data + 1
                    previsao_media = modelo_media  # .predict([[n_previsao]])

                    previsao_tamanho = (
                        modelo_tamanho + taxa_qty
                    )  # .predict([[n_previsao]])

                    previsao_frequencia = modelo_frequencia  # .predict([[n_previsao]])

                    # identifica o limite maximo, minimo ou nulo para uma previsao
                    # assim, não ocorrem discrepancias de previsões esdruxulas

                    if inferencia == "max" or inferencia == 1:
                        previsao_media = previsao_media
                        previsao_tamanho = max(previsao_tamanho, inferencia_ref)
                        previsao_frequencia = max(previsao_frequencia, 0)

                    elif inferencia == "min" or inferencia == -1:
                        previsao_media = previsao_media
                        previsao_tamanho = min(previsao_tamanho, inferencia_ref)
                        previsao_frequencia = max(previsao_frequencia, 0)

                    forecast = previsao_media * previsao_tamanho

                    if n_previsao not in distribuicao_teorica:
                        distribuicao_teorica[n_previsao] = {}

                        distribuicao_teorica[n_previsao][n] = {
                            "n_data": n_previsao,
                            "n_faixa": n,
                            "media": previsao_media,
                            "qty": previsao_tamanho,
                            "frequencia": previsao_frequencia,
                            "forecast": forecast,
                            "taxa_qty": taxa_qty,
                            "only_forecast": False,
                        }

                    elif (
                        n_previsao in distribuicao_teorica
                        and n in distribuicao_teorica[n_previsao]
                    ):
                        distribuicao_teorica[n_previsao][n].update(
                            {
                                "n_data": n_previsao,
                                "n_faixa": n,
                                "media": previsao_media,
                                "qty": previsao_tamanho,
                                "frequencia": previsao_frequencia,
                                "forecast": forecast,
                                "taxa_qty": taxa_qty,
                                "only_forecast": False,
                            }
                        )
                    elif (
                        n_previsao in distribuicao_teorica
                        and n not in distribuicao_teorica[n_previsao]
                    ):
                        distribuicao_teorica[n_previsao][n] = {
                            "n_data": n_previsao,
                            "n_faixa": n,
                            "media": previsao_media,
                            "qty": previsao_tamanho,
                            "frequencia": previsao_frequencia,
                            "forecast": forecast,
                            "taxa_qty": taxa_qty,
                            "only_forecast": False,
                        }
                    # print(tamanho_lista, modelo_tamanho, previsao_tamanho, valor_lista,modelo_media, frequencia_lista, modelo_frequencia)
                    # print(n_data, n, distribuicao_teorica[n_data][n])
                ########################################################################################################
                # apenas previsao
                else:  # if int(n_data) <= n_data_max:
                    n_previsao = n_data
                    previsao_media = modelo_media + 0  # .predict([[n_previsao]])
                    previsao_tamanho = (
                        modelo_tamanho + taxa_qty
                    )  # .predict([[n_previsao]])
                    previsao_frequencia = modelo_frequencia  # .predict([[n_previsao]])

                    # identifica o limite maximo, minimo ou nulo para uma previsao
                    # assim, não ocorrem discrepancias de previsões esdruxulas
                    if inferencia == "max" or inferencia == 1:
                        previsao_media = max(previsao_media, 0)
                        previsao_tamanho = max(previsao_tamanho, inferencia_ref)
                        previsao_frequencia = max(previsao_frequencia, 0)

                    elif inferencia == "min" or inferencia == -1:
                        previsao_media = min(previsao_media, 0)
                        previsao_tamanho = min(previsao_tamanho[-1][0], inferencia_ref)
                        previsao_frequencia = max(previsao_frequencia[-1][0], 0)

                    forecast = previsao_media * previsao_tamanho

                    valor_real_lista.append(previsao_media * previsao_tamanho)

                    if n_previsao not in distribuicao_teorica:
                        distribuicao_teorica[n_previsao] = {}
                        distribuicao_teorica[n_previsao][n] = {
                            "n_data": n_previsao,
                            "n_faixa": n,
                            "data": data_grupo,
                            "media": previsao_media,
                            "qty": previsao_tamanho,
                            "frequencia": previsao_frequencia,
                            "forecast": forecast,
                            "taxa_qty": taxa_qty,
                            "only_forecast": True,
                        }

                    elif (
                        n_previsao in distribuicao_teorica
                        and n in distribuicao_teorica[n_previsao]
                    ):
                        distribuicao_teorica[n_previsao][n].update(
                            {
                                "n_data": n_previsao,
                                "n_faixa": n,
                                "data": data_grupo,
                                "media": previsao_media,
                                "qty": previsao_tamanho,
                                "frequencia": previsao_frequencia,
                                "forecast": forecast,
                                "taxa_qty": taxa_qty,
                                "only_forecast": True,
                            }
                        )

                    elif (
                        n_previsao in distribuicao_teorica
                        and n not in distribuicao_teorica[n_previsao]
                    ):
                        distribuicao_teorica[n_previsao][n] = {
                            "n_data": n_previsao,
                            "n_faixa": n,
                            "data": data_grupo,
                            "media": previsao_media,
                            "qty": previsao_tamanho,
                            "frequencia": previsao_frequencia,
                            "forecast": forecast,
                            "taxa_qty": taxa_qty,
                            "only_forecast": True,
                        }

        vetor_forecast = {}
        for n_data_x in distribuicao_teorica:
            forecast = 0
            forecast_media = 0
            qty = 0
            qty_real = 0
            valor = 0
            if data_key_lista.get(n_data_x):

                for n_faixa in distribuicao_teorica[n_data_x]:
                    dados_faixa = distribuicao_teorica[n_data_x][n_faixa]

                    qty_n = dados_faixa.get("qty", 0)
                    qty_real_n = dados_faixa.get("qty_real", 0)
                    frequencia = dados_faixa.get("frequencia", 0)
                    media = dados_faixa.get("media", 0)
                    forecast_faixa = dados_faixa.get("forecast", 0)
                    forecast_media += media * frequencia

                    only_forecast = dados_faixa["only_forecast"]

                    valor += dados_faixa.get("valor", 0)
                    qty += qty_n
                    qty_real += qty_real_n
                    forecast += forecast_faixa

                erro_p = (valor - forecast) / valor if valor != 0 else 1

                data_x = data_key_lista[n_data_x]

                vetor_forecast[n_data_x] = {
                    "n": n_data_x,
                    "data": data_x,
                    "qty": qty if qty else None,
                    "qty_real": qty_real if qty_real else None,
                    "valor": valor if qty else None,
                    "forecast": forecast,
                    "erro_abs": valor - forecast if qty else None,
                    "erro_p": erro_p if qty else 0,
                    "forecast_media": forecast_media,
                    "only_forecast": only_forecast,
                }

        return distribuicao_teorica, vetor_forecast

    @staticmethod
    def forecast_media(dados_dicionario, periodo=3, formato="index"):

        dados_dicionario = sorted(dados_dicionario, key=lambda k: k["data"])
        classe_lista = []
        for dado_x in dados_dicionario:
            classe_lista.extend(list(dado_x.keys()))

        classe_lista = list(set(classe_lista))
        if "data" in classe_lista:
            classe_lista.remove("data")

        valor_lista = {}
        media_movel_lista = {}
        forecast_media_movel = {}
        for dado_x in dados_dicionario:
            data = dado_x["data"]
            media_movel_lista[data] = {}
            for classe in classe_lista:
                if classe != "data":
                    valor_classe = dado_x[classe] if classe in dado_x else 0.0

                    if classe in valor_lista:
                        if len(valor_lista[classe]) >= periodo:
                            valor_lista[classe] = valor_lista[classe][1:]
                            valor_lista[classe].append(valor_classe)
                        else:
                            valor_lista[classe].append(valor_classe)
                    else:
                        valor_lista[classe] = [valor_classe]

                    media = st.mean(valor_lista[classe])
                    erro = (
                        (valor_classe - media) / valor_classe
                        if valor_classe != 0
                        else 0
                    )
                    media_movel_lista[data][classe] = {
                        "value": valor_classe,
                        "fit": media,
                        "error": erro,
                    }

        # extrapolacao da media movel por mais n_periodos
        for i in range(1, periodo + 1, 1):
            data_forecast = data + relativedelta(months=i)
            forecast_media_movel[i] = {}
            forecast_media_movel[i]["data"] = data_forecast

            for classe in classe_lista:
                valor_classe = st.mean(valor_lista[classe])
                if classe in valor_lista:
                    if len(valor_lista[classe]) >= periodo:
                        valor_lista[classe] = valor_lista[classe][1:]
                        valor_lista[classe].append(valor_classe)
                    else:
                        valor_lista[classe].append(valor_classe)
                else:
                    valor_lista[classe] = [valor_classe]

                forecast_media_movel[i][classe] = valor_classe

        # chave ordenada por data
        if formato == "data":
            forecast_media_data = {}
            for i in forecast_media_movel:
                forecast_media_data[
                    forecast_media_movel[i]["data"]
                ] = forecast_media_movel[i]
            forecast_media_movel = forecast_media_data

        return media_movel_lista, forecast_media_movel


#
if __name__ == "__main__":
    #################################################################
    # leitura e tratamento de dados
    File = "d:/py/reator_matematico/.dados/Histórico desembolso_all.csv"
    read_dados = Read_CSV_X(file=File)
    dados_brutos = read_dados.load_csv()
    g = TD_Vector_Machine()
    dados = read_dados.filtro_dados(
        dados_brutos, Pos_lista=(9, 3), Tipo_lista=(("date", "%d/%m/%Y"), "int")
    )

    # df = pd.DataFrame(dados, columns=['data', 'valor'])
    # df.to_excel('dados.xlsx')

    # print(dados)

    # z1, z2, e1 = g.deconvolucao_estatistica_temporal(dados, pos_time=0, pos_dado=1, periodo=5, previsao=2,
    #                                                  metodo='media',
    #                                                  inferencia=0,
    #                                                  inferencia_ref=0,
    #                                                  acumulador=False)
    #
    z1, z2, e1 = g.training_TD_vector_machine(
        dados,
        periodo_tipo="quinzena",
        pos_time=0,
        pos_dado=1,
        periodo_max=10,
        previsao_max=1,
        metodo="media",
        inferencia=0,
        inferencia_ref=0,
    )

    df_forecast = pd.DataFrame(z2.values())
    print(df_forecast.head())
    print(e1)
    df_forecast.to_excel("teste_TD.xlsx")
