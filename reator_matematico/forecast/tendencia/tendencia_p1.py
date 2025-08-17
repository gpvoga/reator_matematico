import pandas as pd
from sklearn import linear_model
import gc


class CalcularTendenciaP1(object):
    def __init__(self):
        self.n_loop_tri = 2
        self.delta_loop = 3

    # calcula tendeicia linerar para periodos defazados
    @staticmethod
    def calcular_tendencia_p1(vetor_dados,
                              campo_x=None, campo_y=None,
                              delta_loop=3, n_loop_tri=3):
        """calcula conjuntos de tendencia para um dado (campo)
        nome = nome da resposta
        campo = campo de consulta do valor que será ajustado
        o vetor tem o seguinte formato: {i:i, date: date, campo:valor},
        delta_loop: tamanho da janela de analise
        n_loop_tri = quantos trimestre defazados seráo calculados ex [-3, 0], [-4, -1] e [-5, -2] ( quantos passo para tras)
        :return:
        """

        df_classe = pd.DataFrame(vetor_dados)
        X = df_classe[campo_x].values.reshape(-1, 1) if campo_x else df_classe.index.values.reshape(-1, 1)
        Y = df_classe[campo_y].values.reshape(-1, 1) if campo_y else df_classe.index.values.reshape(-1, 1)
        regressao_mensal = linear_model.LinearRegression().fit(X, Y)
        media_amount = df_classe[campo_y].mean()
        inclinacao_mensal = (regressao_mensal.coef_[0][0] / media_amount if media_amount != 0 else 0
        )

        vetor_tendencia = {f"beta": inclinacao_mensal}
        vetor_tendencia.update({'beta_n': {}})

        for n in range(0, n_loop_tri):
            tamanho = len(vetor_dados)
            n_start = tamanho - delta_loop - n
            n_end = tamanho - n

            df_classe = pd.DataFrame(vetor_dados[n_start:n_end])
            X = df_classe[campo_x].values.reshape(-1, 1) if campo_x else df_classe.index.values.reshape(-1, 1)
            Y = df_classe[campo_y].values.reshape(-1, 1)
            regressao_mensal = linear_model.LinearRegression().fit(X, Y)
            media_amount_tri0 = df_classe[campo_y].mean()
            inclinacao_mensal_tri_0 = (
                regressao_mensal.coef_[0][0] / media_amount_tri0
                if media_amount_tri0 != 0
                else 0
            )

            del df_classe, X, Y, regressao_mensal
            gc.collect()

            vetor_tendencia['beta_n'].update({n: inclinacao_mensal_tri_0})

        return vetor_tendencia

    def ajuste_linear(self, vetor_dados, campo_x, campo_y):
        df_classe = pd.DataFrame(vetor_dados)
        X = df_classe[campo_x].values.reshape(-1, 1) if campo_x else df_classe.index.values.reshape(-1, 1)
        Y = df_classe[campo_y].values.reshape(-1, 1) if campo_y else df_classe.index.values.reshape(-1, 1)
        regressao = linear_model.LinearRegression().fit(X, Y)
        media_amount = df_classe[campo_y].mean()
        inclinacao_p = (regressao.coef_[0][0] / media_amount if media_amount != 0 else 0
                             )

        vetor_tendencia = {'beta': regressao.coef_[0][0],
                           'beta_p': inclinacao_p,
                           'alpha': regressao.intercept_[0]}

        return vetor_tendencia

if __name__ == '__main__':
    vetor = [{'i': 0 , 'v': 3.3},
             {'i': 1 , 'v': 5.1},
             {'i': 2 , 'v': 7.9},
             {'i': 3 , 'v': 9.0},
             {'i': 4 , 'v': 12},
             {'i': 5 , 'v': 15},
             {'i': 6 , 'v': 18.3},
             {'i': 7 , 'v': 21.8},
             {'i': 8 , 'v': 25},
             ]

    g=CalcularTendenciaP1()

    r = g.ajuste_linear(vetor, campo_x='i', campo_y='v')

    print(r)

    s=g.calcular_tendencia_p1(vetor, campo_x='i', campo_y='v', delta_loop=3, n_loop_tri=1)


    print(s)