"""Module containing a YAML validator for validating .yaml files."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import pyglet
import yaml
from pyglet.resource import Loader

from ..errors import (
	EmptyConfigFile,
	InvalidConfigFileStructure,
	InvalidConfigValue,
	InvalidConfigValueType,
	MissingConfigKey,
)

if TYPE_CHECKING:
	from collections.abc import Callable

	from ..types import YAMLDict, YAMLValidationMode


class YAMLValidator:
	"""A class to validate .yaml files for a specific format within the scope of the library.

	Raises:
		NotImplementedError: If a validation mode is passed that does not exist
		EmptyConfigFile: Empty config file when you run `.validate()`
		Accumulate other Exceptions (found in `~pgm.errors`) that propagate as a return value
	"""

	file_path: Path
	"""Path to .yaml file"""
	yaml: YAMLDict | None = None
	"""Yaml info"""
	validation_mode: YAMLValidationMode
	"""The validation mode selected. Unchangable."""
	validation_func: Callable[..., list[Exception]]
	"""The validation function associated with mode."""

	def __init__(
		self,
		file_path: Path | str,
		validation_mode: YAMLValidationMode,
		loader: Loader | None = None,
	) -> None:
		"""Create a YAMLValidator.

		Args:
			file_path (Path | str):
				Path to the .yaml file
			validation_mode (YAMLValidationMode):
				The mode of validation. See `~pgm.types.YAMLValidationMode` for all supported modes.
			loader (Loader, optional):
				Custom loader for pyglet resource loading.
				See https://pyglet.readthedocs.io/en/latest/programming_guide/resources.html#multiple-loaders for more information.
				Defaults to pyglet's default resource loader @ `~pyglet.resources._default_loader`.
		"""
		self.file_path, self.validation_mode = Path(file_path), validation_mode
		self._loader = loader or pyglet.resource._default_loader

		match validation_mode:
			case 'AnimList':
				self.validation_func = self._validate_animlist
			case 'Anim':
				self.validation_func = self._validate_anim
			case 'Spritesheet':
				self.validation_func = self._validate_spritesheet
			case _:
				raise NotImplementedError(
					f'{validation_mode} not a currently supported YAML validation type.'
				)

	def validate(self) -> list[Exception]:
		"""Run validation function.

		Returns:
			list[Exception]:
				All exceptions raised during validation
		"""
		# First check for valid file
		with self._loader.file(str(self.file_path)) as file:
			raw_yaml = yaml.safe_load(file)
		if not isinstance(raw_yaml, dict):
			raise InvalidConfigFileStructure(str(self.file_path), dict, type(raw_yaml))
		self.yaml = raw_yaml

		return self.validation_func()

	def _validate_animlist(self) -> list[Exception]:
		# See `~pgm.sprite.animation.AnimationList` for more on format
		# NOTE: Tried to automate this but the validation was too specific

		if not self.yaml:
			raise EmptyConfigFile(self.file_path)

		errors: list[Exception] = []

		# Conditions of .yaml file that affect future validation
		# 	Mitigates cascading errors
		conditions = {
			'rows': False,
			'cols': False,
			'delimiter': False,
			'void': False,
			'anim-data': False,
		}

		self._validate_animlist_row_col(conditions, errors)

		self._validate_animlist_padding(conditions, errors)

		self._validate_animlist_misc_settings(conditions, errors)

		self._validate_animlist_anim_data(conditions, errors)

		self._validate_animlist_data(conditions, errors)

		return errors

	def _validate_animlist_row_col(
		self, conditions: dict[str, bool], errors: list[Exception]
	) -> None:
		if not self.yaml:
			return

		# rows: {int > 0}
		if 'rows' not in self.yaml:
			errors.append(MissingConfigKey('rows'))
		elif not isinstance(self.yaml['rows'], int):
			errors.append(InvalidConfigValueType('rows', int, type(self.yaml['rows'])))
		elif self.yaml['rows'] <= 0:
			errors.append(InvalidConfigValue('rows', '{value} > 0', self.yaml['rows']))
		else:
			conditions['rows'] = True

		# cols: {int > 0}
		if 'cols' not in self.yaml:
			errors.append(MissingConfigKey('cols'))
		elif not isinstance(self.yaml['cols'], int):
			errors.append(InvalidConfigValueType('cols', int, type(self.yaml['cols'])))
		elif self.yaml['cols'] <= 0:
			errors.append(InvalidConfigValue('cols', '{value} > 0', self.yaml['cols']))
		else:
			conditions['cols'] = True

	def _validate_animlist_padding(
		self, conditions: dict[str, bool], errors: list[Exception]
	) -> None:
		if not self.yaml:
			return

		# row-padding: {int >= 0}
		if 'row-padding' not in self.yaml:
			errors.append(MissingConfigKey('row-padding'))
		elif not isinstance(self.yaml['row-padding'], int):
			errors.append(
				InvalidConfigValueType(
					'row-padding', int, type(self.yaml['row-padding'])
				)
			)
		elif self.yaml['row-padding'] < 0:
			errors.append(
				InvalidConfigValue(
					'row-padding', '{value} >= 0', self.yaml['row-padding']
				)
			)

		# col-padding: {int >= 0}
		if 'col-padding' not in self.yaml:
			errors.append(MissingConfigKey('col-padding'))
		elif not isinstance(self.yaml['col-padding'], int):
			errors.append(
				InvalidConfigValueType(
					'col-padding', int, type(self.yaml['col-padding'])
				)
			)
		elif self.yaml['col-padding'] < 0:
			errors.append(
				InvalidConfigValue(
					'col-padding', '{value} >= 0', self.yaml['col-padding']
				)
			)

	def _validate_animlist_misc_settings(
		self, conditions: dict[str, bool], errors: list[Exception]
	) -> None:
		if not self.yaml:
			return

		"""# top-down: {bool}
		if 'top-down' not in self.yaml:
			errors.append(MissingConfigKey('top-down'))
		elif not isinstance(self.yaml['top-down'], bool):
			errors.append(
				InvalidConfigValueType('top-down', bool, type(self.yaml['top-down']))
			)"""

		# delimiter: {str}
		if 'delimiter' not in self.yaml:
			errors.append(MissingConfigKey('delimiter'))
		elif not isinstance(self.yaml['delimiter'], str):
			errors.append(
				InvalidConfigValueType('delimiter', str, type(self.yaml['delimiter']))
			)
		else:
			conditions['delimiter'] = True

		# void: {str}
		if 'void' not in self.yaml:
			errors.append(MissingConfigKey('void'))
		elif not isinstance(self.yaml['void'], str):
			errors.append(InvalidConfigValueType('void', str, type(self.yaml['void'])))
		else:
			conditions['void'] = True

	def _validate_animlist_anim_data(
		self, conditions: dict[str, bool], errors: list[Exception]
	) -> None:
		if not self.yaml:
			return

		# anim-data: {dict}
		if 'anim-data' not in self.yaml:
			errors.append(MissingConfigKey('anim-data'))
		elif not isinstance(self.yaml['anim-data'], dict):
			errors.append(
				InvalidConfigValueType('anim-data', dict, type(self.yaml['anim-data']))
			)

		# anim-data -> {str}: {dict}
		else:
			conditions['anim-data'] = True
			for alias, data in self.yaml['anim-data'].items():
				if not isinstance(alias, str):
					errors.append(
						InvalidConfigValueType(('anim-data', alias), str, type(alias))
					)
				if not isinstance(data, dict):
					errors.append(
						InvalidConfigValueType(('anim-data', alias), dict, type(data))
					)

				# anim-data -> alias: { name: {str}, fps: {float > 0}, loop: {bool} }
				else:
					if 'name' not in self.yaml['anim-data'][alias]:
						errors.append(MissingConfigKey(('anim-data', alias, 'name')))
					elif not isinstance(self.yaml['anim-data'][alias]['name'], str):
						errors.append(
							InvalidConfigValueType(
								('anim-data', alias, 'name'),
								str,
								type(self.yaml['anim-data'][alias]['name']),
							)
						)

					if 'fps' not in self.yaml['anim-data'][alias]:
						errors.append(MissingConfigKey(('anim-data', alias, 'fps')))
					elif not isinstance(
						self.yaml['anim-data'][alias]['fps'], float | int
					):
						errors.append(
							InvalidConfigValueType(
								('anim-data', alias, 'fps'),
								(float, int),
								type(self.yaml['anim-data'][alias]['fps']),
							)
						)
					elif self.yaml['anim-data'][alias]['fps'] <= 0:
						errors.append(
							InvalidConfigValue(
								'col-padding', '{value} >= 0', self.yaml['col-padding']
							)
						)

					if 'loop' not in self.yaml['anim-data'][alias]:
						errors.append(MissingConfigKey(('anim-data', alias, 'loop')))
					elif not isinstance(
						self.yaml['anim-data'][alias]['loop'], bool
					):
						errors.append(
							InvalidConfigValueType(
								('anim-data', 'alias', 'loop'),
								bool,
								type(self.yaml['anim-data'][alias]['loop']),
							)
						)

	def _validate_animlist_data(
		self, conditions: dict[str, bool], errors: list[Exception]
	) -> None:
		if not self.yaml:
			return

		# data: {list}
		if 'data' not in self.yaml:
			errors.append(MissingConfigKey('data'))
		elif not isinstance(self.yaml['data'], list):
			errors.append(InvalidConfigValueType('data', list, type(self.yaml['data'])))

		# data -> list[ {list} * {rows} ]
		else:
			if conditions['rows'] and len(self.yaml['data']) != self.yaml['rows']:
				errors.append(
					InvalidConfigValue(
						'data', f'len() == {self.yaml["rows"]}', len(self.yaml['data'])
					)
				)

			for row_num, row in enumerate(self.yaml['data']):
				# Get row number error message
				row_num_error = f'{{Row #{row_num + 1}}}'

				if not isinstance(row, list):
					errors.append(
						InvalidConfigValueType(('data', row_num_error), list, type(row))
					)

				# data -> list[ list[ ... * {cols} ] ]
				else:
					if conditions['cols'] and len(row) != self.yaml['cols']:
						errors.append(
							InvalidConfigValue(
								('data', row_num_error),
								f'len() == {self.yaml["cols"]}',
								len(self.yaml['data']),
							)
						)

					# data -> list[
					# 	list[
					# 		{
					# 			{alias}{delimiter}{int > 0} | {void}
					# 		} * {cols}
					# ]
					# ]
					for col_num, id in enumerate(row):
						# Get column number error message
						col_num_error = f'{{Col #{col_num + 1}}}'

						if not isinstance(id, str):
							errors.append(
								InvalidConfigValueType(
									('data', row_num_error, col_num_error),
									str,
									type(id),
								)
							)
						else:
							if conditions['void'] and id == self.yaml['void']:
								continue

							if not conditions['delimiter']:
								continue

							alias, delimiter, frame_num = id.partition(
								self.yaml['delimiter']
							)

							if (
								(
									conditions['anim-data']
									and alias not in self.yaml['anim-data']
								)
								or delimiter != self.yaml['delimiter']
								or not frame_num.isdigit()
								or int(frame_num) <= 0
							):
								errors.append(
									InvalidConfigValue(
										('data', row_num_error, col_num_error),
										f'{{alias}}{self.yaml["delimiter"]}{{int > 0}} | {self.yaml["void"]}',
										id,
									)
								)


	def _validate_spritesheet(self) -> list[Exception]:
		# Same as Anim validation but remove a few parts
		# NOTE: Tried to automate this but the validation was too specific

		if not self.yaml:
			raise EmptyConfigFile(self.file_path)

		errors: list[Exception] = []

		# Conditions of .yaml file that affect future validation
		# 	Mitigates cascading errors
		conditions = {
			'rows': False,
			'cols': False,
			'void': False,
		}

		self._validate_spritesheet_row_col(conditions, errors)

		self._validate_spritesheet_padding(conditions, errors)

		self._validate_spritesheet_misc_settings(conditions, errors)

		self._validate_spritesheet_data(conditions, errors)

		return errors

	def _validate_spritesheet_row_col(
		self, conditions: dict[str, bool], errors: list[Exception]
	) -> None:
		self._validate_anim_row_col(conditions, errors)

	def _validate_spritesheet_padding(
		self, conditions: dict[str, bool], errors: list[Exception]
	) -> None:
		self._validate_anim_padding(conditions, errors)

	def _validate_spritesheet_misc_settings(
		self, conditions: dict[str, bool], errors: list[Exception]
	) -> None:
		if not self.yaml:
			return

		# void: {str}
		if 'void' not in self.yaml:
			errors.append(MissingConfigKey('void'))
		elif not isinstance(self.yaml['void'], str):
			errors.append(InvalidConfigValueType('void', str, type(self.yaml['void'])))
		else:
			conditions['void'] = True

	def _validate_spritesheet_data(
		self, conditions: dict[str, bool], errors: list[Exception]
	) -> None:
		if not self.yaml:
			return

		# data: {list}
		if 'data' not in self.yaml:
			errors.append(MissingConfigKey('data'))
		elif not isinstance(self.yaml['data'], list):
			errors.append(InvalidConfigValueType('data', list, type(self.yaml['data'])))

		# data -> list[ {list} * {rows} ]
		else:
			if conditions['rows'] and len(self.yaml['data']) != self.yaml['rows']:
				errors.append(
					InvalidConfigValue(
						'data', f'len() == {self.yaml["rows"]}', len(self.yaml['data'])
					)
				)

			for row_num, row in enumerate(self.yaml['data']):
				# Get row number error message
				row_num_error = f'{{Row #{row_num + 1}}}'

				if not isinstance(row, list):
					errors.append(
						InvalidConfigValueType(('data', row_num_error), list, type(row))
					)

				# data -> list[ list[ ... * {cols} ] ]
				else:
					if conditions['cols'] and len(row) != self.yaml['cols']:
						errors.append(
							InvalidConfigValue(
								('data', row_num_error),
								f'len() == {self.yaml["cols"]}',
								len(self.yaml['data']),
							)
						)

				# Don't need to validate inside because it can be literally anything


	def _validate_anim(self) -> list[Exception]:
		# See `~pgm.sprite.animation.AnimationList` for more on format
		# NOTE: Tried to automate this but the validation was too specific

		if not self.yaml:
			raise EmptyConfigFile(self.file_path)

		errors: list[Exception] = []

		# Conditions of .yaml file that affect future validation
		# 	Mitigates cascading errors
		conditions = {
			'rows': False,
			'cols': False,
			'void': False,
			'anim-data': False,
		}

		self._validate_anim_row_col(conditions, errors)

		self._validate_anim_padding(conditions, errors)

		self._validate_anim_misc_settings(conditions, errors)

		self._validate_anim_anim_data(conditions, errors)

		self._validate_anim_data(conditions, errors)

		return errors

	def _validate_anim_row_col(
		self, conditions: dict[str, bool], errors: list[Exception]
	) -> None:
		if not self.yaml:
			return

		# rows: {int > 0}
		if 'rows' not in self.yaml:
			errors.append(MissingConfigKey('rows'))
		elif not isinstance(self.yaml['rows'], int):
			errors.append(InvalidConfigValueType('rows', int, type(self.yaml['rows'])))
		elif self.yaml['rows'] <= 0:
			errors.append(InvalidConfigValue('rows', '{value} > 0', self.yaml['rows']))
		else:
			conditions['rows'] = True

		# cols: {int > 0}
		if 'cols' not in self.yaml:
			errors.append(MissingConfigKey('cols'))
		elif not isinstance(self.yaml['cols'], int):
			errors.append(InvalidConfigValueType('cols', int, type(self.yaml['cols'])))
		elif self.yaml['cols'] <= 0:
			errors.append(InvalidConfigValue('cols', '{value} > 0', self.yaml['cols']))
		else:
			conditions['cols'] = True

	def _validate_anim_padding(
		self, conditions: dict[str, bool], errors: list[Exception]
	) -> None:
		if not self.yaml:
			return

		# row-padding: {int >= 0}
		if 'row-padding' not in self.yaml:
			errors.append(MissingConfigKey('row-padding'))
		elif not isinstance(self.yaml['row-padding'], int):
			errors.append(
				InvalidConfigValueType(
					'row-padding', int, type(self.yaml['row-padding'])
				)
			)
		elif self.yaml['row-padding'] < 0:
			errors.append(
				InvalidConfigValue(
					'row-padding', '{value} >= 0', self.yaml['row-padding']
				)
			)

		# col-padding: {int >= 0}
		if 'col-padding' not in self.yaml:
			errors.append(MissingConfigKey('col-padding'))
		elif not isinstance(self.yaml['col-padding'], int):
			errors.append(
				InvalidConfigValueType(
					'col-padding', int, type(self.yaml['col-padding'])
				)
			)
		elif self.yaml['col-padding'] < 0:
			errors.append(
				InvalidConfigValue(
					'col-padding', '{value} >= 0', self.yaml['col-padding']
				)
			)

	def _validate_anim_misc_settings(
		self, conditions: dict[str, bool], errors: list[Exception]
	) -> None:
		if not self.yaml:
			return

		# void: {str}
		if 'void' not in self.yaml:
			errors.append(MissingConfigKey('void'))
		elif not isinstance(self.yaml['void'], str):
			errors.append(InvalidConfigValueType('void', str, type(self.yaml['void'])))
		else:
			conditions['void'] = True

	def _validate_anim_anim_data(
		self, conditions: dict[str, bool], errors: list[Exception]
	) -> None:
		if not self.yaml:
			return

		# anim-data: {dict}
		if 'anim-data' not in self.yaml:
			errors.append(MissingConfigKey('anim-data'))
		elif not isinstance(self.yaml['anim-data'], dict):
			errors.append(
				InvalidConfigValueType('anim-data', dict, type(self.yaml['anim-data']))
			)

		# anim-data -> {str}: { fps: {int > 0}, loop: {bool} }
		else:
			conditions['anim-data'] = True

			if 'fps' not in self.yaml['anim-data']:
				errors.append(MissingConfigKey(('anim-data', 'fps')))
			elif not isinstance(
				self.yaml['anim-data']['fps'], float | int
			):
				errors.append(
					InvalidConfigValueType(
						('anim-data', 'fps'),
						(float, int),
						type(self.yaml['anim-data']['fps']),
					)
				)
			elif self.yaml['anim-data']['fps'] <= 0:
				errors.append(
					InvalidConfigValue(
						'col-padding', '{value} >= 0', self.yaml['col-padding']
					)
				)

			if 'loop' not in self.yaml['anim-data']:
				errors.append(MissingConfigKey(('anim-data', 'loop')))
			elif not isinstance(
				self.yaml['anim-data']['loop'], bool
			):
				errors.append(
					InvalidConfigValueType(
						('anim-data', 'loop'),
						bool,
						type(self.yaml['anim-data']['loop']),
					)
				)

	def _validate_anim_data(
		self, conditions: dict[str, bool], errors: list[Exception]
	) -> None:
		if not self.yaml:
			return

		# data: {list}
		if 'data' not in self.yaml:
			errors.append(MissingConfigKey('data'))
		elif not isinstance(self.yaml['data'], list):
			errors.append(InvalidConfigValueType('data', list, type(self.yaml['data'])))

		# data -> list[ {list} * {rows} ]
		else:
			if conditions['rows'] and len(self.yaml['data']) != self.yaml['rows']:
				errors.append(
					InvalidConfigValue(
						'data', f'len() == {self.yaml["rows"]}', len(self.yaml['data'])
					)
				)

			for row_num, row in enumerate(self.yaml['data']):
				# Get row number error message
				row_num_error = f'{{Row #{row_num + 1}}}'

				if not isinstance(row, list):
					errors.append(
						InvalidConfigValueType(('data', row_num_error), list, type(row))
					)

				# data -> list[ list[ ... * {cols} ] ]
				else:
					if conditions['cols'] and len(row) != self.yaml['cols']:
						errors.append(
							InvalidConfigValue(
								('data', row_num_error),
								f'len() == {self.yaml["cols"]}',
								len(self.yaml['data']),
							)
						)

					# data -> list[ list[ {{int > 0} | {void}} * {cols} ] ]
					for col_num, frame_num in enumerate(row):
						# Get column number error message
						col_num_error = f'{{Col #{col_num + 1}}}'

						if conditions['void'] and frame_num == self.yaml['void']:
							continue

						if not isinstance(frame_num, int):
							errors.append(
								InvalidConfigValueType(
									('data', row_num_error, col_num_error),
									str,
									type(frame_num),
								)
							)
						else:
							if frame_num <= 0:
								errors.append(
									InvalidConfigValue(
										('data', row_num_error, col_num_error),
										f'{{int > 0}} | {self.yaml["void"]}',
										frame_num,
									)
								)
