from __future__ import annotations

import os
from pathlib import Path


def clear_terminal() -> None:
	if os.name == 'nt':
		os.system('cls')
	else:
		os.system('clear')


skip = '__init__', 'run_tests'

clear_terminal()
for test_num, test in enumerate(Path('tests').iterdir(), 1):
	if not test.is_file():
		continue
	test = test.stem
	if test in skip:
		continue

	print(
		'\n'
		f'Test #{test_num}: "{test}"\n'
		'-----------------------------------------------------------------'
	)
	exec(f'import {test}')  # Run actual test # noqa: S102
