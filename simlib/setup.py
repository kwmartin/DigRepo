# setup.py
from setuptools import setup
from Cython.Build import cythonize

setup(
    name="mymodel",
    ext_modules=cythonize("mymodel.pyx", language_level="3"),
)