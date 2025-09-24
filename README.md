Mad hacking with ocfl-py to model Fedora semantics:

- store an object of metadata files
- extract a metadata file from the repository
- make an update
- write that file back as a new version

`main.py` sets up the repsotiory with an obligation of objects.

`update2.py` does the update probably using `ocfl-py` the right way.

These probably depend on the [implement-ovewrite-content](https://github.com/mlibrary/ocfl-py/tree/implement-overwrite-content) branch?

Other scripts are poking at how to implement a mutable-head-like update.