"""
LiveChat to Dataiku Pipeline Package

This package provides functionality to extract data from LiveChat API
and load it into Dataiku DSS for analysis.
"""

from .pipeline import LiveChatDataPipeline

__version__ = "1.0.0"
__all__ = ["LiveChatDataPipeline"]