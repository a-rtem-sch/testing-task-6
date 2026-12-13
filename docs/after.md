# Static analysis and test report

| Check | Exit code |
| --- | ---: |
| Black | 0 |
| Flake8 | 0 |
| Flake8 cognitive complexity | 0 |
| Pyrefly | 0 |
| Vulture | 0 |
| Bandit | 0 |
| pytest | 0 |

## Black

Command `python -m black --check --diff src tests scripts vulture_whitelist.py`

Exit code **0**

````text
All done! ✨ 🍰 ✨
18 files would be left unchanged.
````


## Flake8

Command `python -m flake8 src --extend-ignore=CCR001`

Exit code **0**

````text
(no console output)
````


## Flake8 cognitive complexity

Command `python -m flake8 src --select=CCR001 --max-cognitive-complexity=7`

Exit code **0**

````text
(no console output)
````


## Pyrefly

Command `python -m pyrefly check --config pyrefly.toml --use-ignore-files=false --python-interpreter-path '<project>\.venv\Scripts\python.exe'`

Exit code **0**

````text
 INFO Checking project configured at `<project>\pyrefly.toml`
 INFO 0 errors
````


## Vulture

Command `python -m vulture src vulture_whitelist.py`

Exit code **0**

````text
(no console output)
````


## Bandit

Command `python -m bandit -r src`

Exit code **0**

````text
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.13.5
Run started:2026-12-13 13:17:22.955657+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 519
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 1

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):
````


## pytest

Command `python -m pytest -q`

Exit code **0**

````text
........................................................................ [100%]
72 passed in 8.77s
````
