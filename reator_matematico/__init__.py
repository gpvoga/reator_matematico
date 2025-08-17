import os
import sys
import platform
import dotenv

dotenv.load_dotenv(dotenv.find_dotenv())
sys.path.insert(0, os.path.abspath(os.curdir))
sys.path.append(os.path.abspath(os.curdir))

OS = platform.system()

if OS == 'Windows':
    diretorio_base = os.environ.get('DIRETORIO_WIN_REATOR')
    sys.path.append(diretorio_base)
    diretorio_env = os.environ.get('DIRETORIO_WIN_ENV_REATOR')
    sys.path.append(diretorio_env)
    diretorio_log = f"{diretorio_env}{os.environ.get('DIRETORIO_LOG')}"

elif OS == 'Linux':
    diretorio_base = os.environ.get('DIRETORIO_LINUX_REATOR')
    sys.path.append(diretorio_base)
    diretorio_env = os.environ.get('DIRETORIO_LINUX_ENV_REATOR')
    sys.path.append(diretorio_env)
    diretorio_log = f"{diretorio_env}{os.environ.get('DIRETORIO_LOG')}"

from reator_matematico import config

from reator_matematico.forecast.tendencia.tendencia_p1 import CalcularTendenciaP1

# # consultas de bancos
from reator_matematico.suporte_db.database_acess import db_execute
from reator_matematico.suporte_db.select_database import ConsultaDadosDB
from reator_matematico.suporte_db.registro_database import registro


from reator_matematico.estatistica.estatistica_descritiva import EstatisticaDescritiva
from reator_matematico.estatistica.analise_bivariada import AnaliseBivariada

# # consulta de extratos
# from reator_matematico.consulta_extrato.consulta_extrato_simples import TransacaoExtrato
# from reator_matematico.consulta_extrato.consulta_extrato_parceria import TransacaoExtratoParceiro
# from reator_matematico.consulta_extrato.consulta_extrato_classificado import TransacaoExtratoClassificado
# from reator_matematico.consulta_extrato.consulta_extrato_geral import ExtratoGeral
# from reator_matematico.consulta_extrato.consulta_extrato_bling import TransacaoBling

from loguru import logger
logger.add(sys.stderr, level='INFO')


