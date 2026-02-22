# bracepy

`bracepy` is a tiny preprocessor for Python that lets you write block
structure with braces instead of indentation, while still generating
normal, valid Python.

It is designed for terminal/CLI workflows (e.g. `vi` on random machines),
where fighting with strict indentation is annoying.

## What it does

You can write:

```python
# hello.bpy

def hello():{
    print("hello world!")
}

for i in range(3):{
    print(i)
}

if True:{
    print("yes")
} else:{
    print("no")
}
