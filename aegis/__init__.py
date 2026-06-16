"""AEGIS — Adaptive Executive Guardian Intelligence System.

자비스(J.A.R.V.I.S.) 스타일의 개인 비서 (초안).
"""

from .assistant import Aegis
from .persona import AEGIS_FULLNAME

__all__ = ["Aegis", "AEGIS_FULLNAME"]
__version__ = "0.1.0"
