import csv, sys
from datetime import datetime


class Read_CSV_X(object):
    def __init__(self, encodding="uft-8", delimiter=";", file=None):
        self.delimiter = delimiter
        self.encoding = encodding
        self.file_csv = file

    def load_csv(self):
        dados = []
        with open(self.file_csv, "r", encoding="utf-8-sig") as file:
            reader = csv.reader(file, delimiter=";")
            try:
                for linha in reader:
                    dados.append(linha)
            except csv.Error as e:
                sys.exit(f"File {self.file_csv}, linha {reader.line_num}: {e}")
        print(f"linhas -> {len(dados)}")
        return dados

    # faz a extracao e formatac das colunas de interesse a lista de dados csv
    def filtro_dados(
        self,
        Dados_csv,
        D0=True,
        Pos_lista=(0, 1),
        Tipo_lista=("date", "number"),
        formato="lista",
    ):
        if D0:
            del Dados_csv[0]
        Dados_filtro = []
        for D1 in Dados_csv:
            vetor = []
            for Pos, Tipo in zip(Pos_lista, Tipo_lista):
                if Tipo == "data" or Tipo == "date":
                    valor = datetime.strptime(
                        str(D1[Pos].replace(" ", "")), "%d/%m/%Y"
                    ).date()

                elif isinstance(Tipo, tuple) and Tipo[0] == "date":
                    valor = datetime.strptime(
                        str(D1[Pos].replace(" ", "")), Tipo[1]
                    ).date()

                elif Tipo == "float" or Tipo == "decimal" or Tipo == "real":
                    valor = float(D1[Pos].replace(" ", ""))
                elif Tipo == "integer" or Tipo == "int" or Tipo == "inteiro":
                    valor = int(D1[Pos].replace(" ", ""))
                elif Tipo == "texto" or Tipo == "string":
                    valor = str(D1[Pos])
                else:
                    valor = D1[Pos]

                vetor.append(valor)
            Dados_filtro.append(vetor)

        # formatacao final lista ou dataframe
        if formato == "lista":
            Dados = Dados_filtro
        elif formato == "df":
            Dados = Dados_filtro

        return Dados

    # a Faz conversao de data para o formato dias inteiros
    def translate_data2int(self, Dados, Pos=0):

        data_lista = [j[Pos] for j in Dados]
        data_min = min(data_lista)
        for D1 in Dados:
            n = (D1[Pos] - data_min).days

    def escrever_csv(self, dados):
        pass


# modelo de teste
if __name__ == "__main__":
    File = "d:/py/reator_matematico/.dados/Histórico desembolso_all.csv"
    g = Read_CSV_X(file=File)
    dados = g.load_csv()
    print(dados)

    filtro = g.filtro_dados(
        dados, Pos_lista=(9, 3), Tipo_lista=(("date", "%d/%m/%Y"), "int")
    )
    # filtro = g.filtro_dados(dados, Pos_lista=(5, 2), Tipo_lista=('date', 'int'))
    print(filtro)

    g.translate_data2int(filtro, Pos=0)
