#!/usr/bin/env python3
"""Печатает JSON со стандартного ввода с отступами, не экранируя кириллицу.

Используется в демонстрационных командах вместо `python3 -m json.tool`,
который в поставляемой с macOS версии Python экранирует не-ASCII символы.
"""
import json
import sys

print(json.dumps(json.load(sys.stdin), ensure_ascii=False, indent=2))
