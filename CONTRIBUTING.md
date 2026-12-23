# Contributing

## Is a sound wrong or missing?

Open an issue with its name, or with what you need and where you would use it. A picture or a recording of the fault helps more than a long description.

## Do you want to improve something?

Open an issue first when the change is large. Then send a pull request:

- Keep one subject in one pull request, and say what a visitor or user notices.
- Send your own work only. Nothing may be traced, sampled or copied from another set, also not from one that allows it.
- Add a test that fails without your change.
- Files that a tool makes are made by that tool, never by hand.

## How do I run it?

```
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests
python3 tools/website.py --out build/site
python3 -m http.server --directory build/site
```

By contributing you agree that your work is under [CC BY 4.0](LICENSE) for a sound and [MIT](LICENSE-CODE) for code, and to the [code of conduct](CODE_OF_CONDUCT.md).
