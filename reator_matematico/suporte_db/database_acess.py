
import psycopg2
from psycopg2.extras import RealDictCursor
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine


class DBContext(object):
    def __init__(self, DB_HOST, DB_NAME, DB_USER, DB_PASSWORD, PORTA):
        self.session = None
        # self.con_str = config_pi.CON_STR
        self.con = f"{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{PORTA}"


        self.engine = create_engine(
            f"postgresql+psycopg2://{self.con}/{DB_NAME}",
            pool_size=10,
            max_overflow=25,
            pool_recycle=3600,
        )

    def __enter__(self):
        session = sessionmaker()
        self.session = session(bind=self.engine)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.session.rollback()
        self.session.close()


class DB_context_execute(object):
    """Executar Ações no Banco de Dados.

    :param host: endereço do banco de dados.
    :param database: nome do bando de dados a ser conectado.
    :param user = nome do usuario.
    :param password = senha.

    """

    def __init__(self, host, database, user, password, porta, ssl_mode):
        self.host = host
        self.database = database
        self.user = user
        self.password = password
        self.porta = porta

    def __enter__(self):
        self.cur = self.cursor()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.cur.close()
        return self

    # abre a conexao com o banco estabelecendo um cursor
    def cursor(self):
        """Connect to the PostgreSQL database server"""
        self.cur = None
        self.conn = None
        try:
            # connect to the PostgreSQL server
            self.conn = psycopg2.connect(
                host=self.host,
                database=self.database,
                user=self.user,
                password=self.password,
                port=self.porta,
            )
            self.conn.autocommit = True
            # create a cursor e adicionei esse cursor factory para a select ja retornar em dicionario
            self.cur = self.conn.cursor(cursor_factory=RealDictCursor)
            return self.cur

        except (Exception, psycopg2.DatabaseError) as error:
            print(error)

    def select(self, select_string: object) -> object:
        cursor = self.cursor()
        try:
            cursor.execute(select_string)
            db_data = cursor.fetchall()
            return db_data
        except (Exception, psycopg2.DatabaseError) as error:
            print(error)
            return False


    def insert(self, insert_string):
        cursor = self.cursor()
        try:
            cursor.execute(insert_string)
            self.conn.commit()
            cursor.close()
            return "Data Inserted"
        except (Exception, psycopg2.DatabaseError) as error:
            print(error)
            return error



    def execute(self, insert_string):
        cursor = self.cursor()
        try:
            cursor.execute(insert_string)
            self.conn.commit()
            return "sql executed"
        except (Exception, psycopg2.DatabaseError) as error:
            print(error)
            return error
        finally:
            cursor.close()

    def commit(self):
        try:
            self.conn.commit()
            return "Data Commited"
        except (Exception, psycopg2.DatabaseError) as error:
            print(error)

    def close_cursor(self):
        try:
            self.cursor().close()
            return "Cursor Closed"
        except (Exception, psycopg2.DatabaseError) as error:
            print(error)


# classe de acesso antiga
class db_execute(object):
    """Executar Ações no Banco de Dados.

    :param host: endereço do banco de dados.
    :param database: nome do bando de dados a ser conectado.
    :param user = nome do usuario.
    :param password = senha.

    """

    def __init__(self, host, database, user, password, porta, ssl_mode=False):
        self.host = host
        self.database = database
        self.user = user
        self.password = password
        self.porta = porta
        self.ssl_mode=ssl_mode

    def cursor(self):
        """Connect to the PostgreSQL database server"""
        self.cur = None
        self.conn = None
        try:
            # connect to the PostgreSQL server
            if self.ssl_mode:

                self.conn = psycopg2.connect(
                    host=self.host,
                    database=self.database,
                    user=self.user,
                    password=self.password,
                    port=self.porta,
                    sslmode='require'
                )
            else:
                self.conn = psycopg2.connect(
                    host=self.host,
                    database=self.database,
                    user=self.user,
                    password=self.password,
                    port=self.porta,
                )
            self.conn.autocommit = True
            # create a cursor e adicionei esse cursor factory para a select ja retornar em dicionario
            self.cur = self.conn.cursor(cursor_factory=RealDictCursor)
            return self.cur
        except (Exception, psycopg2.DatabaseError) as error:
            print(error)
    def cursor_fixo(self):
        """Connect to the PostgreSQL database server"""
        if not self.cur and not self.conn:
            self.cur = None
            self.conn = None
            try:
                # connect to the PostgreSQL server
                self.conn = psycopg2.connect(
                    host=self.host,
                    database=self.database,
                    user=self.user,
                    password=self.password,
                    port=self.porta,
                )
                self.conn.autocommit = True
                # create a cursor e adicionei esse cursor factory para a select ja retornar em dicionario
                self.cur = self.conn.cursor(cursor_factory=RealDictCursor)
                return self.cur
            except (Exception, psycopg2.DatabaseError) as error:
                print(error)
        else:
            return self.cur

    def select(self, select_string: object, fet=False) -> object:
        cursor = self.cursor()
        try:
            cursor.execute(select_string)
            if fet:
                db_data = []
                for x in cursor:
                    db_data.append(x)
            else:
                db_data = cursor.fetchall()
            return db_data
        except (Exception, psycopg2.DatabaseError) as error:
            print(error)
            return False
        finally:
            print('close cursor', self.host, self.database)
            cursor.close()

    def insert(self, insert_string, returning=False):
        cursor = self.cursor()
        try:
            if returning:
                cursor.execute(insert_string)
                self.conn.commit()
                db_data = cursor.fetchall()
                return db_data
            else:
                cursor.execute(insert_string)
                self.conn.commit()
                return "Data Inserted"
        except (Exception, psycopg2.DatabaseError) as error:
            print(error)
            return error
        finally:
            cursor.close()

    def execute(self, insert_string):
        cursor = self.cursor()
        try:
            cursor.execute(insert_string)
            self.conn.commit()
            return "sql executed"
        except (Exception, psycopg2.DatabaseError) as error:
            print(error)
            return error
        finally:
            cursor.close()

    def commit(self):
        try:
            self.conn.commit()
        except (Exception, psycopg2.DatabaseError) as error:
            print(error)

    def close_cursor(self):
        try:
            self.cursor().close()
            return "Cursor Closed"
        except (Exception, psycopg2.DatabaseError) as error:
            print(error)
