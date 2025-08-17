import warnings
warnings.simplefilter("ignore")

import numpy as np

# from reator_matematico import config
from reator_matematico import EstatisticaDescritiva

class AnaliseBivariada(object):
    def __init__(self):
        self.estatistica =EstatisticaDescritiva()


    def analise_bivariada(self,
                          Vetor_propriedade_gbi,
                          propriedade=None,
                          inferencia='continue'):

        bivariada_vetor = {}
        g_total = 0
        b_total = 0
        i = 0
        for vetor_x in Vetor_propriedade_gbi:
            g_cat_total = 0
            b_cat_total = 0
            valor_lista = []
            for valor_gbi in vetor_x:
                valor = valor_gbi[propriedade]
                gbi = valor_gbi['gbi']
                valor_lista.append(valor)

                if gbi == 1:
                    g_total += 1
                    g_cat_total += 1
                else:
                    b_total += 1
                    b_cat_total += 1

            bivariada_vetor[i] = {'god_n': g_cat_total, 'bad_n': b_cat_total, 'n': g_cat_total+b_cat_total}

            if inferencia == 'continue':
                valor_max = max(valor_lista)
                valor_minumo = min(valor_lista)
                bivariada_vetor[i].update({'maximo': valor_max, 'minimo': valor_minumo})
            i += 1

        for i, bivariada in bivariada_vetor.items():
            god_n = bivariada['god_n']
            bad_n = bivariada['bad_n']
            n = bivariada['n']
            god_p = god_n/(g_total+b_total)
            bad_p = bad_n/(g_total+b_total)

            god_p_cat = god_n / n
            bad_p_cat = bad_n / n

            woe = np.log(god_p) - np.log(bad_p)

            bivariada.update({'god_p': god_p,
                              'bad_p': bad_p,
                              'god_p_cat': god_p_cat,
                              'bad_p_cat': bad_p_cat,
                              'woe': woe})
        entropia = 0
        iv = 0
        for i, bivariada in bivariada_vetor.items():
            god_p = bivariada['god_n']
            bad_n = bivariada['bad_n']
            entropia += god_p*np.log(god_p) + bad_n*np.log(bad_p)
            iv += (god_p - bad_p)*bivariada['woe']

        return bivariada_vetor, entropia, iv



    def otimizacao_bivariada_estatistica(self,
                                         vetor_propriedade,
                                         propriedade,
                                         n_loop=None):

        vetor_x = [x[propriedade] for x in vetor_propriedade]

        n_loop = int(round(len(vetor_propriedade)/2 + 0.5, 0)) if n_loop is None else n_loop

        bivariada_1, entropia_1, iv_1 = self.analise_bivariada([vetor_propriedade],
                                                               propriedade=propriedade,
                                                               inferencia='continue')

        bivariada_ref = bivariada_1
        entropia_ref = entropia_1
        iv_ref = iv_1

        for n_faixa in range(1, n_loop, 1):
            distribuicao_x = self.estatistica.distribuicao(vetor_x,
                                                           n_faixa=n_faixa,
                                                           passo_teste=0,
                                                           agrupa=True)

            vetor_fragmentado = {}
            for valor_cliente_dict in vetor_propriedade:
                for i, fracao_x in distribuicao_x.items():
                    valor = valor_cliente_dict[propriedade]
                    maximo = fracao_x['maximo']
                    minimo = fracao_x['minimo']
                    if valor >= minimo and valor <= maximo:
                        if i in vetor_fragmentado:
                            vetor_fragmentado[i].append(valor_cliente_dict)
                        else:
                            vetor_fragmentado[i] = [valor_cliente_dict]
            vetor_propriedade_teste = [x for x in vetor_fragmentado.values()]

            bivariada_teste, entropia_teste, iv_teste = self.analise_bivariada(vetor_propriedade_teste,
                                                                               propriedade=propriedade,
                                                                               inferencia='continue')

            if entropia_teste < entropia_ref:
                bivariada_ref = bivariada_teste
                entropia_ref = entropia_teste
                iv_ref = iv_teste

        return bivariada_ref, entropia_ref, iv_ref

    def categorizar_vetor_bivariada(self, vetor_propriedade, propriedade, bivariada, inferencia='continue'):
        """" A inferencia pode ser continua, ou seja o valoe que esta presente é repassado para a categoria e as
            demias ficam com 0. ou binario e cada categoria refrete um 0 ou 1"""
        for vetor_x in vetor_propriedade:
            valor = vetor_x[propriedade]
            del vetor_x[propriedade]

            for i, categoria in bivariada.items():
                maximo = categoria['maximo']
                minimo = categoria['maximo']
                if valor >=minimo and valor <= maximo:
                    if inferencia == 'continue':
                        vetor_x.update({f'{propriedade}_{i}': valor})

                    elif inferencia == 'binary':
                        vetor_x.update({f'{propriedade}_{i}': 1})

                else:
                    vetor_x.update({f'{propriedade}_{i}': 0})
        return vetor_propriedade

if __name__ == '__main__':
    g = AnaliseBivariada()
    vetor_old = [{'p1': 13, 'gbi': 1},
                 {'p1': 13, 'gbi': 1},
                 {'p1': 13, 'gbi': 1},
                 {'p1': 13, 'gbi': 1},
                 {'p1': 12, 'gbi': 1},
                 {'p1': 17, 'gbi': 1},
                 {'p1': 17, 'gbi': 1},
                 {'p1': 17, 'gbi': 1},
                 {'p1': 17, 'gbi': 1},
                 {'p1': 13, 'gbi': 1},
                 {'p1': 13, 'gbi': 0},
                 {'p1': 12, 'gbi': 1},
                 {'p1': 3, 'gbi': 1},
                 {'p1': 3, 'gbi': 0},
                 {'p1': 3, 'gbi': 0},
                 {'p1': 3, 'gbi': 0},
                 {'p1': 7, 'gbi': 1},
                 {'p1': 7, 'gbi': 1},
                 {'p4': 7, 'gbi': 0},
                 {'p1': 7, 'gbi': 0},
                 {'p1': 3, 'gbi': 0},
                 {'p1': 3, 'gbi': 0},
                 {'p1': 2, 'gbi': 0},
                 {'p1': 2, 'gbi': 0},
            ]

    bivariada, entropia, iv = g.otimizacao_bivariada_estatistica(vetor_old, 'p1',3 )


    #
    vetor_new = g.categorizar_vetor_bivariada(vetor_old,
                                              propriedade='p1',
                                              bivariada=bivariada,
                                              inferencia='continue')


    # bivariada, entropia, iv = g.analise_bivariada([vetor_old],
    #                                               propriedade='p1',
    #                                               inferencia='continua')


    print(bivariada, entropia, iv)

    for x in vetor_new:
        print(x)



    #
