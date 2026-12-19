"""Module holding BaseObject class, the root of most other objects in pgm.

Use `~pgm.BaseObject` instead of `~pgm.base_object.BaseObject`.
"""

from __future__ import annotations

import re
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any

from pyglet_gamemaker.errors import MissingAttr
from pyglet_gamemaker.event_dispatcher import EventDispatcher
from pyglet_gamemaker.types import FLOAT_REGEX

if TYPE_CHECKING:
	from pyglet.graphics import Batch, Group

	from pyglet_gamemaker.scene import Scene
	from pyglet_gamemaker.types import Anchor, AnchorX, AnchorY, FontInfo, Point2D
	from pyglet_gamemaker.window import Window


class BaseObject(EventDispatcher, ABC):
	"""Base class for objects, implemented basic variables and utility methods.

	Vars:
	- `.DEFAULT_FONT_SIZE`: 12pt.
	- `.DEFAULT_FONT_INFO`: (None, 12pt., 'normal')
	- `.ID`
	- `.window`
	- `.scene`

	Methods:
	- `._process_font_info()`
	- `.verify_...()`: 'pos', 'window', 'batch', 'group'
	- `._convert_dynamic_pos()`
	"""

	#* CONSTS
	DEFAULT_FONT_SIZE: int = 12
	"""Default pyglet/pgm font size"""
	DEFAULT_FONT_INFO: FontInfo = None, DEFAULT_FONT_SIZE, 'normal'
	"""The default font info"""

	#* Instance vars
	ID: str
	"""The unique ID of the object to distinguish it"""
	window: Window | None
	"""Window object is associated with"""
	scene: Scene | None
	"""The scene the object is from."""

	def _process_font_info(self, font: FontInfo) -> FontInfo:
		"""Add default values to font info, can use scene.

		Args:
			font (FontInfo):
				The user-provided font

		Returns:
			FontInfo: The processed font info
		"""
		# Get default font
		default_font = (
			self.scene.DEFAULT_FONT_INFO if self.scene else self.DEFAULT_FONT_INFO
		)

		# Applies defaults to font info if needed
		new = []
		for i, default in enumerate(default_font):
			# In range, use default is no data in user-given info
			if i < len(font):
				new.append(font[i] or default)
			# Out of range, use default
			else:
				new.append(default)

		return tuple(new)  # type: ignore[return-value]

	def _pos_is_dynamic(self, x: float | None, y: float | None) -> bool:
		"""Return True if pos is dynamic.

		Args:
			x (float | None):
				x pos of object
			y (float | None):
				y pos of object

		Returns:
			bool: True if pos if dynamic
		"""
		#* Gray areas are considered not dynamic

		# Actual numbers passed in
		if x is not None and y is not None:
			return False

		# No WIDGET_POS for item, gray area
		if self.scene is None or self.ID not in self.scene.WIDGET_POS:
			return False

		if x is None and isinstance(self.scene.WIDGET_POS[self.ID][0], str):
			return True
		if y is None and isinstance(self.scene.WIDGET_POS[self.ID][1], str):  # noqa: SIM103
			return True

		return False

	def _verify_pos(
		self, x: float | None, y: float | None, x_name: str = 'x', y_name: str = 'y'
	) -> Point2D:
		"""Verify pos is set either in arg or in scene, returning verified pos.

		Args:
			x (float | None):
				x pos of object
			y (float | None):
				y pos of object
			x_name (str, optional):
				Name of arg to propagate to error.
				Defaults to 'x'.
			y_name (str, optional):
				Name of arg to propagate to error.
				Defaults to 'y'.

		Returns:
			Point2D: New xy pos
		"""
		if x is None:
			if self.scene is None:
				raise MissingAttr(self, x_name)
			if self.ID not in self.scene.WIDGET_POS:
				raise ValueError(
					f'"{self.ID}" is not in `{self.scene.__class__.__name__}.WIDGET_POS` = {self.scene.WIDGET_POS}.'
				)
			x = self.scene.WIDGET_POS[self.ID][0]  # type: ignore[assignment]
		if y is None:
			if self.scene is None:
				raise MissingAttr(self, y_name)
			if self.ID not in self.scene.WIDGET_POS:
				raise ValueError(
					f'"{self.ID}" is not in `{self.scene.__class__.__name__}.WIDGET_POS` = {self.scene.WIDGET_POS}.'
				)
			y = self.scene.WIDGET_POS[self.ID][1]  # type: ignore[assignment]

		return self._convert_dynamic_pos(x, y)  # type: ignore[arg-type]

	def _verify_window(
		self, window: Window | None, name: str = 'window', necessary: bool = False
	) -> Window | None:
		"""Verify window is set either in arg or in scene, reterning verified window.

		Args:
			window (Window | None):
				Window of object
			name (str, optional):
				Name of arg to propagate to error.
				Defaults to 'window'.
			necessary (bool, optional):
				If True, window is necessary, if False, can return None.
				Defaults to False.

		Returns:
			Window | None: New window, or None if not necessary and not found
		"""
		if not window and not self.scene:
			if necessary:
				raise MissingAttr(self, name)
			return None
		return window or self.scene.window  # type: ignore[union-attr]

	def _verify_batch(
		self, batch: Batch | None, name: str = 'batch', necessary: bool = False
	) -> Batch | None:
		"""Verify batch is set either in arg or in scene, reterning verified batch.

		Args:
			batch (Batch | None):
				Batch of object
			name (str, optional):
				Name of arg to propagate to error.
				Defaults to 'batch'.
			necessary (bool, optional):
				If True, batch is necessary, if False, can return None.
				Defaults to False.

		Returns:
			Batch | None: New batch, or None if not necessary and not found
		"""
		if not batch and not self.scene:
			if necessary:
				raise MissingAttr(self, name)
			return None
		return batch or self.scene.batch  # type: ignore[union-attr]

	def _verify_group(
		self,
		group: Group | None,
		name: str = 'group',
		attr_name: str = 'UI_group',
		necessary: bool = False,
	) -> Group | None:
		"""Verify group is set either in args or in scene, reterning verified group.

		Args:
			group (Group | None):
				Group of object
			name (str, optional):
				Name of arg to propagate to error.
				Defaults to 'group'.
			attr_name (str, optional):
				If True, use scene.{attr_name} to get default group.
				Defaults to 'UI_group'.
			necessary (bool, optional):
				If True, group is necessary, if False, can return None.
				Defaults to False.

		Returns:
			Group | None: New group, or None if not necessary and not found
		"""
		if not group and not self.scene and not hasattr(self.scene, attr_name):
			if necessary:
				raise MissingAttr(self, name)
			return None
		return group or getattr(self.scene, attr_name)

	def _convert_dynamic_pos(self, x: str | float, y: str | float) -> Point2D:
		"""Convert a possibly dynamic position into static.

		Args:
			x (str | float):
				x pos
			y (str | float):
				y pos

		Returns:
			Point2D: Static position
		"""
		# Dynamic
		if isinstance(x, str):
			if re.fullmatch(FLOAT_REGEX, x):
				if not self.window:
					raise MissingAttr(self, 'window')
				x = float(x) * self.window.width

			else:
				raise TypeError(
					f'"{self.__class__.__name__}({self.ID}).x" must be a string representing a float, not "{x}".'
				)

		# Dynamic
		if isinstance(y, str):
			if re.fullmatch(FLOAT_REGEX, y):
				if not self.window:
					raise MissingAttr(self, 'window')
				y = float(y) * self.window.height

			else:
				raise TypeError(
					f'"{self.__class__.__name__}({self.ID}).y" must be a string representing a float, not "{y}".'
				)

		return x, y  # type: ignore[return-value]

	def add_trigger_to_physics_backend(self) -> None:
		"""Attempt to add a TRIGGER to the physics backend. Do not call on non-trigger objects."""
		if not self.window:
			raise TypeError(
				f'{self.__class__.__name__}({self.ID}) must have a window to add to physics backend. To disable, use "_auto_collide=False".'
			)
		if not self.scene:
			raise TypeError(
				f'{self.__class__.__name__}({self.ID}) must have a scene to add to physics backend. To disable, use "_auto_collide=False".'
			)
		self.window.add_trigger(self.scene, self)  # type: ignore[arg-type] # Cannot insert guard statement without circular import

	@abstractmethod
	def _calc_anchor(self) -> None:
		"""Calculate new anchor and sync position."""

	@abstractmethod
	def enable(self, *args: Any, **kwargs: Any) -> None:
		"""Enable object. Can take aribtrary data from previous scene."""

	@abstractmethod
	def disable(self) -> None:
		"""Disable object."""

	@property
	@abstractmethod
	def x(self) -> float:
		"""X position of object's anchor point.

		To set both `.x` and `.y`, use `.pos`
		"""

	@x.setter
	@abstractmethod
	def x(self, val: float) -> None: ...

	@property
	@abstractmethod
	def y(self) -> float:
		"""Y position of object's anchor point.

		To set both `.x` and `.y`, use `.pos`
		"""

	@y.setter
	@abstractmethod
	def y(self, val: float) -> None: ...

	@property
	@abstractmethod
	def pos(self) -> Point2D:
		"""Widget's anchor point."""

	@pos.setter
	@abstractmethod
	def pos(self, val: Point2D) -> None: ...

	@property
	@abstractmethod
	def anchor_x(self) -> float:
		"""X position of object anchor offset.

		Can be set in px or dynamic.

		To set both `.anchor_x` and `.anchor_y`, use `.anchor`
		"""

	@anchor_x.setter
	@abstractmethod
	def anchor_x(self, val: AnchorX) -> None: ...

	@property
	@abstractmethod
	def anchor_y(self) -> float:
		"""Y position of object anchor offset.

		Can be set in px or dynamic.

		To set both `.anchor_x` and `.anchor_y`, use `.anchor`
		"""

	@anchor_y.setter
	@abstractmethod
	def anchor_y(self, val: AnchorY) -> None: ...

	@property
	@abstractmethod
	def anchor(self) -> Point2D:
		"""Widget anchor offset.

		Can be set in px or dynamic.
		"""

	@anchor.setter
	@abstractmethod
	def anchor(self, val: Anchor) -> None: ...
