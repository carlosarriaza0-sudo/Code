"""
loader.py — dynamically loads YOUR strategy file named in config/settings.json.

Lets you keep many strategies in strategies/ and switch between them just by
changing one line of config. No edits to the engine.
"""
import importlib.util
import inspect
import os

from scanner.strategy_base import Strategy


def load_strategy(spec):
    """
    spec examples:
      "strategies/_template.py"            -> first Strategy subclass found
      "strategies/my_strat.py:MyStrategy"  -> a specific class
    """
    path, _, cls_name = spec.partition(":")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Strategy file not found: {path}")
    mod_name = os.path.splitext(os.path.basename(path))[0]
    spec_obj = importlib.util.spec_from_file_location(mod_name, path)
    module = importlib.util.module_from_spec(spec_obj)
    spec_obj.loader.exec_module(module)
    if cls_name:
        return getattr(module, cls_name)()
    for _, obj in inspect.getmembers(module, inspect.isclass):
        if issubclass(obj, Strategy) and obj is not Strategy:
            return obj()
    raise ValueError(f"No Strategy subclass found in {path}")
