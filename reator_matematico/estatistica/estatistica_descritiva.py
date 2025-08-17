import statistics

###############################################################################
#
# classe para caolculo de toda a estatitica de um vetor de numeros reais
#
###############################################################################


class EstatisticaDescritiva(object):
    def __init__(self):
        self.n_round = 3
        self.n_round3 = 4
        self.n_round5 = 6

    ################################################################################################
    #
    # faz o calculo do vetor ananlise estatistica completa para um vetor de dados
    # vetor_teste = [2, 5, 6.9, 4, 1, 9, 5, 9, 2, 6.1, 6.9, 9, 4, 3, 5, 7, 9, 9, 9, 9, 9, 9, 9]
    # r= estatistica_descritiva(vetor_teste)
    #
    #################################################################################################

    def estatistica_descritiva(self, vetor, n_passo=100):
        n = len(vetor)

        # calculo da distribuicao
        distribuicao_vetor = self.distribuicao(vetor, n_passo)

        # calculo da media
        media = statistics.mean(vetor)

        # calculo da mediana
        maximo = max(vetor)
        minimo = min(vetor)
        mediana = (maximo + minimo) / 2

        # calculo da moda
        moda_vetor = self.moda(distribuicao_vetor)
        moda_valor = moda_vetor["moda"]

        moda_frequencia = moda_vetor["frequencia"]

        # caloculo da mediadas de dispercao
        desvio = statistics.stdev(vetor) if len(vetor) > 1 else 0
        assimetria_valor = self.assimetria(vetor, media, desvio)
        curtose_valor = self.curtose(vetor, media, desvio)

        # calculo da extratificacao da media (acime e baixo )
        Up_Down = self.separa_up_down(vetor, media)
        Up_lista = Up_Down["up"]
        Down_lista = Up_Down["down"]
        frequencia_up = len(Up_lista) / max(n, 1)
        frequencia_down = len(Down_lista) / max(n, 1)

        media_up = statistics.mean(Up_lista) if len(Up_lista) > 0 else 0
        desvio_up = statistics.stdev(Up_lista) if len(Up_lista) > 1 else 0

        media_down = statistics.mean(Down_lista) if len(Down_lista) > 0 else 0
        desvio_down = statistics.stdev(Down_lista) if len(Down_lista) > 1 else 0

        valor_faixa = []
        for v in vetor:
            if v >= media_down and v <= media_up:
                valor_faixa.append(v)

        frequencia_faixa = len(valor_faixa) / max(n, 1)

        # caculo do sharpe
        if desvio == 0.0:
            sharpe = 0.0
        else:
            sharpe = media / desvio

        return {  #'distribuicao': distribuicao_vetor,
            "media": round(media, self.n_round),  # ok
            "mediana": round(mediana, self.n_round),  # ok
            "moda": round(moda_valor, self.n_round),  # ok
            "moda_frequencia": round(moda_frequencia, self.n_round),  # ok
            "media_max": round(media_up, self.n_round),
            "media_min": round(media_down, self.n_round),
            "soma": sum(vetor),
            "n": n,
            "frequencia_media": frequencia_faixa,
            "frequencia_max": round(frequencia_up, self.n_round),
            "frequencia_min": round(frequencia_down, self.n_round),
            "desvio_max": round(desvio_up, self.n_round),
            "desvio_min": round(desvio_down, self.n_round),
            "desvio": round(desvio, self.n_round),
            "assimetria": round(assimetria_valor, self.n_round3),
            "curtose": round(curtose_valor, self.n_round),
            "sharpe": round(sharpe, self.n_round3),
        }

    #####################################################################################
    #                                                                                   #
    # calculo individual de cada propriedade estatistica                                #
    # das propriedades media, mediana, moda, media_up media_down                        #
    # nome ={media, mediana, moda, media_up, media_down, media_up_dow,                  #
    #        desvio, assimetria, curtose, sharpe}                                       #
    #                                                                                   #
    #####################################################################################

    def estatistica_descritiva_propriedade(self, vetor, nome):
        n = len(vetor)
        valor = {}

        # calculo da media
        if nome == "media":
            valor[nome] = round(statistics.mean(vetor), self.n_round)

        # calculo da mediana
        elif nome == "mediana":
            maximo = max(vetor)
            minimo = min(vetor)
            valor[nome] = round((maximo + minimo) / 2, self.n_round)

        # calculo da moda
        elif nome == "moda" or nome == "frequencia_moda":
            n_passo = 100
            # calculo da distribuicao
            distribuicao_vetor = self.distribuicao(vetor, n_passo)
            moda_vetor = self.moda(distribuicao_vetor)
            valor["moda"] = round(moda_vetor["moda"], self.n_round)
            valor["frequencia_moda"] = round(moda_vetor["frequencia"], self.n_round3)

        # calculo da extratificacao da media (acime e baixo )
        elif nome == "media_max" or nome == "frequencia_max" or nome == "desvio_max":
            media = statistics.mean(vetor)
            Up_Down = self.separa_up_down(vetor, media)
            Up_lista = Up_Down["up"]
            valor["desvio_max"] = round(len(Up_lista) / n, self.n_round)
            valor["frequencia_max"] = round(len(Up_lista) / n, self.n_round3)
            valor["media_max"] = round(statistics.mean(Up_lista), self.n_round)

        elif nome == "media_max_lista":
            media = statistics.mean(vetor)
            Up_Down = self.separa_up_down(vetor, media)
            Up_lista = Up_Down["up"]
            valor["media_max_lista"] = {
                "media": round(statistics.mean(Up_lista), self.n_round),
                "desvio": round(statistics.stdev(Up_lista), self.n_round),
                "frequencia": round(len(Up_lista) / n, self.n_round),
            }

        elif nome == "media_min" or nome == "frequencia_min" or nome == "desvio_min":
            media = statistics.mean(vetor)
            Up_Down = self.separa_up_down(vetor, media)
            Down_lista = Up_Down["down"]
            valor["desvio_min"] = round(statistics.mean(Down_lista), self.n_round)
            valor["frequencia_min"] = round(len(Down_lista) / n, self.n_round3)
            valor["media_min"] = round(statistics.mean(Down_lista), self.n_round)

        elif nome == "media_min_lista":
            media = statistics.mean(vetor)
            Up_Down = self.separa_up_down(vetor, media)
            Down_lista = Up_Down["down"]
            valor["media_min_lista"] = {
                "media": round(statistics.mean(Down_lista), self.n_round),
                "desvio": round(statistics.stdev(Down_lista), self.n_round),
                "frequencia": round(len(Down_lista) / n, self.n_round),
            }

        elif nome == "media_up_down":
            media = statistics.mean(vetor)
            Up_Down = self.separa_up_down(vetor, media)
            Up_lista = Up_Down["up"]
            Down_lista = Up_Down["down"]

            media_up = round(statistics.mean(Up_lista), self.n_round)
            media_down = round(statistics.mean(Down_lista), self.n_round)
            valor[nome] = {"media_max": media_up, "media_min": media_down}

        # calculo da mediadas de dispercao DESVIO
        elif nome == "desvio":
            valor["desvio"] = round(statistics.stdev(vetor), self.n_round)

        # calculo da mediadas de dispercao ASSIMETRIA
        elif nome == "assimetria":
            media = statistics.mean(vetor)
            desvio = statistics.stdev(vetor)
            valor[nome] = round(self.assimetria(vetor, media, desvio), self.n_round)

        # calculo da mediadas de dispercao CURTOSE
        elif nome == "curtose":
            media = statistics.mean(vetor)
            desvio = statistics.stdev(vetor)
            valor[nome] = round(self.curtose(vetor, media, desvio), self.n_round)

        # caculo do sharpe
        elif nome == "sharpe":
            media = statistics.mean(vetor)
            desvio = statistics.stdev(vetor)
            if desvio == 0.0:
                valor[nome] = 0.0
            else:
                valor[nome] = round(media / desvio, self.n_round)
        else:
            valor[nome] = {"erro10": f"rota de calculo ({nome}) inexistente"}

        return {nome: valor[nome]}

    #####################################################################################
    #                                                                                   #
    # calculo individual de cada propriedade estatistica                                #
    # das propriedades media, mediana, moda, media_up media_down                        #
    # nome ={media, mediana, moda, media_up, media_down, media_up_dow,                  #
    #        desvio, assimetria, curtose, sharpe}                                       #
    #                                                                                   #
    #####################################################################################

    def estatistica_descritiva_propriedade_lista(self, vetor, nome_lista):
        n = len(vetor)
        valor = {}
        for nome in nome_lista:
            nome = str(nome)
            # calculo da media
            if nome == "media":
                valor[nome] = round(statistics.mean(vetor), self.n_round)

            # calculo da mediana
            elif nome == "mediana":
                maximo = max(vetor)
                minimo = min(vetor)
                valor[nome] = round((maximo + minimo) / 2, self.n_round)

            # calculo da moda
            elif nome == "moda" or nome == "frequencia_moda":
                n_passo = 100
                # calculo da distribuicao
                distribuicao_vetor = self.distribuicao(vetor, n_passo)
                moda_vetor = self.moda(distribuicao_vetor)
                valor["moda"] = round(moda_vetor["moda"], self.n_round)
                valor["frequencia_moda"] = round(moda_vetor["frequencia"], self.n_round)

            # calculo da extratificacao da media (acime e baixo )
            elif (
                nome == "media_max" or nome == "frequencia_max" or nome == "desvio_max"
            ):
                media = statistics.mean(vetor)
                Up_Down = self.separa_up_down(vetor, media)
                Up_lista = Up_Down["up"]
                valor["desvio_max"] = round(len(Up_lista) / n, self.n_round)
                valor["frequencia_max"] = round(len(Up_lista) / n, self.n_round3)
                valor["media_max"] = round(statistics.mean(Up_lista), self.n_round)

            elif nome == "media_max_lista":
                media = statistics.mean(vetor)
                Up_Down = self.separa_up_down(vetor, media)
                Up_lista = Up_Down["up"]
                valor["media_max_lista"] = {
                    "media": round(statistics.mean(Up_lista), self.n_round),
                    "desvio": round(statistics.stdev(Up_lista), self.n_round),
                    "frequencia": round(len(Up_lista) / n, self.n_round),
                }

            elif (
                nome == "media_min" or nome == "frequencia_min" or nome == "desvio_min"
            ):
                media = statistics.mean(vetor)
                Up_Down = self.separa_up_down(vetor, media)
                Down_lista = Up_Down["down"]
                valor["desvio_min"] = round(statistics.mean(Down_lista), self.n_round)
                valor["frequencia_min"] = round(len(Down_lista) / n, self.n_round3)
                valor["media_min"] = round(statistics.mean(Down_lista), self.n_round)

            elif nome == "media_min_lista":
                media = statistics.mean(vetor)
                Up_Down = self.separa_up_down(vetor, media)
                Down_lista = Up_Down["down"]
                valor["media_min_lista"] = {
                    "media": round(statistics.mean(Down_lista), self.n_round),
                    "desvio": round(statistics.stdev(Down_lista), self.n_round),
                    "frequencia": round(len(Down_lista) / n, self.n_round),
                }

            # calculo da mediadas de dispercao DESVIO
            elif nome == "desvio":
                valor[nome] = round(statistics.stdev(vetor), self.n_round)

            # calculo da mediadas de dispercao ASSIMETRIA
            elif nome == "assimetria":
                media = statistics.mean(vetor)
                desvio = statistics.stdev(vetor)
                valor[nome] = round(self.assimetria(vetor, media, desvio), self.n_round)

            # calculo da mediadas de dispercao CURTOSE
            elif nome == "curtose":
                media = statistics.mean(vetor)
                desvio = statistics.stdev(vetor)
                valor[nome] = round(self.curtose(vetor, media, desvio), self.n_round)

            # caculo do sharpe
            elif nome == "sharpe":
                media = statistics.mean(vetor)
                desvio = statistics.stdev(vetor)
                if desvio == 0.0:
                    valor[nome] = 0.0
                else:
                    valor[nome] = round(media / desvio, self.n_round)
        return valor

    #####################################################################################
    #
    # calcula as propriedades de valores medios para calculo de tunel de disperssao
    # media, mediana, moda, media_up, media_down
    #####################################################################################

    def estatistica_descritiva_media4(self, vetor, centro="media"):
        n = len(vetor)
        n_passo = 100
        # calculo da distribuicao
        distribuicao_vetor = self.distribuicao(vetor, n_passo)

        # calculo da media
        media = statistics.mean(vetor)

        # calculo da mediana
        maximo = max(vetor)
        minimo = min(vetor)
        mediana = (maximo + minimo) / 2

        # calculo da moda
        moda_vetor = self.moda(distribuicao_vetor)
        moda = moda_vetor["moda"]

        # define a media central usada como referencia de extratificacao
        if centro == "media":
            centroide = media
        elif centro == "moda":
            centroide = moda
        elif centro == "mediana":
            centroide = mediana
        else:
            centroide = media

        # calculo da extratificacao da media (acime e baixo )
        Up_Down = self.separa_up_down(vetor, centroide)
        Up_lista = Up_Down["up"]
        Down_lista = Up_Down["down"]

        media_up = statistics.mean(Up_lista)
        media_down = statistics.mean(Down_lista)

        return {
            "centro": centro,
            "media": media,  # ok
            "mediana": mediana,  # ok
            "moda": moda,  # ok
            "media_max": media_up,
            "media_min": media_down,
        }

    ###################################################################################
    #
    # estrutura o dicionario de distribuicao estatistica do vetor
    # ex distribuicao={0:{'n':Int, 'frequencia':float, 'media':float, 'desvio':float
    #
    ###################################################################################
    def distribuicao_n(self, Vetor_grupo_lista, n_faixa, pos_info=0):
        vetor_lista = []
        for vetor in Vetor_grupo_lista:
            vetor_lista.append(vetor[pos_info])
        distribuicao_calculo = self.distribuicao(vetor_lista, n_faixa)
        return distribuicao_calculo

    #######################################################
    # calcula a distribuicao de um vetor de dados agrupados em
    # quantidadde de faixas ou por tamanho de faixa

    def distribuicao(self, vetor, n_faixa=200, passo_teste=0, agrupa=True):
        media_global = statistics.mean(vetor) if len(vetor) > 0 else 0

        minimo = min(vetor)
        maximo = max(vetor)

        passo = (
            max(maximo - minimo, 1) / n_faixa if passo_teste == 0 else passo_teste
        )  # define o passo da distribuição

        contador_vetor = len(vetor)

        # constroi dicionario de faixas com os elementos do vetor
        # ex ditribuicao_lista = {0:[v1, v2, ...], 1:[v10, v11, ...]}
        distribuicao_lista_random = {}

        for v in vetor:
            i = int((v - minimo) / passo)
            if i in distribuicao_lista_random:
                distribuicao_lista_random[i].append(v)
            else:
                distribuicao_lista_random[i] = [v]

        # agrupa os passos unitarios com o vizinho mais proximo
        if agrupa:
            key_orden = sorted(distribuicao_lista_random)
            distribuicao_lista_ordem = []
            distribuicao_lista = {}
            for k in key_orden:
                n1 = len(distribuicao_lista_random[k])
                n_acu = len(distribuicao_lista_ordem)
                if n_acu >= 3 and n1 == 1:
                    distribuicao_lista[k] = (
                        distribuicao_lista_random[k] + distribuicao_lista_ordem
                    )
                    distribuicao_lista_ordem = []
                elif n1 == 1:
                    distribuicao_lista_ordem = (
                        distribuicao_lista_ordem + distribuicao_lista_random[k]
                    )
                else:
                    distribuicao_lista[k] = (
                        distribuicao_lista_random[k] + distribuicao_lista_ordem
                    )
                    distribuicao_lista_ordem = []

            n_acu = len(distribuicao_lista_ordem)
            if n_acu >= 1:
                distribuicao_lista[k] = distribuicao_lista_ordem
        else:
            key_orden = sorted(distribuicao_lista_random)
            distribuicao_lista = {}
            for key in key_orden:
                distribuicao_lista[key] = distribuicao_lista_random[key]

        # calcula os valores da  distribuicao (tamanho, frequencia, media, desvio)
        distribuicao = {}
        key = 0
        freq_acu = 0
        for m in distribuicao_lista:
            lista_k = distribuicao_lista[m]
            tamanho = len(lista_k)

            if contador_vetor == 0:
                frequencia = 0.0
            else:
                frequencia = float(tamanho / contador_vetor)

            freq_acu = freq_acu + frequencia
            media = float(statistics.mean(lista_k))
            maximo = max(lista_k)
            minimo = min(lista_k)

            if tamanho == 1:
                desvio = 0.0
                variancia = 0.0
            else:
                desvio = float(statistics.stdev(lista_k))
                variancia = float(statistics.variance(lista_k))

            if media == 0.0:
                desvio_relativo = 0.0
                variacao = 0.0
            else:
                desvio_relativo = desvio / media
                variacao = (media - media_global) / media_global

            distribuicao[key] = {
                "key": key,
                "tamanho": tamanho,
                "frequencia": round(frequencia, self.n_round5),
                "frequencia_acu": round(freq_acu, self.n_round5),
                "media": round(media, self.n_round),
                "variancia": round(variancia, self.n_round),
                "desvio": round(desvio, self.n_round),
                "variacao": round(variacao, self.n_round5),
                "desvio_relativo": round(desvio_relativo, self.n_round5),
                "maximo": maximo,
                "minimo": minimo,
            }
            key = key + 1

        return distribuicao

    #####################################################
    # faz a distribuicao de valor de acordo com um
    # dicionario de classificacao

    def distribuicao_dicionario(self, vetor_dados, pos_dic=1):
        contador_vetor = len(vetor_dados)
        vetor = [x[0] for x in vetor_dados]

        media_global = statistics.mean(vetor) if len(vetor) > 0 else 0

        distribuicao_lista = {}
        for v in vetor_dados:
            valor = v[0]
            nome = v[pos_dic]
            if nome in distribuicao_lista:
                distribuicao_lista[nome].append(valor)
            else:
                distribuicao_lista[nome] = [valor]

        # calcula os valores da  distribuicao (tamanho, frequencia, media, desvio)
        distribuicao = {}
        freq_acu = 0
        for key in distribuicao_lista:
            lista_k = distribuicao_lista[key]
            tamanho = len(lista_k)

            if contador_vetor == 0:
                frequencia = 0.0
            else:
                frequencia = float(tamanho / contador_vetor)

            freq_acu = freq_acu + frequencia
            media = float(statistics.mean(lista_k))
            maximo = max(lista_k)
            minimo = min(lista_k)

            if tamanho == 1:
                desvio = 0.0
            else:
                desvio = float(statistics.stdev(lista_k))

            if media == 0.0:
                desvio_relativo = 0.0
                variacao = 0.0
            else:
                desvio_relativo = desvio / media
                variacao = (media - media_global) / media_global

            distribuicao[key] = {
                "key": key,
                "tamanho": tamanho,
                "frequencia": round(frequencia, self.n_round5),
                "frequencia_acu": round(freq_acu, self.n_round5),
                "media": round(media, self.n_round),
                "desvio": round(desvio, self.n_round),
                "variacao": round(variacao, self.n_round5),
                "desvio_relativo": round(desvio_relativo, self.n_round5),
                "maximo": maximo,
                "minimo": minimo,
            }
        return distribuicao

    #####################################################
    # calcula a distribuica dupla dos vetores v1 na posicao e v1 na posicao 2
    def distribuicao_dupla(self, v1_lista, v2_lista, n_faixa, passo_teste=0):

        max1 = max(v1_lista)
        max2 = max(v2_lista)
        maximo = max(max1, max2)

        min1 = min(v1_lista)
        min2 = min(v2_lista)
        minimo = min(min1, min2)

        media_global1 = statistics.mean(v1_lista)
        media_global2 = statistics.mean(v2_lista)

        tamanho1 = len(v1_lista)
        tamanho2 = len(v2_lista)
        tamanho_full = tamanho1 + tamanho2

        passo = (
            max(maximo - minimo, 1) / n_faixa if passo_teste == 0 else passo_teste
        )  # define o passo da distribuição

        # ------------------> CALCULA a distribuicao do vetor 1

        # constroi dicionario de faixas com os elementos do vetor
        # ex ditribuicao_lista = {0:[v1, v2, ...], 1:[v10, v11, ...]}
        distribuicao_lista_random = {}
        for v1 in v1_lista:
            i = int((v1 - minimo) / passo)
            if i in distribuicao_lista_random:
                distribuicao_lista_random[i].append(v1)
            else:
                distribuicao_lista_random[i] = [v1]

        # agrupa os passos unitarios com o vizinho mais proximo
        key_orden = sorted(distribuicao_lista_random)
        distribuicao_lista_ordem = []
        distribuicao_lista = {}
        for k in key_orden:
            n1 = len(distribuicao_lista_random[k])
            n_acu = len(distribuicao_lista_ordem)
            if n_acu >= 3 and n1 == 1:
                distribuicao_lista[k] = (
                    distribuicao_lista_random[k] + distribuicao_lista_ordem
                )
                distribuicao_lista_ordem = []
            elif n1 == 1:
                distribuicao_lista_ordem = (
                    distribuicao_lista_ordem + distribuicao_lista_random[k]
                )
            else:
                distribuicao_lista[k] = (
                    distribuicao_lista_random[k] + distribuicao_lista_ordem
                )
                distribuicao_lista_ordem = []

        n_acu = len(distribuicao_lista_ordem)
        if n_acu >= 1:
            distribuicao_lista[k] = distribuicao_lista_ordem

        # calcula os valores da  distribuicao (tamanho, frequencia, media, desvio)
        distribuicao1 = {}
        key = 0
        freq_acu = 0
        for pos in distribuicao_lista:
            lista_k = distribuicao_lista[pos]
            n = len(lista_k)
            frequencia = float(n / tamanho_full) if tamanho_full > 0 else 0
            freq_acu = freq_acu + frequencia
            media = float(statistics.mean(lista_k))
            desvio = float(statistics.stdev(lista_k)) if len(lista_k) > 1 else 0
            desvio_relativo = desvio / media if media != 0 else 0
            variacao = (
                (media - media_global1) / media_global1 if media_global1 != 0 else 0
            )

            distribuicao1[key] = {
                "key": key,
                "pos": pos,
                "n": n,
                "frequencia": round(frequencia, self.n_round5),
                "frequencia_acu": round(freq_acu, self.n_round5),
                "media": round(media, self.n_round),
                "desvio": round(desvio, self.n_round),
                "variacao": round(variacao, self.n_round5),
                "desvio_relativo": round(desvio_relativo, self.n_round5),
            }
            key = key + 1

        # ------------------> CALCULA a distribuicao do vetor 1
        # constroi dicionario de faixas com os elementos do vetor
        # ex ditribuicao_lista = {0:[v1, v2, ...], 1:[v10, v11, ...]}
        distribuicao_lista_random = {}

        for v2 in v2_lista:
            i = int((v2 - minimo) / passo)
            if i in distribuicao_lista_random:
                distribuicao_lista_random[i].append(v2)
            else:
                distribuicao_lista_random[i] = [v2]

        # agrupa os passos unitarios com o vizinho mais proximo
        key_orden = sorted(distribuicao_lista_random)
        distribuicao_lista_ordem = []
        distribuicao_lista = {}
        for k in key_orden:
            n1 = len(distribuicao_lista_random[k])
            n_acu = len(distribuicao_lista_ordem)
            if n_acu >= 3 and n1 == 1:
                distribuicao_lista[k] = (
                    distribuicao_lista_random[k] + distribuicao_lista_ordem
                )
                distribuicao_lista_ordem = []
            elif n1 == 1:
                distribuicao_lista_ordem = (
                    distribuicao_lista_ordem + distribuicao_lista_random[k]
                )
            else:
                distribuicao_lista[k] = (
                    distribuicao_lista_random[k] + distribuicao_lista_ordem
                )
                distribuicao_lista_ordem = []

        n_acu = len(distribuicao_lista_ordem)
        if n_acu >= 1:
            distribuicao_lista[k] = distribuicao_lista_ordem

        # calcula os valores da  distribuicao (tamanho, frequencia, media, desvio)
        distribuicao2 = {}
        key = 0
        freq_acu = 0
        for pos in distribuicao_lista:
            lista_k = distribuicao_lista[pos]
            n = len(lista_k)
            frequencia = float(n / tamanho_full) if tamanho_full > 0 else 0
            freq_acu = freq_acu + frequencia
            media = float(statistics.mean(lista_k))
            desvio = float(statistics.stdev(lista_k)) if len(lista_k) > 1 else 0
            desvio_relativo = desvio / media if media != 0 else 0
            variacao = (
                (media - media_global2) / media_global2 if media_global2 != 0 else 0
            )

            distribuicao2[key] = {
                "key": key,
                "pos": pos,
                "n": n,
                "frequencia": round(frequencia, self.n_round5),
                "frequencia_acu": round(freq_acu, self.n_round5),
                "media": round(media, self.n_round),
                "desvio": round(desvio, self.n_round),
                "variacao": round(variacao, self.n_round5),
                "desvio_relativo": round(desvio_relativo, self.n_round5),
            }

            key = key + 1

        return distribuicao1, distribuicao2

    ##################################################################################
    #
    # retorna a distribuição em dias da semana para o vetor = Data +valor
    # 0 = segunda e 6 = domingo
    # retorna a media, desvio, assimetra e curtose
    # frequencia e frequencia acumulada
    # e variacao  em relacao a media global
    #
    ####################################################################################

    def distribuicao_semanal(self, vetor_data_valor, pos_data=0, pos_valor=1):

        distribuicao_semanal = {}
        tamanho_total = len(vetor_data_valor)

        soma_total = 0.0
        for valor_data in vetor_data_valor:
            valor = valor_data[pos_valor]
            data = valor_data[pos_data]
            dia_semana = data.weekday()

            soma_total = soma_total + valor
            if dia_semana in distribuicao_semanal:
                distribuicao_semanal[dia_semana].append(valor)
            else:
                distribuicao_semanal[dia_semana] = [valor]

        if tamanho_total == 0:
            media_global = 0
        else:
            media_global = soma_total / tamanho_total

        distribuicao = {}
        frequencia_acu = 0.0
        for k in range(7):

            if k == 0:
                Dia = "segunda"
            elif k == 1:
                Dia = "terça"
            elif k == 2:
                Dia = "quarta"
            elif k == 3:
                Dia = "quinta"
            elif k == 4:
                Dia = "sexta"
            elif k == 5:
                Dia = "sabado"
            elif k == 6:
                Dia = "domingo"

            if k not in distribuicao_semanal:
                distribuicao_semanal[k] = []

            tamanho = len(distribuicao_semanal[k])

            if soma_total == 0:
                frequencia = 0.0
            else:
                soma_dia = sum(distribuicao_semanal[k])
                frequencia = soma_dia / soma_total

            frequencia_acu = frequencia + frequencia_acu

            media = statistics.mean(distribuicao_semanal[k]) if tamanho > 0 else 0
            desvio = statistics.stdev(distribuicao_semanal[k]) if tamanho > 1 else 0
            # assimetria_dia = self.assimetria(distribuicao_semanal[k], media, desvio) if tamanho > 1 else 0
            # curtose_dia = self.curtose(distribuicao_semanal[k], media, desvio) if tamanho > 1 else 0
            maximo = max(distribuicao_semanal[k]) if tamanho > 0 else 0
            minimo = min(distribuicao_semanal[k]) if tamanho > 0 else 0

            if media_global == 0.0:
                variacao = 0.0
                desvio_relativo = 0.0
            else:
                variacao = (media - media_global) / media_global
                desvio_relativo = desvio / media_global

            distribuicao[k] = {
                "i": k,
                "dia": Dia,
                "tamanho": tamanho,
                "frequencia": round(frequencia, self.n_round5),
                "frequencia_acu": round(frequencia_acu, self.n_round5),
                "media": round(media, self.n_round),
                "desvio": round(desvio, self.n_round),
                "desvio_relativo": round(desvio_relativo, self.n_round),
                "variacao": round(variacao, self.n_round),
                "maximo": maximo,
                "minimo": minimo,
            }

        i_pior = 0
        i_melhor = 0
        # distribuicao['resumo']={}
        for i in distribuicao:

            if (
                distribuicao[i]["media"] > 0
                and distribuicao[i]["variacao"] > distribuicao[i_melhor]["variacao"]
            ):
                i_melhor = i

            if (
                distribuicao[i]["media"] > 0
                and distribuicao[i]["variacao"] < distribuicao[i_pior]["variacao"]
            ):
                i_pior = i

        resumo = {
            "melhor_dia": distribuicao[i_melhor]["dia"],
            "media_max": distribuicao[i_melhor]["media"],
            "pior_dia": distribuicao[i_pior]["dia"],
            "media_min": distribuicao[i_pior]["media"],
        }

        distribuicao[k + 1] = resumo
        # distribuicao['resumo']=resumo
        return distribuicao

    def distribuicao_key_value(self, vetor_data_valor, pos_key=0, pos_valor=1):

        distribuicao_key = {}
        tamanho_total = len(vetor_data_valor)

        soma_total = 0.0
        for valor_data in vetor_data_valor:
            valor = valor_data[pos_valor]
            key = valor_data[pos_key]

            soma_total = soma_total + valor
            if key in distribuicao_key:
                distribuicao_key[key].append(valor)
            else:
                distribuicao_key[key] = [valor]

        if tamanho_total == 0:
            media_global = 0
        else:
            media_global = soma_total / tamanho_total

        distribuicao = {}
        frequencia_acu = 0.0
        for k in distribuicao_key.keys():

            tamanho = len(distribuicao_key[k])

            if soma_total == 0:
                frequencia = 0.0
            else:
                soma_dia = sum(distribuicao_key[k])
                frequencia = soma_dia / soma_total

            frequencia_acu = frequencia + frequencia_acu

            media = statistics.mean(distribuicao_key[k]) if tamanho > 0 else 0
            desvio = statistics.stdev(distribuicao_key[k]) if tamanho > 1 else 0
            # assimetria_dia = self.assimetria(distribuicao_semanal[k], media, desvio) if tamanho > 1 else 0
            # curtose_dia = self.curtose(distribuicao_semanal[k], media, desvio) if tamanho > 1 else 0
            maximo = max(distribuicao_key[k]) if tamanho > 0 else 0
            minimo = min(distribuicao_key[k]) if tamanho > 0 else 0

            if media_global == 0.0:
                variacao = 0.0
                desvio_relativo = 0.0
            else:
                variacao = (media - media_global) / media_global
                desvio_relativo = desvio / media_global

            distribuicao[k] = {
                "key": k,
                "tamanho": tamanho,
                "frequencia": round(frequencia, self.n_round5),
                "frequencia_acu": round(frequencia_acu, self.n_round5),
                "media": round(media, self.n_round),
                "desvio": round(desvio, self.n_round),
                "desvio_relativo": round(desvio_relativo, self.n_round),
                "variacao": round(variacao, self.n_round),
                "maximo": maximo,
                "minimo": minimo,
            }

        i_pior = 0
        i_melhor = 0
        # distribuicao['resumo']={}
        for i in distribuicao:

            if (
                    distribuicao[i]["media"] > 0
                    and distribuicao[i]["variacao"] > distribuicao[i_melhor]["variacao"]
            ):
                i_melhor = i

            if (
                    distribuicao[i]["media"] > 0
                    and distribuicao[i]["variacao"] < distribuicao[i_pior]["variacao"]
            ):
                i_pior = i

        resumo = {
            "melhor_dia": distribuicao[i_melhor]["dia"],
            "media_max": distribuicao[i_melhor]["media"],
            "pior_dia": distribuicao[i_pior]["dia"],
            "media_min": distribuicao[i_pior]["media"],
        }

        distribuicao[k + 1] = resumo
        # distribuicao['resumo']=resumo
        return distribuicao

    ##################################################################################
    #
    # retorna a distribuição em dias do mes para o vetor = Data +valor
    # 1, 2, ... 31
    # retorna a media, desvio, assimetra e curtose
    # frequencia e frequencia acumulada
    # e variacao  em relacao a media global
    #
    ####################################################################################

    def distribuicao_mensal(self, vetor_data_valor, pos_time=0, pos_dado=1):

        distribuicao_diaria = {}
        tamanho_total = len(vetor_data_valor)

        soma_total = 0.0
        for valor_data in vetor_data_valor:
            valor = valor_data[pos_dado]
            data = valor_data[pos_time]
            dia = data.day

            soma_total = soma_total + valor
            if dia in distribuicao_diaria:
                distribuicao_diaria[dia].append(valor)
            else:
                distribuicao_diaria[dia] = [valor]

        if tamanho_total == 0:
            media_global = 0
        else:
            media_global = soma_total / tamanho_total

        distribuicao = {}
        frequencia_acu = 0.0
        for k in range(1, 32):
            tamanho = len(distribuicao_diaria[k])
            if soma_total == 0:
                frequencia = 0.0
            else:
                soma_dia = sum(distribuicao_diaria[k])
                frequencia = soma_dia / soma_total

            frequencia_acu = frequencia + frequencia_acu

            media = statistics.mean(distribuicao_diaria[k])
            desvio = statistics.stdev(distribuicao_diaria[k])
            maximo = max(distribuicao_diaria[k])
            minimo = min(distribuicao_diaria[k])
            # assimetria_dia = self.assimetria(distribuicao_diaria[k], media, desvio)
            # curtose_dia = self.curtose(distribuicao_diaria[k], media, desvio)

            if media_global == 0.0 or media == 0.0:
                variacao = 0.0
                desvio_relativo = 0.0
            else:
                variacao = (media - media_global) / media_global
                desvio_relativo = desvio / media

            distribuicao[k] = {
                "dia": k,
                "tamanho": tamanho,
                "frequencia": round(frequencia, self.n_round5),
                "frequencia_acu": round(frequencia_acu, self.n_round5),
                "media": round(media, self.n_round),
                "desvio": round(desvio, self.n_round),
                "variacao": round(variacao, self.n_round5),
                "desvio_relativo": round(desvio_relativo, self.n_round5),
                "maximo": maximo,
                "minimo": minimo,
            }

        return distribuicao

    def distribuicao_mensal_amostral(self, vetor_data_valor, qty_mes):
        qty_mes = int(qty_mes)
        distribuicao_diaria = {}
        tamanho_total = len(vetor_data_valor)
        n_mes = 0
        soma_total = 0.0
        mes_old = 0
        for valor_data in vetor_data_valor:
            valor = valor_data[1]
            data = valor_data[0]
            dia = data.day

            # atualiza o contador de meses
            mes = data.month
            if mes_old == 0:
                mes_old = mes
            elif mes_old != mes:
                mes_old = mes
                n_mes = n_mes + 1
            else:
                pass
            if n_mes == qty_mes:
                # print("Interrompendo a execução da repetição.")
                break

            soma_total = soma_total + valor
            if dia in distribuicao_diaria:
                distribuicao_diaria[dia].append(valor)
            else:
                distribuicao_diaria[dia] = [valor]

        if tamanho_total == 0:
            media_global = 0
        else:
            media_global = soma_total / tamanho_total

        distribuicao = {}
        frequencia_acu = 0.0
        for k in range(1, 32):

            tamanho = len(distribuicao_diaria[k])
            if soma_total == 0:
                frequencia = 0.0
            else:
                soma_dia = sum(distribuicao_diaria[k])
                frequencia = soma_dia / soma_total

            frequencia_acu = frequencia + frequencia_acu

            media = statistics.mean(distribuicao_diaria[k])
            desvio = statistics.stdev(distribuicao_diaria[k])
            assimetria_dia = self.assimetria(distribuicao_diaria[k], media, desvio)
            curtose_dia = self.curtose(distribuicao_diaria[k], media, desvio)

            if media_global == 0.0 or media == 0.0:
                variacao = 0.0
                desvio_relativo = 0.0
            else:
                variacao = (media - media_global) / media_global
                desvio_relativo = desvio / media

            distribuicao[k] = {
                "dia": k,
                "tamanho": tamanho,
                "frequencia": round(frequencia, self.n_round5),
                "frequencia_acu": round(frequencia_acu, self.n_round5),
                "media": round(media, self.n_round),
                "desvio": round(desvio, self.n_round),
                "variacao": round(variacao, self.n_round3),
                "desvio_relativo": round(desvio_relativo, self.n_round5),
            }

        return distribuicao

    ##########################################################################
    #
    # obtem o valor da moda a partir do vetor distribuicao
    # retorno {'moda':float, 'frequencia':float}
    #
    ##########################################################################
    @staticmethod
    def moda(distribuicao):
        frequencia_moda = distribuicao[0]["frequencia"]
        k_moda = 0
        # encontra o passo da dsitribuicao com maior frequencia
        for k in distribuicao:
            if distribuicao[k]["frequencia"] > frequencia_moda:
                frequencia_moda = distribuicao[k]["frequencia"]
                k_moda = k
            valor_moda = distribuicao[k_moda]["media"]
        return {"moda": valor_moda, "frequencia": frequencia_moda}

    ############################################################
    # calcula a media ponderada pela frequencia da distribuicao
    @staticmethod
    def media_distribuicao(distribuicao):
        valor_lista = []
        # encontra o passo da dsitribuicao com maior frequencia
        for d1 in distribuicao.values():
            valor = d1["media"]
            f = d1["frequencia"]
            valor_f = valor * f
            valor_lista.append(valor_f)

        media = sum(valor_lista)
        return media

    #################################################################
    # calcula a media ponderada pela frequencia da distribuicao para

    def media_distribuicao_faixa(self, distribuicao, n_faixa):
        passo = 1 / n_faixa
        valor_lista = {}

        # encontra o passo da dsitribuicao com maior frequencia
        for d1 in distribuicao.values():
            valor = d1["media"]
            f = d1["frequencia_acu"]
            f_acu = d1["frequencia_acu"]
            n = int((f_acu - 0.0001) / passo)
            if n in valor_lista:
                valor_lista[n].append([valor, f])
            else:
                valor_lista[n] = [[valor, f]]

        media_lista = []
        for n in valor_lista:
            lista = valor_lista[n]
            media = self.media_ponderada(lista)
            media_lista.append({"n": n, "media": media})
        return media_lista

    @staticmethod
    def media_ponderada(valor_peso_lista):
        peso_lista = []
        valor_x_peso_lista = []
        for valor_peso in valor_peso_lista:
            valor_x_peso_lista.append(valor_peso[0] * valor_peso[1])
            peso_lista.append(valor_peso[1])
        media = sum(valor_x_peso_lista) / sum(peso_lista)
        return media

    ############################################################
    # calcula a media ponderada pela frequencia da distribuicao
    @staticmethod
    def frequencia_faixa_distribuicao(distribuicao, V1, V2):
        frequencia = 0
        v_min = min(V1, V2)
        v_max = max(V1, V2)
        # encontra o passo da dsitribuicao com maior frequencia
        for d1 in distribuicao.values():
            f = d1["frequencia"]
            valor = d1["media"]
            if v_min <= valor <= v_max:
                frequencia = frequencia + f
        return frequencia

    ########################################################################
    # calcula o desvio a partir da distribuição e ponderdao pela frequencia
    @staticmethod
    def desvio_distribuicao(distribuicao, media):
        valor_lista = []
        n = len(distribuicao)
        # encontra o passo da dsitribuicao com maior frequencia
        for x in distribuicao:
            d1 = distribuicao[x]
            valor = d1["media"]
            f = d1["frequencia"]
            valor_lista.append(((valor - media) ** 2) * f)

        desvio = (sum(valor_lista) ** 0.5) / n if n > 1 else 0
        return desvio

    # calcula o desvio a partir de um valor medio de referencia (media,modas , xx)
    @staticmethod
    def desvio_referencia(vetor, media_ref):
        erro_lista = []
        n = len(vetor)
        for valor in vetor:
            erro_lista.append((valor - media_ref) ** 2)
        desvio = (sum(erro_lista) ** 0.5) / (len(erro_lista) + 1) if n > 0 else 0

        return desvio

    @staticmethod
    def desvio_referencia_lista(vetor_media_lista, pos_valor=0, pos_media=1):
        erro_lista = []
        n = len(vetor_media_lista)
        for valor_media in vetor_media_lista:
            valor = valor_media[pos_valor]
            media_ref = valor_media[pos_media]
            erro_lista.append((valor - media_ref) ** 2)
        desvio = (sum(erro_lista) ** 0.5) / (len(erro_lista) + 1) if n > 0 else 0

        return desvio

    ######################################################################
    #
    # Calculo da assimetria de um vetor
    # assimetria(Vetor, Media, Desvio) = assimetria_valor
    #
    ######################################################################
    @staticmethod
    def assimetria(vetor, media, desvio):
        n = len(vetor)
        soma_momento = 0.0
        for v in vetor:
            soma_momento = soma_momento + (v - media) ** 3
            if desvio == 0.0:
                assimetria = 0.0
            elif n == 1:
                assimetria = 0.0
            else:
                assimetria = soma_momento / ((n - 1) * (desvio**3))
        return assimetria

    ###############################################################################
    #
    # Calcula a curtose populacional
    # curtose(Vetor, Media, Desvio)= curtose_valor
    #
    #################################################################################
    @staticmethod
    def curtose(vetor, media, desvio):
        n = len(vetor)
        soma_momento = 0.0
        for v in vetor:
            soma_momento = soma_momento + (v - media) ** 4

        if 0.0 == desvio:
            curtose = 0.0
        elif n == 1:
            curtose = 0.0
        else:
            curtose = soma_momento / ((n - 1) * (desvio**3))

        return curtose

    ###############################################################################
    #
    # Calcula a assimetria e curtose no mesmo processo
    # assimetria_curtose(Vetor, Media, Desvio)= {'assimetria':valor, 'curtose':valor_c
    #
    #################################################################################

    @staticmethod
    def assimetria_curtose(vetor, media, desvio):
        n = len(vetor)
        soma_momento3 = 0.0
        soma_momento4 = 0.0
        for v in vetor:
            soma_momento3 = soma_momento3 + (v - media) ** 3
            soma_momento4 = soma_momento4 + (v - media) ** 4

        if desvio == 0.0:
            assimetria = 0.0
            curtose = 0.0
        elif n == 1:
            assimetria = 0.0
            curtose = 0.0
        else:
            assimetria = soma_momento3 / ((n - 1) * (desvio**3))
            curtose = soma_momento4 / ((n - 1) * (desvio**4))

        return {"assimetria": assimetria, "curtose": curtose}

    ###############################################################################
    #
    # faz a separacao dos dados de acordo com uma media central (media, moda etc
    #
    #################################################################################
    @staticmethod
    def separa_up_down(vetor, media):
        up_lista = []
        down_lista = []
        for v in vetor:
            if v >= media:
                up_lista.append(v)

            if v <= media:
                down_lista.append(v)
        return {"up": up_lista, "down": down_lista}
