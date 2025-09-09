"""
Path Planner Package - Traffic-aware autonomous navigation system
Robotaxi-Binek Otonom Araç Yarışması için geliştirilmiştir.

Bu paket, zone tabanlı navigasyon ve trafik tabela algılama
özellikleri ile donatılmış akıllı yol planlama sistemi sağlar.
"""

__version__ = "1.0.0"
__author__ = "Robotaxi Path Planning Team"
__email__ = "team@robotaxi.com"

from .path_planner import PathPlannerNode

__all__ = ["PathPlannerNode"]