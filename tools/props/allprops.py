"""Every module with props in it."""
import importlib, os
for m in ('finds', 'finds2', 'supplies', 'items', 'items2', 'items3', 'places'):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), m + '.py')): importlib.import_module(m)
