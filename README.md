Mad hacking with ocfl-py to model Fedora semantics:

- store an object of metadata files
- extract a metadata file from the repository
- make an update
- write that file back as a new version

`main.py` sets up the repsotiory with an obligation of objects.

`update2.py` does the update probably using `ocfl-py` the right way.

These probably depend on the [implement-ovewrite-content](https://github.com/mlibrary/ocfl-py/tree/implement-overwrite-content) branch?

Other scripts are poking at how to implement a mutable-head-like update.

## What data is `main.py` using?

Alternate identifiers from the `clark1ic` collection that look like

```
clark1ic:000074709:39015095398403
clark1ic:000075181:39015091183510
clark1ic:000076459:39015091916224
clark1ic:000076641:39015091198492
clark1ic:000077221:39015091921935
clark1ic:000077725:39015095421924
clark1ic:000078118:39015091197262
clark1ic:000078665:39015091903560
clark1ic:000079201:39015091898257
clark1ic:000079274:39015095390350_01
clark1ic:000079274:39015095390350_02
```