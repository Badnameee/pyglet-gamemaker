"""Stores all custom types used in pgm.

- Point2D: (float, float) - for 2D points
- Point2D: (str | float, str | float) - for dynamic 2D points
- FontInfo: (type, size, weight). See `pyglet.text.Weight` for weight values.
- Axis: Either 'x' or 'y'
- AnchorXDynamicValues: All dynamic preset anchors on x-axis
- AnchorYDynamicValues: All dynamic preset anchors on y-axis
- AnchorXDynamicType: Type representing dynamic preset anchor on x-axis
- AnchorYDynamicType: Type representing dynamic preset anchor on y-axis
- AnchorX: Static, dynamic preset, or dynamic anchor on x-axis
- AnchorY: Static, dynamic preset, or-dynamic anchor on y-axis
- Anchor: (`.AnchorX`, `.AnchorY`)
- Eventhandler: Type for user-made event handlers
- YAMLDict: Type for parsed YAML files
- YAMLIterable: Type for iterable YAML values for custom parsing
- YAMLValidationMode: Types of validation currently supposed by custom YAML parser
- FLOAT_REGEX: Reggular expression used to check if string is simple float
- Color: (int, int, int, (int)) - used for RGB(A) colors
- TriggerSubType: All possible subtypes for hitboxes
- ButtonStatus: All possible button pressing statuses
- TriggerStatus: A bit flag for trigger statuses
- TriggerInteractType: All types of trigger interaction types
- HasHitbox: Protocol Class for an object with a trigger attribute
- HasID: Protocol Class for an object with an ID attribute
"""

from __future__ import annotations

from enum import Enum, Flag, IntEnum, auto

__all__ = [
	'Point2D',
	'DynamicPoint2D',
	'FontInfo',
	'Axis',
	'AnchorXDynamicPresetValues',
	'AnchorYDynamicPresetValues',
	'AnchorXDynamicPresetType',
	'AnchorYDynamicPresetType',
	'AnchorX',
	'AnchorY',
	'Anchor',
	'EventHandler',
	'YAMLDict',
	'YAMLIterable',
	'YAMLValidationMode',
	'FLOAT_REGEX',
	'Color',
	'TriggerSubType',
	'ButtonStatus',
	'TriggerStatus',
	'TriggerInteractType',
	'HasHitbox',
	'HasID',
]


from collections.abc import Callable
from typing import Any, Literal, Protocol, runtime_checkable

Point2D = tuple[float, float]
DynamicPoint2D = tuple[str | float, str | float]
FontInfo = tuple[str | None, int | None] | tuple[str | None, int | None, str | None]
Axis = Literal['x', 'y']
AnchorXDynamicPresetValues = 'left', 'center', 'right'
AnchorYDynamicPresetValues = 'top', 'bottom', 'center'
AnchorXDynamicPresetType = Literal['left', 'center', 'right']
AnchorYDynamicPresetType = Literal['top', 'bottom', 'center']
AnchorX = AnchorXDynamicPresetType | str | float
AnchorY = AnchorYDynamicPresetType | str | float
Anchor = tuple[AnchorX, AnchorY]
EventHandler = Callable[..., Any]
YAMLDict = dict[Any, Any]
YAMLIterable = dict[Any, Any] | list[Any]
YAMLValidationMode = Literal['Spritesheet', 'Anim', 'AnimList']
FLOAT_REGEX = r'[-+]?(\d+(\.\d*)?|\.\d+)([eE][-+]?\d+)?'
Color = tuple[int, int, int] | tuple[int, int, int, int]


class TriggerSubType(Enum):
	"""All possible subtypes for hitboxes."""

	NONE = auto()
	RECT = auto()
	CIRCLE = auto()
	POINT = auto()


class ButtonStatus(Enum):
	"""All possible button pressing statuses."""

	UNPRESSED = auto()
	HOVER = auto()
	PRESSED = auto()


class TriggerStatus(Flag):
	"""All possible trigger statuses, as a bit flag.

	`.MOUSE_NOHIT` or `.MOUSE_HIT`: Whether mouse is overlapping trigger
	`.MOUSE_NOPRESS` or `.MOUSE_PRESS`: Whether mouse is overlapping trigger
	`.TRIGGER_NOHIT` or `.TRIGGER_HIT`: Whether anything is overlapping trigger
	"""

	MOUSE_NOHIT = auto()
	MOUSE_HIT = auto()
	MOUSE_NOPRESS = auto()
	MOUSE_PRESS = auto()
	TRIGGER_NOHIT = auto()
	TRIGGER_HIT = auto()


class TriggerInteractType(IntEnum):
	"""All possible trigger collision types."""

	# Numbers set manually for collision tag calculation, as smaller numbers will overpower higher ones.
	NONE = 1
	OVERLAP = 2
	COLLIDE = 3


class TriggerMouseInteractType(Enum):
	"""All possible ways mouse can interact with trigger."""

	HOVER = auto()
	PRESS = auto()
	RELEASE = auto()


@runtime_checkable
class HasHitbox(Protocol):
	"""Protocol Class for an object with a trigger attribute."""

	trigger: Trigger


@runtime_checkable
class HasID(Protocol):
	"""Protocol Class for an object with an ID attribute."""

	ID: str


from .collision.trigger import Trigger
