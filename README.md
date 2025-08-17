# Biblioteca reator_matematico
Este repositorio contem os pacotes matematicos utilizado pelo pricer a55

## Construção do pacote de instalação

* install packages

```pip install wheel ```

* arquivo de configuração ``` intsall.py ```

```python .\install.py sdist bdist_wheel ```

* Instalação:

`git clone git@github.com:access55/reator_matematico.git`

` pip install -U  .\dist\reator_matematico-1.0.1-py3-none-any.whl`

## Versão 

* `versao=1.0.1`: suporte de acesso a bancos de dados: modulo estatístico, previsão (ajuste exposnencial, td_vector_machine, tendencia linear), consulta de extratos, consulta de extrato transacional
* `versao=1.0.3`: adição do modulo bivariada + otimização dia entropia ou information value
* `versao=1.0.4`: adição do modulo categorização da propriedade a partir da bivariada
* `versao=1.0.5`: consulta extrato simples com limite de data
* `versao=1.0.6`: add distribuicao por chave 
* `versao=1.0.7`: ajuste da consulta de contas ativas de um cliente 
* `versao=1.0.8`: execução de query update em blocos
* `versao=1.0.9`: Validador de CNPJ 
* `versao=1.0.16`: adição do calculo de tendencia por x e y e ajuste global 
* `versao=1.0.19`: padronização das nomenclatura de banco de dados para o modulo de registro
* `versao=1.0.22`: add returning + insert query
* `versao=1.0.24`: correção de bug NaT com insert
* `versao=1.0.25`: add modulo de select_database + insert/update
* `versao=1.0.35`: add ssl_mode


  1. Consulta na base de dados a55
     1. Variaveis de ambiente
      ``` 
                   DB_REDSHIFT_HOST=''
                   DB_REDSHIFT_NAME=''
                   DB_REDSHIFT_USER=''
                   DB_REDSHIFT_PASSWORD=''
                   DB_REDSHIFT_PORT=''
        
                   DB_BANK_HOST=''
                   DB_BANK_NAME=''
                   DB_BANK_USER=''
                   DB_BANK_PASSWORD=''
                   DB_BANK_PORT=''
   
                   DB_BLING_HOST=''
                   DB_BLING_NAME=''
                   DB_BLING_USER=''
                   DB_BLING_PASSWORD=''
                   DB_BLING_PORT=''
        
                   DB_PARCERIA_HOST=''
                   DB_PARCERIA_NAME=''
                   DB_PARCERIA_USER=''
                   DB_PARCERIA_PASSWORD=''
                   DB_PARCERIA_PORT=''
       ```
      1. Consulta genérica à base de dados
            1. Inicialização
            ``` 
               from reator_matematico import db_execute, registro
               # inicia o cursor 
               cursor_ = db_execute(config.DB_REDSHIFT['HOST'],
                                    config.DB_REDSHIFT['NAME'],
                                    config.DB_REDSHIFT['USER'],
                                    config.DB_REDSHIFT['PASSWORD'],
                                    config.DB_REDSHIFT['PORT'])
               
               # instancia o modulo de insert 
               registro = registro(Cursor=cursor_, n_insert=200)
            ```
            2. select, insert and update ( cada operacação é finalizada ao termino da execução)
            ```
             # select 
             consulta_db = self.cursor_.select(<sql_query>) 
             # update
             cursor_.insert(<sql_update_query>)
             # insert 
             cursor_.insert(<sql_insert_query>)
           ```
     1. insert via modulo registro 
     
        O modulo registri faz a conferência de formatos e gera blocos para inserir dados, o parâmetro n_insert define 
     quantos blocos de dados serão agrupados para cada ação de envio, inicialmente é necessário definir o 
     formato de cada campo que será manipulado
        ```
        campo_tipo=  {'campo_1': '{inteiro, integer}',
                        'campo_2': 'string',
                        'campo_3': '{date, data}',
                        'campo_4': 'time',
                        'campo_5': 'float',
                        'campo_6': 'json',}
   
        ```
        insert simples ( um registro por vez)
         ```
            registro.insert_registro(Schema, Tabela, campo_tipo, vetor)
            registro.insert_registro(<NOme Schema>, 
                                     <Nome Tabela>, 
                                     campo_tipo, 
                                     {campo_1: valor1
                                      campo_2: valor2, 
                                      campo_3: valor3, 
                                      campo_4: valor4, 
                                      campo_5: valor5, 
                                      campo_6: valor6})
        ```
        insert bloco de dados (lita, dicionario ou dataframe)
        lista de dicionarios [{}, {}]
        dicionarios  {k1:{}, k1:{}}
        ``` 
           registro.insert_registro_vetor(Schema, Tabela, campo_tipo, vetor_bloco)
           registro.insert_registro_vetor(<NOme Schema>, 
                                    <Nome Tabela>, 
                                    campo_tipo, 
                                    [{campo_1: valor1
                                     campo_2: valor2, 
                                     campo_3: valor3, 
                                     campo_4: valor4, 
                                     campo_5: valor5, 
                                     campo_6: valor6}])
        ```
        Update com condicional simples
         ```
             registro.update_registro_lista_where_simples(Schema,
                                                          Tabela,
                                                          campo_tipo,
                                                          Vetor,
                                                          where_propriedade)
             # executa o update para uma lista de vetores
             registro.update_registro_lista_lista_where_simples(Schema,
                                                                Tabela,
                                                                campo_tipo,
                                                                Vetor_lista,
                                                                where_propriedade)
         ```
         where_propriedade = nome de uma coluna para referencia do update ou lista de 
                             colunas

         Delete: executa o delete de acord com a lista vetor utilizando a coluna where_propriedade 
         para indexar cada execução

         ``` 
                 registro.delete_registro_lista_where_simples(Schema, 
                                                          Tabela, 
                                                          Vetor_lista, 
                                                          where_propriedade)  
         ```

  3. Consulta de extrato bancário simples
     
       ``` 
                   from reator_matematico import  TransacaoExtrato
                   class_extato = TransacaoExtrato()
        
                   result = consulta_extrato.conta_listagem(+CNPJ, ~bank_code)
                   result = consulta_extrato.consulta_transacao_conta_lista(+conta_lista, 
                                                                           +formato={dict, list, data}, 
                                                                           +data_formato=0, 
                                                                           fluxo={-1, 0, 1}, 
                                                                           classificador ={True, False})
   
                   result = consulta_extrato.consulta_transacao_extrato_lista(+CNPJ,
                                                                              +formato={dict, list, data}, 
                                                                              +data_formato=0, 
                                                                              +fluxo={-1, 0, 1}, 
                                                                              +classificador ={True, False} )
   
                   result = consulta_extrato.consulta_transacao_extrato_separado_lista(+CNPJ,
                                                                                       +formato={dict, list, data}, 
                                                                                       +data_formato=0, 
                                                                                       +fluxo={-1, 0, 1}, 
                                                                                       +classificador ={True, False} )
   
                   transacao_grupo, despesa_grupo = consulta_extrato.consulta_transacao_IO_lista(+CNPJ,
                                                                                                 +formato={dict, list, data}, 
                                                                                                 +data_formato=0, 
                                                                                                 +fluxo={-1, 0, 1}, 
                                                                                                 +classificador ={True, False})
                    faturamento, despesa = consulta_extrato.consulta_faturamento_despesa(+CNPJ, 
                                                                                         +formato={dict, list, data},  
                                                                                         +data_formato=0, 
                                                                                         +periodo='diario', 
                                                                                         +bank='bank')
                   result = consulta_extrato.consulta_faturamento_extrato(+CNPJ, 
                                                                          +formato={dict, list, data},  
                                                                          +data_formato=0, 
                                                                          +periodo='diario', 
                                                                          +bank='bank')
       ```

