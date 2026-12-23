# debug_helpers.py
import pprint
import inspect
import importlib

def pp(obj, *, indent=2):
    s = pprint.PrettyPrinter(indent=2).pprint(obj)
    return s

def sh(obj):
  type(obj)
  dir(obj)
  vars(obj)
  pp(obj.__dict__)
  inspect.getmembers(obj)

def rld(md):
  importlib.reload(md)

__all__=['pp', 'sh', 'rld']
