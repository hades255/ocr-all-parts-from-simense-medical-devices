### building teh `/exe/`

```
pip install pyinstaller
```

```
pyinstaller --onefile --noconsole main.py --add-data "processes;processes" --add-data "utils;utils"
pyinstaller --onefile --noconsole main.py --add-data "processes:processes" --add-data "utils:utils"

```

```
pyinstaller --onefile --clean --strip main.py --add-data "processes;processes" --add-data "utils;utils"
```
