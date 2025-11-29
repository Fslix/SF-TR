# SF-TR

## Setting things up

### 1. Virtual Environment

Optional, but advisable: Set up a virtual environment. Python packages installed to that environment have no effect on packages installed elsewhere. Here is how it works:
1. Create the venv with
   ```shell
   $ python(3.7) -m venv /path/to/new/venv
   ```
2. Activate the venv with
   1. Linux/Mac:
      ```shell
      $ source /path/to/new/venv/bin/activate
      ```
   2. Windows:
      ```shell
      $ \path\to\new\venv\Scripts\activate
      ```
   You will now see `(venv)` at the very start of your terminal line
3. Deactivate venv with
   ```shell
   $ deactivate
   ```

More info on venvs can be found [here](https://docs.python.org/3/library/venv.html).

### 2. Install Requirements

The required packages are listed in `requirements.txt` and `requirements-dev.txt`, where the latter contains packages that are only relevant for developing and not for actually running the program. You install them via

```shell
pip install -r requirements.txt -r requirements-dev.txt
```

You'll have to repeat this every time these files change.

### 3. Install pre-commit hooks

Run 
```shell
$ pre-commit install
```
The next section explains, why.

## Development process

Apart from actually coding, one can try to keep the code readable, avoid bad coding patterns and do some automated sanity checking. Hinrich likes this stuff, so he's added some of that. If it annoys you, we can drop it.

A convenient way to "enforce" those, is to run some coda analysers every time you attempt to make a commit. This is called a `pre-commit` hook and that's what the `pre-commit install` above is for. You can also

1. Skip that, if it annoys you:
    ```shell
    $ git commit ... --no-verify
    ```
2. Run the hooks manually:
    ```shell
    $ pre-commit run [-a to run also on non-staged files] [pylint/black/flake8/pyupgrade to run only that tool]
    ```
More info on `pre-commit` can be found [here](https://pre-commit.com).

What kind of tools did Hinrich add?

### Code formatting

#### [flake8](https://flake8.pycqa.org/en/latest/)

This is a tool that enforces basic Python conventions, e.g. number of blank lines between function definitions, `snail_snake` naming for functions, `CamelCase` naming for classes etc.

#### [back](https://black.readthedocs.io/en/stable/index.html)

This is an »uncompromising code formatter«. It makes code readable by adding line breaks, whitespaces etc. in a consistent manner. No more discussions about different coding styles of different developers.

Note that sometimes `black`

You can also run this manually at any point:
```shell
$ black .
```
Some editors even have plugins that allow you run `black` every time you hit `CTRL+S` - see [here](https://black.readthedocs.io/en/stable/integrations/editors.html).

### [pylint](https://pylint.org)

This one is a linter - language interpreter. It can actually understand code to some extent and can warn you e.g. when you try to access an attribute that doesn't exist.

### [pyupgrade](https://github.com/asottile/pyupgrade)

This one makes sure that we don't use outdated syntax or syntax that can be easily simplified. E.g. since Python 3 `class C(object): pass` and `class C: pass` are the same.

## Things that we could add

Some stuff that Hinrich uses in other projects and that we could add depending on our mood.

### [Mypy](https://mypy.readthedocs.io/en/stable/index.html)

A static type checker. Not yet put to use, since for that we should actually put type hints into the code - and I don't know if we want that.

### [pytest](https://docs.pytest.org/en/stable/)

Is a framework for writing unit tests. Testing all functions, classes etc. against test cases is usually a sane practice which helps to identify and avoid introducing bugs.
