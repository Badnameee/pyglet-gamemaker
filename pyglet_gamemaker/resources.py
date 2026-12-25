"""Module storing default resources used in the package.

Use `~pgm.DefaultResources` instead of `~pgm.resources.DefaultResources`.
"""

from __future__ import annotations

from enum import Enum
from pathlib import Path

import pyglet

from .sprite.sprite_sheet import SpriteSheet

__all__ = ['DefaultResources']

_script_home = str(Path(__file__).resolve().parent)

_media_folder = 'assets'  # Required because can be imported from anywhere
_default_resources_loader = pyglet.resource.Loader([_media_folder], _script_home)


class DefaultResources(Enum):
	"""The default resources of the package; are instances of SpriteSheet."""

	button = SpriteSheet(
		'Default Button.png',
		3,
		1,
		loader=_default_resources_loader,
	)
	circle_button = SpriteSheet(
		'Default Circle Button.png',
		3,
		1,
		loader=_default_resources_loader,
	)

	large_button = SpriteSheet(
		'Default Large Button.png',
		3,
		1,
		loader=_default_resources_loader,
	)
	large_circle_button = SpriteSheet(
		'Default Large Circle Button.png',
		3,
		1,
		loader=_default_resources_loader,
	)
