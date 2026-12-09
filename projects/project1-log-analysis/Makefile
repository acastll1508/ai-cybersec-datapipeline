# Variable del interprete
PYTHON := .venv/bin/python


# Archivo de log a analizar (se puede cambiar: make run LOG=data/raw/ssh_bruteforce.log)
LOG := data/raw/auth.log


# Objetivo por defecto al ejecutar "make" sin argumentos
.DEFAULT_GOAL := all


# Objetivos que son comandos, o archivos
.PHONY: all venv install check freeze list test run notebook kernel clean


# Crear entorno
venv:
	python -m venv .venv


# Instalar todo
install:
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -r requirements/base.txt
	$(PYTHON) -m pip install -r requirements/dev.txt
	$(PYTHON) -m pip install -r requirements/viz.txt
	$(PYTHON) -m pip install -r requirements/notebook.txt


# Validar entorno completo
check:
	$(PYTHON) -m pip check
	$(PYTHON) -m pytest


# Guardar una captura de las dependencias instaladas
freeze:
	$(PYTHON) -m pip freeze > requirements/lock.txt


# Ver paquetes instalados
list:
	$(PYTHON) -m pip list


# Testing
test:
	$(PYTHON) -m pytest


# Ejecutar el pipeline completo sobre un log
run:
	$(PYTHON) -m src.pipeline $(LOG)


# Validar con pruebas y ejecutar el pipeline
all: test run


# Ejecutar notebook
notebook:
	$(PYTHON) -m notebook


# Registrar Kernel(ajustar nombre según proyecto en este archivo)
kernel:
	$(PYTHON) -m ipykernel install --user --name=project1-env


# Elimina el entorno virtual del proyecto
clean:
	rm -rf .venv
