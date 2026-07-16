from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    EMPLOYEE = "employee"


class MovementType(str, Enum):
    ENTRY = "entry"
    EXIT = "exit"
