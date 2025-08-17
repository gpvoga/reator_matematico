import os
import sys
import platform
import dotenv

dotenv.load_dotenv(dotenv.find_dotenv())

if os.path.abspath(os.curdir) not in sys.path:
    sys.path.insert(0, os.path.abspath(os.curdir))

OS = platform.system()
if OS == "Windows":
    diretorio_base_reator = os.environ.get("DIRETORIO_WIN_REATOR")
    diretorio_env_reator = os.environ.get("DIRETORIO_WIN_ENV_REATOR")

    sys.path.insert(0, diretorio_base_reator)
    sys.path.insert(0, diretorio_env_reator)

elif OS == "Linux":
    diretorio_base_reator = os.environ.get("DIRETORIO_LINUX_REATOR")
    diretorio_env_reator = os.environ.get("DIRETORIO_LINUX_ENV_REATOR")

    sys.path.insert(0, diretorio_base_reator)
    sys.path.insert(0, diretorio_env_reator)

