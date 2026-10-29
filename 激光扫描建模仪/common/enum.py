from enum import Enum


class PolicyEnum(Enum):
    Preferred_Preferred = 'Preferred_Preferred'
    Preferred_Expanding = 'Preferred_Expanding'
    Preferred_Fixed = 'Preferred_Fixed'
    Expanding_Preferred = 'Expanding_Preferred'
    Expanding_Expanding = 'Expanding_Expanding'
    Expanding_Fixed = 'Expanding_Fixed'
    Fixed_Preferred = 'Fixed_Preferred'
    Fixed_Expanding = 'Fixed_Expanding'
    Fixed_Fixed = 'Fixed_Fixed'
    Minimum_Expanding = 'Minimum_Expanding'
    Minimum_Preferred = 'Minimum_Preferred'
    Expanding_Minimum = 'Expanding_Minimum'
    Minimum_Fixed = 'Minimum_Fixed'
    Preferred_Minimum = 'Preferred_Minimum'
