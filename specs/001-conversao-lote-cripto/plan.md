# Implementation Plan: Conversão em Lote e Criptomoedas com Fallback

**Branch**: `001-conversao-lote-cripto` | **Date**: 2026-09-04 | **Spec**: [spec.md](file:///g:/Mestrado/Engenharia%20de%20Software%20II/ia-dev-lab/specs/001-conversao-lote-cripto/spec.md)

---

## Summary

Implementação do processamento em lote via arquivos `.csv` e `.json` com isolamento de falhas por linha e integração de cotações em tempo real de criptomoedas com tolerância a falhas via fallback entre APIs primária e secundária.

---

## Technical Context

**Language/Version**: Python 3.10+  
**Primary Dependencies**: Standard Library (`urllib.request`, `json`, `csv`, `dataclasses`, `io`) e `pytest`  
**Storage**: Arquivos locais de entrada (`.csv`, `.json`) e saída de relatórios (`.txt`)  
**Testing**: `pytest` com nomenclatura terminada em sufixos alfabéticos conforme `AGENTS.md`  
**Target Platform**: CLI multiplataforma (Windows / Linux / macOS)  
**Project Type**: CLI e Biblioteca Modular  
**Performance Goals**: Tempo de resposta de lote < 1s (local) e timeout de rede máximo de 3.0s por requisição  
**Constraints**: Sem dependências externas fora de `requirements.txt`, tipagem estrita com Type Hints, docstrings Google, zero comentários internos  

---

## Constitution & Guidelines Check

- ✅ Type hints em todas as funções
- ✅ Docstrings Google em todas as funções/classes
- ✅ Zero comentários inline/bloco no código fonte
- ✅ Testes com sufixo alfabético final
- ✅ Tratamento de divisão por zero com `ValueError`

---

## Project Structure

### Documentation
```text
specs/001-conversao-lote-cripto/
├── spec.md
├── plan.md
└── tasks.md
```

### Source Code & Tests
```text
src/
├── __init__.py
├── models.py
├── crypto_service.py
├── conversor_moeda.py
├── batch_processor.py
├── report_generator.py
└── main.py

tests/
├── __init__.py
├── test_conversor_moeda.py
├── test_crypto_service.py
├── test_batch_processor.py
├── test_main.py
└── test_acceptance.py
```
