# AccuKnox Django Trainee — Signal Demonstrations

## Project structure

```
accuknox_signals/
├── accuknox_signals/        # Django project package
│   ├── settings.py
│   └── urls.py
├── signals_demo/            # App with all signal proofs
│   ├── apps.py              # registers signals via ready()
│   ├── models.py            # DemoModel used by the handlers
│   ├── signals.py           # Q1 / Q2 / Q3 handler implementations
│   ├── rectangle.py         # Custom Rectangle class (Python topic)
│   └── management/
│       └── commands/
│           └── run_signal_demos.py  # management command
└── manage.py
```

## Setup & run

```bash
pip install django
python manage.py migrate
python manage.py run_signal_demos
```

## Answers summary

| # | Question | Answer |
|---|----------|--------|
| Q1 | Synchronous or async? | **Synchronous** — caller blocks until all handlers return |
| Q2 | Same thread as caller? | **Yes** — identical `threading.current_thread().ident` |
| Q3 | Same DB transaction? | **Yes** — handler exception rolls back the caller's atomic block |

## Rectangle class (Python Topic)

```python
from signals_demo.rectangle import Rectangle

r = Rectangle(10, 5)
for item in r:
    print(item)
# {'length': 10}
# {'width': 5}
```
