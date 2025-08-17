

from reator_matematico import db_execute


class ConsultaDadosDB(object):
    def __init__(self,
                 cursor,
                 HOST=None,
                 NAME=None,
                 USER=None,
                 PASSWORD=None,
                 PORT=None):
        if cursor:
            self.cursor_db = cursor
        else:
            self.cursor_db = db_execute(host=HOST,
                                        database=NAME,
                                        user=USER,
                                        password=PASSWORD,
                                        porta=PORT)

    # faz a consulta de dados de uma tabela do POSTGRESS
    def query_table(self,
                    schema,
                    tabela,
                    index=None,
                    format=None,
                    where=None,
                    limit=None,
                    first_last='last'):

        if where and 'where' in where:
            where_string = where
        elif where:
            where_string = f' where {where}'
        else:
            where_string = ' '

        limit_string = f' limit {limit}' if limit else ''
        sql = f""" select * 
                    from {schema}.{tabela} 
                    {where_string}
                    order by {index}
                    {limit_string}"""
        print(sql)
        consulta_db = self.cursor_db.select(sql)

        if format and format == 'dict':
            consulta = {}
            if consulta_db:
                for consulta_x in consulta_db:
                    consulta_dict = {a: b for a, b in consulta_x.items()}
                    indice = consulta_dict[index]
                    if indice in consulta:
                        consulta[indice].append(consulta_dict)
                    else:
                        consulta[indice] = [consulta_dict]

        elif format and format == 'key-dict':
            consulta = {}
            if consulta_db:
                for consulta_x in consulta_db:
                    consulta_dict = {a: b for a, b in consulta_x.items()}
                    indice = consulta_dict[index]
                    if indice in consulta and first_last == 'last':
                        consulta[indice] = consulta_dict
                    else:
                        consulta[indice] = consulta_dict

        elif format == 'list':
            consulta = []
            for consulta_x in consulta_db:
                consulta_dict = {a: b for a, b in consulta_x.items()}
                consulta.append(consulta_dict)

        elif format == 'index':
            consulta = [x[index] for x in consulta_db]

        else:
            if consulta_db:
                consulta = {x[index]: {a: b for a, b in x.items()} for x in consulta_db}
            else:
                consulta = {}
        return consulta

    # faz uma consulta genérica em uma  tabela a partir de uma query
    def query_table_sql(self,
                        sql=None,
                        index=None,
                        format=None):
        if sql:
            consulta_db = self.cursor_db.select(sql)
            if format and (format == 'lista' or format == 'list') and index:
                consulta = {}
                for consulta_x in consulta_db:
                    consulta_dict = {a: b for a, b in consulta_x.items()}
                    indice = consulta_dict[index]
                    if indice in consulta:
                        consulta[indice].append(consulta_dict)
                    else:
                        consulta[indice] = [consulta_dict]

            elif format == 'index':
                consulta = [x[index] for x in consulta_db]

            elif not index:
                consulta = {}
                i = 0
                for consulta_x in consulta_db:
                    consulta_dict = {a: b for a, b in consulta_x.items()}
                    consulta[i] = consulta_dict
                    i += 1
            else:
                consulta = {x[index]: {a: b for a, b in x.items()} for x in consulta_db}

            return consulta
        return None

    # consulta uma tabela utilizando uma coluna como indice do dicionário
    def query_table_n_index(self,
                            schema,
                            tabela,
                            index,
                            index_value,
                            format=None):
        sql = f""" select * from {schema}.{tabela} where {index} = '{index_value}'"""
        consulta_db = self.cursor_db.select(sql)

        if format and (format == 'lista' or format == 'list'):
            consulta = {}
            for consulta_x in consulta_db:
                consulta_dict = {a: b for a, b in consulta_x.items()}
                indice = consulta_dict[index]
                if indice in consulta:
                    consulta[indice].append(consulta_dict)
                else:
                    consulta[indice] = [consulta_dict]
        elif format == 'index':
            consulta = [x[index] for x in consulta_db]

        elif not index:
            consulta = {}
            i = 0
            for consulta_x in consulta_db:
                consulta_dict = {a: b for a, b in consulta_x.items()}
                consulta[i] = [consulta_dict]

        else:
            consulta = {x[index]: {a: b for a, b in x.items()} for x in consulta_db}

        return consulta

    # consulta uma query utilizando um dicionario como filtro (where ligados por and )
    def query_table_index_value_list(self,
                                     schema,
                                     tabela,
                                     index_value_list,
                                     index=None,
                                     format=None):

        index_lista = [f"{index_x} = '{value_x}'" for index_x, value_x in index_value_list.items()]
        index_string = ' and '.join(index_lista)

        sql = f""" select * from {schema}.{tabela} where {index_string}"""
        consulta_db = self.cursor_db.select(sql)

        if index and format and (format == 'lista' or format == 'list'):
            consulta = {}
            for consulta_x in consulta_db:
                consulta_dict = {a: b for a, b in consulta_x.items()}
                indice = consulta_dict[index]
                if indice in consulta:
                    consulta[indice].append(consulta_dict)
                else:
                    consulta[indice] = [consulta_dict]

        elif format == 'index':
            consulta = [x[index] for x in consulta_db]

        elif not index:
            consulta = {}
            i = 0
            for consulta_x in consulta_db:
                consulta_dict = {a: b for a, b in consulta_x.items()}
                consulta[i] = consulta_dict
                i += 1
        else:
            consulta = {x[index]: {a: b for a, b in x.items()} for x in consulta_db}

        return consulta

    def consulta_format(self,
                        consulta_db,
                        index,
                        format=None):
        if format and (format == 'lista' or format == 'list'):
            consulta = {}
            if consulta_db:
                for consulta_x in consulta_db:
                    consulta_dict = {a: b for a, b in consulta_x.items()}
                    indice = consulta_dict[index]
                    if indice in consulta:
                        consulta[indice].append(consulta_dict)
                    else:
                        consulta[indice] = [consulta_dict]
        elif format == 'index':
            consulta = [x[index] for x in consulta_db]

        else:
            if consulta_db:
                consulta = {x[index]: {a: b for a, b in x.items()} for x in consulta_db}
            else:
                consulta = {}
        return consulta




if __name__ == '__main__':
    g = ConsultaDadosDB()

    r = g.query_table('minerador_lead',
                      'ml_cnpj_schedule_lead_prospection',
                      'cod_cnpj', format='list')

    # r = g.consulta_installments_lista([1700, 1900])
    print(r)
