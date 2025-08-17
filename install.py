

# from setuptools import setup, find_packages
# python .\install.py sdist bdist_wheel
from setuptools import setup, distutils, find_packages

with open('README.md', "r") as file:
      readme = file.read()

setup(include_package_data=True,
      name='reator_matematico',
      version='1.0.3.37',
      author='Geison Voga',
      long_description=readme,
      long_description_content_type="text/markdown",
      author_email='gpvoga@gmail.com',
      keywords='reator matematico ',
      description=u'Reator matematico de suporte para modulos a55',
      python_requeres='>=3.8',
      packages=find_packages(),
      install_requires=['requests', 'pandas', 'loguru'])

