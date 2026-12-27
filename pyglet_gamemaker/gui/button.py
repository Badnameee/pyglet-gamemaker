"""Module holding Button widget class.

Use `~pgm.gui.Button` instead of `~pgm.gui.button.Button`.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

from pyglet.gui import PushButton as _PushButton

from ..sprite.sprite_sheet import SpriteSheet
from ..types import (
	FLOAT_REGEX,
	AnchorXDynamicPresetValues,
	AnchorYDynamicPresetValues,
	ButtonStatus,
)
from .widget import Widget

if TYPE_CHECKING:
	from pyglet.graphics import Batch, Group
	from pyglet.image import AbstractImage

	from ..resources import DefaultResources
	from ..scene import Scene
	from ..types import Anchor, AnchorX, AnchorY, EventHandler, Point2D
	from ..window import Window


class Button(_PushButton, Widget):
	"""A basic 2D button.

	See `~pgm.base_object.BaseObject` for information regarding anchoring.

	Button has three statuses: 'unpressed', 'hover', and 'pressed'.

	Takes a sprite sheet (using `~pgm.sprite.sprite_sheet.Spritesheet`) to render the button.
	Sprite sheet must have images in a row for all of the statuses in above order.

	When creating object, give the starting index of the button images.
	For example, passing 0 will assign the following: unpressed: 0, hover: 1, pressed: 2

	Dispatches:
	- `on_half_click` when pressed.
	- `on_full_click` when pressed and released without mouse moving off.

	Use kwargs to attach event handlers.
	"""

	#* CONSTS
	EVENT_TYPES = 'on_half_click', 'on_full_click'

	#* Instance vars
	unpressed_img: AbstractImage
	"""Image of unpressed button"""
	hover_img: AbstractImage
	"""Image of hovered button"""
	pressed_img: AbstractImage
	"""Image of pressed button"""
	image_sheet: SpriteSheet
	"""Entire sprite sheet used"""
	status: ButtonStatus = ButtonStatus.UNPRESSED
	"""Status of button"""

	#* Private vars
	_last_mouse_pos: tuple[int, int] = 0, 0
	_prev_status: ButtonStatus

	def __init__(
		self,
		ID: str,
		image_sheet: SpriteSheet | DefaultResources,
		image_start: str | int = 0,
		x: str | float | None = None,
		y: str | float | None = None,
		window: Window | None = None,
		scene: Scene | None = None,
		batch: Batch | None = None,
		group: Group | None = None,
		anchor: Anchor = (0, 0),
		dispatch: bool = True,
		mouse_detection: bool = True,
		**kwargs: EventHandler,
	) -> None:
		"""Create a button.

		Args:
			ID (str):
				Name/ID of widget.
			image_sheet (SpriteSheet | DefaultResources):
				SpriteSheet with the button images.
			image_start (str | int, optional):
				The starting index of the button images.
				Defaults to 0.
			x (str | float, optional):
				Anchored x position. Can be set through `Scene.WIDGET_POS` if scene is provided.
				Defaults to None.
			y (str | float, optional):
				Anchored y position. Can be set through `Scene.WIDGET_POS` if scene is provided.
				Defaults to None.
			window (Window, optional):
				Window for attaching self. Required if binding mouse events.
				Defaults to `scene.window` if scene is provided, else None.
			scene (Scene, optional):
				The scene the widget is from.
				Defaults to None.
			batch (Batch, optional):
				Batch for rendering.
				Defaults to `scene.batch` if scene is provided, else None.
			group (Group, optional):
				Group for rendering.
				Defaults to `scene.main_group` if scene is provided, else None.
			anchor (Anchor, optional):
				Anchor position. See `~pgm.gui.Button` for more info on anchor values.
				Defaults to (0, 0).
			dispatch (bool, optional):
				If False, don't dispatch events to handlers (may also improve performance). See `~pgm.gui.Button` for more info.
				Defaults to True.
			mouse_detection (bool, optional):
				If False, don't attach events (e.g. mouse) to window.
				Event handlers can still be manually invoked.
				Defaults to True.
			kwargs (EventHandler):
				Event handlers to attach. Has priority over scene implementation. (name=func, see `.EVENT_TYPES` for event names)
		"""
		self.ID = ID
		self.scene = scene

		# Verify scene attrs
		self.window = self._verify_window(window, necessary=mouse_detection)
		x, y = self._verify_pos(x, y)
		batch = self._verify_batch(batch)
		group = self._verify_group(group, 'button_group')

		# Extract images from sheet
		self._parse_sheet(
			image_sheet,
			image_start,
		)

		super().__init__(
			x,  # type: ignore[arg-type]
			y,  # type: ignore[arg-type]
			self.pressed_img,
			self.unpressed_img,
			self.hover_img,
			batch=batch,
			group=group,
		)

		self.initial_pos = self.pos = x, y
		self.initial_anchor = self.anchor = anchor
		self.dispatch = dispatch
		self.mouse_detection = mouse_detection

		# Register events
		self.register_events()
		# Adds event handler for mouse events
		if mouse_detection:
			self.bind_mouse()
		# Bind user kwargs
		if dispatch:
			self.bind_events(**kwargs)

	def reset(
		self,
		pos: bool = True,
		anchor: bool = True,
		scale: bool = True,
	) -> None:
		"""Reset entry to initial state. Optional arguments control which parts get reset.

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
			self.scale = 1

	def update_sheet(
		self,
		image_sheet: SpriteSheet | DefaultResources | None,
		image_start: str | int = 0,
	) -> None:
		"""Update the sheet of the button.

		Args:
			image_sheet (SpriteSheet | DefaultResources, optional):
				New sheet. If None passed, keep previous sheet.
				Defaults to None.
			image_start (str | int, optional):
				New start position.
				Defaults to 0.
		"""
		self._parse_sheet(image_sheet, image_start)
		self._calc_anchor()

	def _parse_sheet(
		self, image_sheet: SpriteSheet | DefaultResources | None, image_start: str | int
	) -> None:
		# Parse a sheet into individual images and store them.

		# If new sheet, reparse
		if image_sheet:
			self.image_sheet = (
				image_sheet
				if isinstance(image_sheet, SpriteSheet)
				else image_sheet.value
			)

		start = (
			self.image_sheet.lookup[image_start]
			if isinstance(image_start, str)
			else image_start
		)
		self.unpressed_img, self.hover_img, self.pressed_img = self.image_sheet[
			start : start + 3
		]  # type: ignore[misc] # mypy cannot determine this slice will ALWAYS return a list

	def _update_status(self, x: int, y: int) -> None:
		# Update the status of the button given mouse position
		self._prev_status = self.status

		# Pressed
		if self.value:
			if self.status != ButtonStatus.PRESSED:
				if self.dispatch:
					self.dispatch_event('on_half_click', self)
				self.status = ButtonStatus.PRESSED

		# Hovered
		elif self._check_hit(x, y):
			if self.status == ButtonStatus.PRESSED and self.dispatch:
				self.dispatch_event('on_full_click', self)
			self.status = ButtonStatus.HOVER

		# Unpressed
		else:
			self.status = ButtonStatus.UNPRESSED

	def _calc_anchor(self) -> None:
		anchor_x: float = self._anchor[0]
		anchor_y: float = self._anchor[1]

		# Dynamic
		if isinstance(self.raw_anchor[0], str):
			# Original dynamic anchor
			if self.raw_anchor[0] in AnchorXDynamicPresetValues:
				anchor_x = self.CONVERT_DYNAMIC[self.raw_anchor[0]] * self._width  # type: ignore[index]
			elif re.fullmatch(FLOAT_REGEX, self.raw_anchor[0]):
				anchor_x = float(self.raw_anchor[0]) * self._width
			else:
				raise ValueError(
					f'"Text.anchor_x" must be either one of {AnchorXDynamicPresetValues} or a string representing a float, not "{self.raw_anchor[0]}".'
				)
		# Static
		if isinstance(self.raw_anchor[0], float | int):
			anchor_x = self.raw_anchor[0]

		# Dynamic
		if isinstance(self.raw_anchor[1], str):
			# Original dynamic anchor
			if self.raw_anchor[1] in AnchorYDynamicPresetValues:
				anchor_y = self.CONVERT_DYNAMIC[self.raw_anchor[1]] * self._height  # type: ignore[index]
			elif re.fullmatch(FLOAT_REGEX, self.raw_anchor[1]):
				anchor_y = float(self.raw_anchor[1]) * self._height
			else:
				raise ValueError(
					f'"Text.anchor_y" must be either one of {AnchorYDynamicPresetValues} or a string representing a float, not "{self.raw_anchor[1]}".'
				)
		# Static
		if isinstance(self.raw_anchor[1], float | int):
			anchor_y = self.raw_anchor[1]

		self._anchor = anchor_x, anchor_y

		# Refresh position
		self.pos = self._pos

	def _on_mouse_press(self, x: int, y: int, buttons: int, modifiers: int) -> bool:
		if not self.enabled:
			return False
		self._last_mouse_pos = x, y
		super().on_mouse_press(x, y, buttons, modifiers)
		self._update_status(x, y)
		return False

	def _on_mouse_motion(self, x: int, y: int, dx: int, dy: int) -> bool:
		if not self.enabled:
			return False
		self._last_mouse_pos = x, y
		super().on_mouse_motion(x, y, dx, dy)
		self._update_status(x, y)
		return False

	def _on_mouse_release(self, x: int, y: int, buttons: int, modifiers: int) -> bool:
		if not self.enabled:
			return False
		self._last_mouse_pos = x, y
		super().on_mouse_release(x, y, buttons, modifiers)
		self._update_status(x, y)
		return False

	def _on_mouse_drag(
		self, x: int, y: int, dx: int, dy: int, buttons: int, modifiers: int
	) -> bool:
		if not self.enabled:
			return False
		self._last_mouse_pos = x, y
		super().on_mouse_drag(x, y, dx, dy, buttons, modifiers)
		self._update_status(x, y)
		return False

	def enable(self, *args: Any, **kwargs: Any) -> None:  # noqa: D102
		self.enabled = True

	def disable(self) -> None:  # noqa: D102
		self.enabled = False

	@property  # type: ignore[override]
	def x(self) -> float:
		"""X position of the anchor point.

		To set both `.x` and `.y`, use `.pos`
		"""
		return self._pos[0]

	@x.setter
	def x(self, val: float) -> None:
		self._pos = val, self._pos[1]
		_PushButton.x.fset(self, val - self._anchor[0])  # type: ignore[attr-defined]
		# Sync status
		self._on_mouse_motion(*self._last_mouse_pos, 0, 0)

	@property  # type: ignore[override]
	def y(self) -> float:
		"""Y position of the anchor point.

		To set both `.x` and `.y`, use `.pos`
		"""
		return self._pos[1]

	@y.setter
	def y(self, val: float) -> None:
		self._pos = self._pos[0], val
		_PushButton.y.fset(self, val - self._anchor[1])  # type: ignore[attr-defined]
		# Sync status
		self._on_mouse_motion(*self._last_mouse_pos, 0, 0)

	@property
	def pos(self) -> Point2D:
		"""The anchor position."""
		return self._pos

	@pos.setter
	def pos(self, val: Point2D) -> None:
		self._pos = val
		self.position = val[0] - self._anchor[0], val[1] - self._anchor[1]  # type: ignore[assignment] # bro widget can take float
		# Sync status
		self._on_mouse_motion(*self._last_mouse_pos, 0, 0)

	@property
	def anchor_x(self) -> float:
		"""X position of widget anchor offset.

		Can be set in px or dynamic.

		To set both `.anchor_x` and `.anchor_y`, use `.anchor`
		"""
		return self._anchor[0]

	@anchor_x.setter
	def anchor_x(self, val: AnchorX) -> None:
		self.raw_anchor = val, self._anchor[1]
		self._calc_anchor()
		# Sync status
		self._on_mouse_motion(*self._last_mouse_pos, 0, 0)

	@property
	def anchor_y(self) -> float:
		"""Y position of widget anchor offset.

		Can be set in px or dynamic.

		To set both `.anchor_x` and `.anchor_y`, use `.anchor`
		"""
		return self._anchor[1]

	@anchor_y.setter
	def anchor_y(self, val: AnchorY) -> None:
		self.raw_anchor = self._anchor[0], val
		self._calc_anchor()
		# Sync status
		self._on_mouse_motion(*self._last_mouse_pos, 0, 0)

	@property
	def anchor(self) -> Point2D:
		"""Widget anchor offset.

		Can be set in px or dynamic.
		"""
		return self._anchor

	@anchor.setter
	def anchor(self, val: Anchor) -> None:
		self.raw_anchor = val
		self._calc_anchor()
		# Sync status
		self._on_mouse_motion(*self._last_mouse_pos, 0, 0)

	@property
	def width(self) -> int:  # noqa: D102
		return self._width

	@property
	def height(self) -> int:  # noqa: D102
		return self._height

	@property
	def visible(self) -> bool:
		"""If True, button will be visible."""
		return self._sprite.visible

	@visible.setter
	def visible(self, val: bool) -> None:
		self._sprite.visible = val

	@property
	def scale(self) -> float:
		"""The scale factor of the button."""
		return self._scale

	@scale.setter
	def scale(self, val: float) -> None:
		self._width = int(self.unpressed_img.width * val)
		self._height = int(self.unpressed_img.height * val)
		self._sprite.scale = self._scale = val
		self._calc_anchor()

	def __str__(self) -> str:
		return f'Button("{self.ID}"): {self.pos} @ {self.scale}x scale | {self.raw_anchor} anchored'
