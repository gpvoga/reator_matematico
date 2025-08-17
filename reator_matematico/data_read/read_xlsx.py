import pandas as pd

class Read_XLSX(object):
    def __init__(self, file=None, sheet_name=None, index_col=0):
        self.file = file
        self.sheet = sheet_name
        self.index_col = index_col

    def load_xlsx(self, matriz_lista=None, coluna_lista=None, skiprows=None):
        if not matriz_lista:
            df = pd.read_excel(self.file,
                               sheet_name=self.sheet,
                               index_col=self.index_col,
                               usecols=coluna_lista,
                               skiprows=skiprows)
        else:
            i = 0
            df = {}
            for matriz in matriz_lista:
                coluna_lista = matriz[
                    "coluna_lista"
                ]  # numeracao das linhas que serào usadas
                pula_linha = matriz[
                    "skip_rows"
                ]  # quantas linhas devem ser saltadas ate o iniio da tabela
                n_linha = matriz["nrows"]  # quantidadde de linhas que compoe a tabela

                df_x = pd.read_excel(
                    self.file,
                    sheet_name=self.sheet,
                    index_col=self.index_col,
                    usecols=coluna_lista,
                    skiprows=pula_linha,
                    nrows=n_linha,
                )
                df[i] = df_x

                i += 1
        return df


if __name__ == "__main__":
    file = "D:/py/reator_matematico/tmp/teste.xlsx"
    planilha = "p1"
    g = Read_XLSX(file=file, sheet_name=planilha)
    r = g.load_xlsx(matriz_lista=None)

    print(r)

    # print(df_x)
    # for j, row in enumerate(df_x.values):
    #     dado = df_x.index[j]
    #
    #     print(dado)
    #     print(row)
