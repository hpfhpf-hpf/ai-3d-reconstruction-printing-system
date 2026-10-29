from PyQt5 import QtWidgets, QtGui, QtCore
from common.enum import PolicyEnum
from enum import Enum


class PolicyPreset:
    Horizontal, Vertical = 0, 1  # 策略维度标识
    Policies = {
        'Preferred': QtWidgets.QSizePolicy.Preferred,
        'Expanding': QtWidgets.QSizePolicy.Expanding,
        'Fixed': QtWidgets.QSizePolicy.Fixed,
        'Minimum': QtWidgets.QSizePolicy.Minimum,
    }

    @classmethod
    def get_policy_pair(cls, name):
        parts = name.split('_')
        return (
            cls.Policies[parts[cls.Horizontal]],
            cls.Policies[parts[cls.Vertical]]
        )


def create_sizePolicy(H_V: PolicyEnum):
    return QtWidgets.QSizePolicy(*PolicyPreset.get_policy_pair(H_V.value))


def create_spaceItem(H_V: PolicyEnum, isV=True):
    if isV:
        return QtWidgets.QSpacerItem(40, 20, *PolicyPreset.get_policy_pair(H_V.value))
    else:
        return QtWidgets.QSpacerItem(20, 40, *PolicyPreset.get_policy_pair(H_V.value))


class FontPreset(Enum):
    Size8 = 8
    Size10 = 10
    Size12 = 12
    Size14 = 14
    Size16 = 16
    Size12_YY = (12, "幼圆")
    Size14_YY = (14, "幼圆")
    Size12_WRYH = (12, "微软雅黑")
    Size14_WRYH = (14, "微软雅黑")
    Size16_WRYH = (16, "微软雅黑")

    def __init__(self, size, family=None):
        self.font = QtGui.QFont()
        self.font.setPointSize(size)
        if family:
            self.font.setFamily(family)


def create_spinBox(name, groupBox, sizePolicy, maximum, step=1, current=0, font=None):
    widget = QtWidgets.QSpinBox(groupBox)
    widget.setObjectName(name)
    sizePolicy.setHeightForWidth(widget.sizePolicy().hasHeightForWidth())
    if font is not None:
        widget.setFont(font)
    widget.setMaximum(maximum)
    widget.setSingleStep(step)
    widget.setValue(current)
    return widget
