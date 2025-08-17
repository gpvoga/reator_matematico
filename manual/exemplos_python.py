# Lendo X linhas do arquivo
df = pd.read_csv(
    "Dados aula 1.csv",
    encoding="UTF-8",
    sep=";",
    usecols=["AddressID", "AddressLine1"],
    nrows=200,
)
df.shape
