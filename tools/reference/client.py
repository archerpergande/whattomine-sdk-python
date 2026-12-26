"""Public method names for the documentation renderer only."""

from unofficial_whattomine._sync.resources.algorithms import Algorithms as algorithms
from unofficial_whattomine._sync.resources.asics import ASICs as asics
from unofficial_whattomine._sync.resources.calculations import Calculations as calculations
from unofficial_whattomine._sync.resources.coins import Coins as coins
from unofficial_whattomine._sync.resources.custom_asics import CustomASICs as custom_asics
from unofficial_whattomine._sync.resources.custom_gpus import CustomGPUs as custom_gpus
from unofficial_whattomine._sync.resources.gpus import GPUs as gpus
from unofficial_whattomine._sync.resources.nicehash import NiceHash as nicehash

__all__ = [
    "algorithms",
    "asics",
    "calculations",
    "coins",
    "custom_asics",
    "custom_gpus",
    "gpus",
    "nicehash",
]
