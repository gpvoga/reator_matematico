import os.path
import csv
import json
from datetime import datetime

from reator_matematico import db_execute
from reator_matematico import registro


class Send_CSV2DB(object):
    def __init__(self, DB_HOST, DB_NAME, DB_USER, DB_PASSWORD, DB_PORT):
        # lista as tabelas da base
        self.cursor = db_execute(DB_HOST, DB_NAME, DB_USER, DB_PASSWORD, DB_PORT)

        self.registro = registro(self.cursor)
        print("db registro ativado", DB_HOST)

    # campo lista define o nome da coluna (key) a posicao da coluna(inteiro) e o tipo da coluna
    # exemplo
    # campo_lista = {score:{pos:1, tipo:inteiro}, nogo:{pos:2, tipo:string}}
    def insert_csv(
        self,
        File,
        campo_lista,
        Schema,
        Tabela,
        start=0,
        format_date=None,
        insert_status=False,
    ):
        print(File)
        if os.path.isfile(File):
            file_csv = open(File, encoding="utf-8")

            csv_reader = csv.reader(file_csv, delimiter=";")

            info_lista = []
            i = 0

            for info_csv in csv_reader:
                print(info_csv)
                if i >= start:
                    info_lista.append(info_csv)
                i += 1

            campo_tipo = {}
            for campo in campo_lista:

                tipo = campo_lista[campo]["tipo"]
                campo_tipo.update({campo: tipo})

            insert_lista = []
            for info_x in info_lista:
                insert_x = {}
                for campo in campo_lista:

                    pos = campo_lista[campo]["pos"]
                    tipo = campo_lista[campo]["tipo"]

                    if tipo == "data":
                        valor = datetime.strptime(info_x[pos], format_date).date()

                    else:
                        valor = info_x[pos] if len(info_x) > pos else None

                    insert_x.update({campo: valor})

                insert_lista.append(insert_x)
                print(insert_x)

            if insert_status:
                self.registro.insert_registro_lista(
                    Schema, Tabela, campo_tipo, insert_lista
                )