consulta de extrato bancario classificado

     ``` 
                   from reator_matematico import  TransacaoExtratoClassificado
                   class_extato = TransacaoExtratoClassificado()
        
                   result = consulta_extrato.conta_listagem(+CNPJ, ~bank_code, consulta_cnpj={False, True})
   
                   result = consulta_extrato.consulta_transacao_classificada_conta_lista(+conta_lista, 
                                                                                        +formato={dict, list, data}, 
                                                                                        +data_formato=0)
   
                   result = consulta_extrato.consulta_transacao(+CNPJ,
                                                                ~bank_code,
                                                                +formato={dict, list, data}, 
                                                                +data_formato=0, 
                                                                +fluxo={-1, 0, 1}, 
                                                                +classificador ={True, False} )
   
                   fluxo_de_cada_classe, classe_lista = consulta_extrato.consulta_faturamento_classe(CNPJ, 
                                                                                                    +formato={dict, list}, 
                                                                                                    +periodo={'diario',mensal} 
                                                                                                    ~transacao_classificado=None)
       
                   fluxo_de_caixa, classe_lista = consulta_extrato.consulta_fluxo_caixa(+CNPJ, 
                                                                                        +formato={dict, list}, 
                                                                                        +periodo={'diario',mensal} 
                                                                                        ~transacao_classificado=None)
       
                   fluxo_de_caixa_resumido = consulta_extrato.calcula_entrada_saida(+fluxo_de_caixa_todas_as_classes)
     ```

