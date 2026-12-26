"""Module holding base Widget class.

Use `~pgm.gui.Widget` instead of `~pgm.gui.widget.Widget`.
"""

from __future__ import annotations

from abc import ABC
from typing import TYPE_CHECKING

from pyglet_gamemaker.base_object import BaseObject

if TYPE_CHECKING:
	from ..types import (
		Anchor,
		Point2D,
	)


class Widget(BaseObject, ABC):
	"""The base class for a Widget. Inherit to create own widget.

	Equivalent to `~pgm.base_object.BaseObject` but more focused on widgets.

	Additional Instance Vars (set at runtime, used by reset()):
	- `.initial_pos`
	- `.initial_anchor`
	- `.initial_scale`

	Additional Methods:
	- `.reset()`: Reset widget to initial state
	"""

	#* Instance vars
	initial_pos: Point2D = 0, 0
	"""Original position of widget"""
	initial_anchor: Anchor = 0, 0
	"""Original anchor offset of widget"""
	initial_scale: float = 1
	"""Original scale offset of widget"""

	def reset(
		self,
		pos: bool = True,
		anchor: bool = True,
		scale: bool = True,
	) -> None:
		"""Reset widget to initial state. Args control which parts get reset.

		Args:
			pos (bool, optional):
				If True, reset the position.
				Defaults to True.
			anchor (bool, optional):
				If True, reset the anchoring.
				Defaults to True.
			scale (bool, optional):
				If True, reset the scale.
				Defaults to True.
		"""
		if pos:
			self.pos = self.initial_pos
		if anchor:
			self.anchor = self.initial_anchor
		if scale:
			self.scale = self.initial_scale
