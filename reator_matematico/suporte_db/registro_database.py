# autor: Geison Voga Pereira
# data: 2020-11-20

import pandas as pd
from reator_matematico import db_execute
from reator_matematico import ConsultaDadosDB

####################################################################
# classe db register: faz a insercao, updade ou remocao de registros
# de um banco de dados  porgress


class registro(object):
    def __init__(self,
                 Cursor=None,
                 n_insert=10,
                 DB_HOST=None,
                 DB_NAME=None,
                 DB_USER=None,
                 DB_PASSWORD=None,
                 DB_PORT=None):


        self.n_insert = n_insert
        if Cursor:
            self.cursor = Cursor
        else:
            self.cursor = db_execute(DB_HOST,
                                     DB_NAME,
                                     DB_USER,
                                     DB_PASSWORD,
                                     DB_PORT
                                    )

        self.consulta_db = ConsultaDadosDB(self.cursor)

        self.special_words = ['default', 'none']

    def insert_update_registro(self,
                               schema,
                               tabela,
                               campo_tipo,
                               vetor,
                               index_update,
                               delete_campo_update=None):

        if isinstance(vetor[index_update], str):
            index_value = f"'{vetor[index_update]}'"
        else:
            index_value = vetor[index_update]

        sql = f""" select {index_update} from {schema}.{tabela} where {index_update}={index_value}"""
        consulta_db = self.cursor.select(sql)

        consulta_lista = self.consulta_db.consulta_format(consulta_db=consulta_db,
                                                          index=index_update,
                                                          format='index')

        if consulta_lista:

            if delete_campo_update:
                for del_campo in delete_campo_update:
                    if del_campo in vetor:
                        del vetor[del_campo]

            self.update_registro_where_simples(schema,
                                               tabela,
                                               campo_tipo,
                                               vetor,
                                               where_propriedade=index_update)
        else:
            self.insert_registro(schema,
                                 tabela,
                                 campo_tipo,
                                 vetor)

    ###############################################################
    # faz a insercao de um(1) registro no banco de dados
    def insert_registro(self,
                        schema,
                        tabela,
                        campo_tipo,
                        vetor,
                        returnig=False):
        try:
            campo_lista = []
            valor_lista = []

            alert_not_type = False
            for campo in vetor:
                tipo = campo_tipo.get(campo, None)
                valor = vetor[campo]

                if campo in self.special_words:
                    campo = f'"{campo}"'

                if not tipo and not alert_not_type:
                    print(f"Atencao tipo de campo inexistente: {campo}", end=' ')
                    alert_not_type = True
                    pass
                elif not tipo and alert_not_type:
                    print(f": {campo}", end=' ')
                    alert_not_type = True

                elif not valor and valor != 0:
                    pass
                elif str(valor) == 'NaT':
                    pass

                elif tipo == "integer" or tipo == "inteiro":
                    campo_lista.append(campo)
                    valor_lista.append(f" {valor}")
                elif tipo == "float" or tipo == "decimal":
                    campo_lista.append(campo)
                    valor_lista.append(f" '{valor}'")
                elif tipo == "string":
                    campo_lista.append(campo)
                    valor_lista.append(f" '{valor}'")
                elif tipo == "date" or tipo == "data":
                    campo_lista.append(campo)
                    valor_lista.append(f" '{valor}'")
                elif tipo == "time" or tipo == "timestamp":
                    campo_lista.append(campo)
                    valor_lista.append(f" '{valor}'")
                elif tipo == "booleano" or tipo == "bool":
                    campo_lista.append(campo)
                    valor_lista.append(f" {valor}")
                elif tipo == "json":
                    campo_lista.append(campo)
                    valor_string = str(valor).replace("'", '"')
                    valor_lista.append(f" '{valor_string}'")

            if alert_not_type:
                print(' ')

            campo_string = ", ".join(campo_lista)
            valor_string = ", ".join(valor_lista)
            returnging_string = f' returning {returnig}' if returnig else ' '
            insert_string = f" INSERT INTO {schema}.{tabela} ({campo_string}) VALUES ({valor_string}) {returnging_string}"
            print(insert_string)
            if returnig:
                consulta_db = self.cursor.insert(insert_string, returning=True)

                consulta = []
                if consulta_db:
                    for consulta_x in consulta_db:
                        consulta_dict = {a: b for a, b in consulta_x.items()}
                        consulta.append(consulta_dict)
                return consulta
            else:
                self.cursor.insert(insert_string)
                return True
        except AttributeError:
            return False

    #################################################################################
    #                                                                               #
    # faz a insercao de uma lsiat de registros ou dataframe  no banco de dados      #
    #                                                                               #
    #################################################################################

    def insert_registro_vetor(self,
                              schema,
                              tabela,
                              campo_tipo,
                              vetor_lista):
        if isinstance(vetor_lista, list):  # lista de dicionarios [{}, {}]
            self.insert_registro_lista(schema, tabela, campo_tipo, vetor_lista)

        elif isinstance(vetor_lista, dict):  # dicionario de dicionarios {k1:{}, k1:{}}
            self.insert_registro_lista(schema, tabela, campo_tipo, vetor_lista.values())

        elif isinstance(vetor_lista, pd.DataFrame):
            self.insert_registro_lista(schema, tabela, campo_tipo, vetor_lista)

    def insert_registro_lista(self, schema, tabela, campo_tipo, vetor_lista):
        try:
            if len(vetor_lista) > 0:
                campo_lista = sorted(campo_tipo.keys())
                campo_lista_format = []
                for campo_x in campo_lista:
                    if campo_x in self.special_words:
                        campo_x = f'"{campo_x}"'
                    campo_lista_format.append(campo_x)

                campo_string = ", ".join(campo_lista_format)
                campo_string2 = f'{campo_string}'

                i = 0
                insert_string_lista = []

                for info_insert in vetor_lista:

                    valor_lista = []
                    campo_insert_lista = sorted(info_insert.keys())

                    if campo_insert_lista == campo_lista:
                        add = True
                        for campo in campo_lista:
                            valor = info_insert[campo]
                            tipo = campo_tipo.get(campo, None)
                            if not tipo:
                                print(f"Atencao tipo de campo inexistente {campo}")
                                pass

                            elif valor is None or str(valor) == 'NaT':
                                print("insert unitario", campo, valor)
                                self.insert_registro(schema, tabela, campo_tipo, info_insert)
                                add = False
                                break
                            elif tipo == "integer" or tipo == "inteiro":
                                valor = int(valor)
                                valor_lista.append(f" {valor}")
                            elif tipo == "float" or tipo == "decimal":
                                valor = float(valor)
                                valor_lista.append(f" {valor}")
                            elif tipo == "string":
                                valor_lista.append(f" '{valor}'")
                            elif tipo == "date" or tipo == "data":
                                valor_lista.append(f" '{valor}'")
                            elif tipo == "time":
                                valor_lista.append(f" '{valor}'")
                            elif tipo == "time" or tipo == "timestamp":
                                valor_lista.append(f" '{valor}'")
                            elif tipo == "booleano" or tipo == "bool":
                                valor_lista.append(f" {valor}")
                            elif tipo == "json":
                                valor_string = str(valor).replace("'", '"')
                                valor_lista.append(f" '{valor_string}'")

                        if add:
                            valor_string = ", ".join(valor_lista)
                            valor_string2 = f"({valor_string})"
                            insert_string_lista.append(valor_string2)

                    else:
                        # caso a lista de campos seja diferente da lista padrao
                        print(f"insert i(1) = {i} ->  {schema}:{tabela}")
                        self.insert_registro(schema, tabela, campo_tipo, info_insert)

                    #
                    if len(insert_string_lista) > self.n_insert:
                        insert_string_values = ", ".join(insert_string_lista)
                        insert_string = f" INSERT INTO {schema}.{tabela} ({campo_string2}) VALUES {insert_string_values}"
                        # print('insert 10', insert_string)
                        self.cursor.insert(insert_string)
                        insert_string_lista = []

                        print(f"insert i({len(insert_string_lista)} = {i} ->  {schema}:{tabela}")
                    i += 1

                if len(insert_string_lista) > 0:
                    insert_string_values = ", ".join(insert_string_lista)
                    insert_string = f" INSERT INTO  {schema}.{tabela} ({campo_string2}) VALUES {insert_string_values}"
                    # print(insert_string)
                    self.cursor.insert(insert_string)
                    print(f"insert i = {i} ->  {schema:}{tabela}")
            return True
        except AttributeError:
            return False

    ###############################################################
    # faz a insercao de um registro no banco de dados
    ###############################################################
    # faz a insercao de um registro no banco de dados
    def insert_registro_dataframe(self, schema, tabela, campo_tipo, dataframe):

        try:
            tamanho = dataframe.shape[0]
            if tamanho > 0:
                campo_lista = sorted(dataframe.columns.tolist())
                campo_string = ", ".join(campo_lista)
                campo_string2 = f"{campo_string}"

                i = 0
                insert_string_lista = []

                for index, info_insert_df in dataframe.iterrows():

                    valor_lista = []
                    add = True
                    for campo in campo_lista:
                        valor = info_insert_df[campo]
                        tipo = campo_tipo.get(campo, None)

                        if not tipo:
                            print(f"Atencao tipo de campo inexistente {campo}")
                            pass

                        elif valor is None:
                            print("insert unitario", campo, valor)
                            info_insert = {
                                i: j for i, j in zip(campo_lista, info_insert_df)
                            }
                            self.insert_registro(
                                schema, tabela, campo_tipo, info_insert
                            )
                            add = False
                            break
                        elif tipo == "integer" or tipo == "inteiro":
                            valor = int(valor) if str(valor) != "nan" else 0
                            valor_lista.append(f" {valor}")
                        elif tipo == "float" or tipo == "decimal":
                            valor = float(valor) if str(valor) != "nan" else 0
                            valor_lista.append(f" {valor}")
                        elif tipo == "string":
                            valor_lista.append(f" '{valor}'")
                        elif tipo == "date" or tipo == "data":
                            valor_lista.append(f" '{valor}'")
                        elif tipo == "time":
                            valor_lista.append(f" '{valor}'")
                        elif tipo == "time" or tipo == "timestatmp":
                            valor_lista.append(f" '{valor}'")
                        elif tipo == "booleano" or tipo == "bool":
                            valor_lista.append(f" {valor}")
                        elif tipo == "json":
                            valor_string_x = str(valor).replace("'", '"')
                            valor_lista.append(f" '{valor_string_x}'")

                    if add:
                        valor_string = ", ".join(valor_lista)
                        valor_string2 = f"({valor_string})"
                        insert_string_lista.append(valor_string2)

                    # faz a insertcao de 10 linhas
                    if len(insert_string_lista) > self.n_insert:
                        insert_string_values = ", ".join(insert_string_lista)
                        insert_string = f" INSERT INTO {schema}.{tabela} ({campo_string2}) VALUES {insert_string_values}"
                        print("insert 10", insert_string)
                        self.cursor.insert(insert_string)
                        insert_string_lista = []

                        print(f"insert i = {i} ->   {schema:}{tabela}")
                    i += 1

                if len(insert_string_lista) > 0:
                    insert_string_values = ", ".join(insert_string_lista)
                    insert_string = f" INSERT INTO  {schema}.{tabela} ({campo_string2}) VALUES {insert_string_values}"
                    print(insert_string)
                    self.cursor.insert(insert_string)
                    print(f"insert i = {i} ->  {schema:}{tabela}")
            return True
        except AttributeError:
            return False

    ###############################################################
    # faz o update de uma lista de registros usando o nome where propriedade para definir a propriedade where

    def update_registro_lista_where_simples(self,
                                            schema,
                                            tabela,
                                            campo_tipo,
                                            vetor_lista,
                                            where_propriedade):
        try:
            update_lista = []
            for Vetor in vetor_lista:
                if isinstance(where_propriedade, list):
                    where_lista = []
                    for propriedade_x in where_propriedade:
                        valor_where = Vetor[propriedade_x]
                        where_string = f"{propriedade_x} = '{valor_where}'"
                        where_lista.append(where_string)
                    where_string = " and ".join(where_lista)

                else:
                    valor_where = Vetor[where_propriedade]
                    where_string = f"{where_propriedade} = '{valor_where}'"

                set_lista = []
                for campo in Vetor:
                    tipo = campo_tipo.get(campo, None)
                    valor = Vetor[campo]

                    if campo in self.special_words:
                        campo = f'"{campo}"'

                    if not tipo:
                        print(f"Atencao tipo de campo inexistente {campo}")
                        pass
                    elif valor is None:
                        print("none", campo, valor)
                        pass
                    elif tipo == "inteiro" and valor is None:
                        print("none", campo, valor)
                        pass
                    elif campo == where_propriedade:
                        pass
                    elif tipo == "integer" or tipo == "inteiro":
                        set_lista.append(f" {campo} = {int(valor)}")
                    elif tipo == "float" or tipo == "decimal":
                        set_lista.append(f" {campo} = {float(valor)}")
                    elif tipo == "string":
                        set_lista.append(f" {campo} = '{valor}'")
                    elif tipo == "data" or tipo == "date":
                        set_lista.append(f" {campo} = '{valor}'")
                    elif tipo == "time" or tipo == "timestamp":
                        set_lista.append(f" {campo} = '{valor}'")
                    elif tipo == "booleano" or tipo == "bool":
                        set_lista.append(f" {campo} = {valor}")
                    elif tipo == "json" and valor:
                        valor_string = str(valor).replace("'", '"')
                        set_lista.append(f" {campo} = '{valor_string}'")

                set_string = ", ".join(set_lista)
                update_string = (f" UPDATE {schema}.{tabela} SET {set_string} WHERE {where_string}")
                print(update_string)

                update_lista.append(update_string)

                if len(update_lista) > 100:
                    update_string_100 = "; ".join(update_lista)
                    self.cursor.insert(update_string_100)

            if update_lista:
                update_string_100 = "; ".join(update_lista)
                self.cursor.insert(update_string_100)
            return True
        except AttributeError:
            return False

    ###############################################################
    # fazo update de um registro no banco de dados

    def update_registro_where_simples(self,
                                      schema,
                                      tabela,
                                      campo_tipo,
                                      vetor,
                                      where_propriedade):
        try:
            if isinstance(where_propriedade, list):
                where_lista = []
                for propriedade_x in where_propriedade:
                    valor_where = vetor[propriedade_x]
                    where_string = f"{propriedade_x} = '{valor_where}'"
                    where_lista.append(where_string)
                where_string = " and ".join(where_lista)

            else:
                valor_where = vetor[where_propriedade]
                where_string = f"{where_propriedade} = '{valor_where}'"

            set_lista = []
            for campo in vetor:
                tipo = campo_tipo.get(campo, None)
                valor = vetor[campo]

                if campo in self.special_words:
                    campo = f'"{campo}"'

                if not tipo:
                    print(f"Atencao tipo de campo inexistente {campo}")
                    pass

                elif campo == where_propriedade:
                    pass
                elif valor is None:
                    pass
                elif tipo == "integer" or tipo == "inteiro":
                    set_lista.append(f" {campo} = {int(valor)}")
                elif tipo == "float" or tipo == "decimal":
                    set_lista.append(f" {campo} = {float(valor)}")
                elif tipo == "string":
                    set_lista.append(f" {campo} = '{valor}'")
                elif tipo == "data" or tipo == "date":
                    set_lista.append(f" {campo} = '{valor}'")
                elif tipo == "time" or tipo == "timestamp":
                    set_lista.append(f" {campo} = '{valor}'")
                elif tipo == "booleano" or tipo == "bool":
                    set_lista.append(f" {campo} = {valor}")
                elif tipo == "json" and valor:
                    valor_string = str(valor).replace("'", '"')
                    set_lista.append(f" {campo} = '{valor_string}'")

            set_string = ", ".join(set_lista)
            update_string = (
                f" UPDATE {schema}.{tabela} SET {set_string} WHERE {where_string}"
            )
            print(update_string)
            self.cursor.insert(update_string)

            return True
        except AttributeError:
            return False

    # apaga registros com o uso de indentificadores
    def delete_registro_lista_where_simples(self, 
                                            schema, 
                                            tabela, 
                                            vetor_lista, 
                                            where_propriedade
    ):
        try:
            for Vetor in vetor_lista:

                if isinstance(where_propriedade, list):
                    where_lista = []
                    for propriedade_x in where_propriedade:
                        valor_where = Vetor[propriedade_x]
                        where_string = f"{propriedade_x} = '{valor_where}'"
                        where_lista.append(where_string)
                    where_string = " and ".join(where_lista)

                else:
                    valor_where = Vetor[where_propriedade]
                    where_string = f"{where_propriedade} = '{valor_where}'"

                delete_string = f" DELETE from {schema}.{tabela}  WHERE {where_string}"
                print(delete_string)

                self.cursor.insert(delete_string)
            return True
        except AttributeError:
            return False

    ###############################################################
    # faz o registro de uma lista de transacooes
    def registra_extrato_transacao(self,
                                   schema,
                                   tabela,
                                   transacao_db_lista,
                                   transacao_adquirente_lista,
                                   transacaoKeys,
                                ):
        transacao_registrar_lista = []
        transacao_atualizar_lista = []
        # separa as transacoes novas insercoes ou atualizacoes

        for id_transacao in transacao_adquirente_lista:
            transacao = transacao_adquirente_lista[id_transacao]
            if id_transacao in transacao_db_lista:
                transacao_atualizar_lista.append(transacao)
            else:
                transacao_registrar_lista.append(transacao)

        print(f"registro de {len(transacao_registrar_lista)} transacoes")
        print(f"atualizacao de {len(transacao_atualizar_lista)} transacoes")
        # formatacao do campo
        campo_lista = []
        if len(transacao_registrar_lista) > 0:
            for cx in transacao_registrar_lista[0]:
                campo_lista.append(cx)
            campo_string = ", ".join(campo_lista)
        else:
            campo_string = ""

        # formatacao da lista de transcaoes
        i = 0
        valor_string_lista = []
        for transacao in transacao_registrar_lista:
            valor_lista = []

            for campo in transacao:

                campo_tipo = transacaoKeys[campo]
                if campo_tipo == "string":
                    valor_lista.append(f"'{transacao[campo]}'")

                elif campo_tipo == "float" or campo_tipo == "decimal":
                    valor_lista.append(f"{float(transacao[campo])}")

                elif campo_tipo == "integer" or campo_tipo == "inteiro":
                    valor_lista.append(f"{transacao[campo]}")

                elif campo_tipo == "date" or campo_tipo == "data":
                    valor_lista.append(f"'{transacao[campo]}'")

                else:
                    valor_lista.append(f"'{transacao[campo]}'")

            valor_string = ", ".join(valor_lista)
            valor_string2 = f"({valor_string})"
            valor_string_lista.append(valor_string2)

            if len(valor_string_lista) > 100:
                valor_string_grupo = ", ".join(valor_string_lista)
                insert_transacao_string = f"INSERT INTO {schema}.{tabela} ({campo_string}) VALUES {valor_string_grupo};"
                print(i, valor_string2)
                self.cursor.insert(insert_transacao_string)
                valor_string_lista = []
            i = i + 1

        if len(valor_string_lista) > 0:
            valor_string_grupo = ", ".join(valor_string_lista)
            insert_transacao_string = f"INSERT INTO {schema}.{tabela} ({campo_string}) VALUES {valor_string_grupo};"
            print(i)
            self.cursor.insert(insert_transacao_string)

        return True

    def agrupamento(self, campo_lista, vetor_valor_lista):
        agrupamento_vetor = {}
        campo_vetor = {}
        for vetor_valor in vetor_valor_lista:
            valor_x_lista = {}
            campo_x_lista = {}
            tupla_x_lista = []

            for campo, valor in vetor_valor.items():
                if valor or valor == 0:
                    tupla_x_lista.append(campo)
                    campo_x_lista.update({campo: campo_lista[campo]})
                    valor_x_lista.update({campo: valor})

            tupla = tuple(campo_x_lista)
            if campo_x_lista and tupla in agrupamento_vetor:
                agrupamento_vetor[tupla].append(valor_x_lista)
            elif campo_x_lista:
                agrupamento_vetor[tupla] = [valor_x_lista]

            if campo_x_lista and tupla not in campo_vetor:
                campo_vetor[tupla] = campo_x_lista

        return agrupamento_vetor, campo_vetor
