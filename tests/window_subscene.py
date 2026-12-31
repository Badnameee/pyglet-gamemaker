from __future__ import annotations

import os
import sys

sys.path.append(os.getcwd())

from typing import Any

from pyglet_gamemaker import colors
from pyglet_gamemaker.collision.rect import Rect
from pyglet_gamemaker.gui.text_button import TextButton
from pyglet_gamemaker.resources import DefaultResources
from pyglet_gamemaker.scene import Scene
from pyglet_gamemaker.window import Window


class TestScene(Scene):
	WIDGET_POS = {'Button': ('.5', '.5')}

	DEFAULT_FONT_INFO = None, 40, None

	def __init__(self, name, bg_color):
		super().__init__(name)
		self.bg_color = bg_color

	def initialize(self):
		self.bg = Rect(
			'BG',
			0,
			0,
			self.window.width,
			self.window.height,
			self.bg_color,
			scene=self,
		)
		self.pause_button = TextButton(
			'Button',
			DefaultResources.large_button,
			0,
			'Pause',
			scene=self,
			button_anchor=('.5', '.5'),
			text_anchor=('.5', '.5'),
			hover_enlarge=5,
		)

		self.pause_menu = PauseMenu('PauseMenu', 100, self)

	def on_half_click(self, button):
		print(f'{self.__class__.__name__}: "{button.ID}" was clicked!')

	def on_full_click(self, button):
		print(f'{self.__class__.__name__}: "{button.ID}" was fully pressed!')
		self.set_subscene(self.pause_menu)

	def enable(self, *args: Any, **kwargs: Any):
		print(f'{self.__class__.__name__} enabled')
		self.pause_button.enable()

	def disable(self):
		print(f'{self.__class__.__name__} disabled')
		self.pause_button.disable()


class PauseMenu(Scene):
	WIDGET_POS = {
		'Continue': ('.5', '.7'),
		'Quit': ('.5', '.3'),
	}

	DEFAULT_FONT_INFO = None, 40, None

	def __init__(self, name, bg_opacity, parent):
		super().__init__(name)
		self.bg_opacity = bg_opacity
		self.parent = parent
		self.set_window(parent.window)

	def initialize(self):
		self.bg = Rect(
			'BG',
			0,
			0,
			self.window.width,
			self.window.height,
			(0, 0, 0, self.bg_opacity),
			scene=self,
		)
		self.continue_button = TextButton(
			'Continue',
			DefaultResources.large_button,
			0,
			'Continue',
			scene=self,
			button_anchor=('.5', '.5'),
			text_anchor=('.5', '.5'),
			hover_enlarge=5,
		)
		self.quit_button = TextButton(
			'Quit',
			DefaultResources.large_button,
			0,
			'Quit',
			scene=self,
			button_anchor=('.5', '.5'),
			text_anchor=('.5', '.5'),
			hover_enlarge=5,
		)

	def on_half_click(self, button):
		print(f'{self.__class__.__name__}: "{button.ID}" was clicked!')

	def on_full_click(self, button):
		print(f'{self.__class__.__name__}: "{button.ID}" was fully pressed!')
		if button.ID == 'Continue':
			self.set_subscene(None)
		else:
			self.window.close()

	def enable(self, *args: Any, **kwargs: Any):
		print(f'{self.__class__.__name__} enabled')
		self.continue_button.enable()
		self.quit_button.enable()

	def disable(self):
		print(f'{self.__class__.__name__} disabled')
		self.continue_button.disable()
		self.quit_button.disable()


window = Window(640, 480)
window.add_scene(TestScene('TestScene', colors.ORANGE))
window.run()