consulta de extrato geral (bancario ou parceria)

```  
                   from reator_matematico import  ExtratoGeral
                   class_extato = ExtratoGeral()
   
                   result = class_extrato.consulta_tranasacao_geral(CNPJ)
                   result = class_extrato.consulta_fluxo_geral(CNPJ, periodo={mensal, diario}, limit_date{None, yyyy-mm-dd)

```
Consulta extrato parceria

``` 
                   from reator_matematico import  TransacaoExtratoParceiro
                   class_extato = TransacaoExtratoParceiro()
   
                   result = class_extrato.listagem_cnpj_parceiro() # lista todos os cnpj e respectivos parceiros
       
            
                   result = class_extrato.coleta_extrato_parceria(CNPJ,
                                                                 formato={'dict', 'list', 'data'} 
                                                                 prazo={'today', 'all'})
       
                   result = class_extrato.consulta_faturameto(CNPJ, 
                                                              formato={'dict', 'list', 'data'} 
                                                              periodo = {'diario', 'mensal'}
                                                              prazo={'today', 'all'})
``` 

consulta de extrato bling

```
                   from reator_matematico import  TransacaoBling
                   class_extato = TransacaoBling()
       
                   Transacao_lista = class_extato.consulta_transacao(CNPJ, Loja=None)
       
                   result = class_extato.consulta_faturamento(CNPJ, 
                                                              Loja=None, 
                                                              Periodo = {'diario', 'mensal'}
                                                              TRansacao_lista=None  )
       
                   result = class_extato.consulta_faturamento_produto(Loja=None, 
                                                                      Periodo = {'diario', 'mensal'}
                                                                      TRansacao_lista=None  )
       
                   result = class_extato.consulta_faturamento_recorrente(Loja=None, 
                                                                         Periodo = {'diario', 'mensal'}
                                                                         TRansacao_lista=None  )
       
                   result = class_extato.consulta_faturamento_produto_recorrente(Loja=None, 
                                                                                 Periodo = {'diario', 'mensal'}
                                                                                 TRansacao_lista=None  )
       
       
       
```
1) Tools 
   1) 


1) Modulo Estatistico

   1) Media, Desvio, desvio/referencia, assimetria, curtose, 
   2) Distribuiçao, Distribuição semanal, Distribuicao mensal
           Distribuiçao dupla, Distribuicao por dicionario
   3) Moda, media ponderada, Media_distribuicao, media_distribuicao po faixa
   4) Frequência por faixa de distribuicao, desvio distribuicao
   5) separacao por media
   6) Relatorio de estatistica descritiva

2) modulo previsao (contruçao)
    2.1 - Modelos de ajuste exponencial
    2.2 - Interpolador de Lagrange
    2.3 - Modelo de ajuste Michaelis-Menten
    2.4 - Ajuste de parâmetros para calibracao dos modelos de previsão
   
3) Clusterizaçao k-means (construção)
    3.1 - ajuste pontual
    3.2 - ajuste circular
    3.3 - ajuste por funcao linear
    3.4 - ajuste por polinomio de grau n 

4 - Algoritmo Genético
    4.1 - Algoritmo de torneio + operacdor habtat
    
