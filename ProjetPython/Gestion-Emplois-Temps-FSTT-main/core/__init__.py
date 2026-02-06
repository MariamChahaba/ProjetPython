"""
Core Module - Business Logic Layer for Schedule Management System

This module contains the core scheduling algorithms and utilities:
- ConflictDetector: Detects scheduling conflicts
- RoomOptimizer: Optimizes room selection
- ScheduleGenerator: Main schedule generation algorithm
"""

from core.conflict_detector import ConflictDetector
from core.room_optimizer import RoomOptimizer
from core.schedule_generator import ScheduleGenerator

__all__ = [
    'ConflictDetector',
    'RoomOptimizer',
    'ScheduleGenerator',
]

__version__ = '1.0.0'
