# zipgate

Check a static-site ZIP before publishing. Catch a nested web root and files
that should never ship, such as .env, private keys, HAR logs or browser profiles.

```console
$ python demo.py
demo.zip
$ python zipgate.py demo.zip
2 files ready, 56 bytes uncompressed
```

If the archive contains `dist/index.html` instead of `index.html` at the
root, the same command exits with code 1:

```console
$ mkdir -p dist
$ printf '<title>Demo</title>\n' > dist/index.html
$ python -m zipfile -c nested.zip dist/
$ python zipgate.py nested.zip
missing non-empty index.html at archive root
```

Zip the contents of the output folder, not the folder itself:

```console
$ (cd dist && python -m zipfile -c ../fixed.zip index.html)
$ python zipgate.py fixed.zip
1 files ready, 20 bytes uncompressed
```

The check reads ZIP metadata. It never extracts files, opens the website,
or looks for secrets inside otherwise allowed files. It rejects invalid
paths, file/directory conflicts, symlinks, case-insensitive duplicates, encrypted entries, and
archives over 64 MiB or 5,000 entries. A non-empty index.html must be at root. Paths are limited to 1024 characters.

Exit codes: 0 accepted, 1 needs changes, 2 unreadable ZIP.
Python 3.10+. Run tests with `python -m unittest -v`.
