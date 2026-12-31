"""Module holding event dispatcher class."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pyglet.event import EventDispatcher as _EventDispatcher

if TYPE_CHECKING:
	from .scene import Scene
	from .types import EventHandler


class EventDispatcher(_EventDispatcher):
	"""Fork of `pyglet.event.EventDispatcher` allowing for automatic integration with pgm.

	Constant Vars:
	- `.EVENT_TYPES`: Place events that will be dispatched by object here

	Methods:
	- `.register_events`: register all events from `.EVENT_TYPES` at once
	- `.bind_events`: Bind **kwargs and scene methods
	"""

	#* CONSTS
	EVENT_TYPES: tuple[()] | tuple[str, ...] = ()
	"""The event names that a widget can dispatch"""

	#* Instance vars
	scene: Scene | None
	"""The scene the dispatcher is from."""

	#* Private vars
	_events_registered = False
	"""Holds whether events have been registered yet"""

	@classmethod
	def register_events(cls) -> None:
		"""Register event types for class."""
		# Don't add if None to register or already registered
		if cls._events_registered or not cls.EVENT_TYPES:
			return

		# Register all event types beforehand
		for event in cls.EVENT_TYPES:
			cls.register_event_type(event)
		cls._events_registered = True

	def bind_events(self, **kwargs: EventHandler) -> None:
		"""Bind scene and kwarg events to widget. **kwargs must be in `.EVENT_TYPES`.

		Args:
			kwargs (EventDispatcher):
				The event handlers to attach. Has priority over scene implementation.
		"""
		# First check for kwargs to overwrite
		for event, func in kwargs.items():
			if event in self.EVENT_TYPES:
				self.set_handler(event, func)
			else:
				raise ValueError(
					f'Event name {event} not in {self.__class__.__name__}.EVENT_TYPES = {self.EVENT_TYPES}.'
				)

		# Next check for scene-wide implementation
		if not hasattr(self, 'scene'):
			return
		for event in self.EVENT_TYPES:
			# Already added above
			if event in kwargs:
				continue
			# Check if scene has an implementation with same name
			if callable(func := getattr(self.scene, event, None)):  # type: ignore[assignment]
				self.set_handler(event, func)
