from dataclasses import dataclass
import json
from pathlib import Path
from pprint import pprint
import shutil
import sys
from datargs import parse

import ocfl
from ocfl.storage_root import StorageRoot, StorageRootException
from ocfl.layout_registry import get_layout
from ocfl.layout_0002_flat_direct import Layout_0002_Flat_Direct
from ocfl.validation_logger import ValidationLogger
from ocfl.object import Object
from ocfl.inventory_validator import InventoryValidator

import uuid
import hashlib
from datetime import datetime, timezone

import pytz
from faker import Faker
fake = Faker()
utc_tz = pytz.utc


def create_uuid_from_string(val: str):
    hex_string = hashlib.md5(val.encode("UTF-8")).hexdigest()
    return uuid.UUID(hex=hex_string)


@dataclass  # or @attr.s(auto_attribs=True)
class Args:
    url: str
    output_path: Path
    verbose: bool
    retries: int = 3


def main():
    # args = parse(Args)
    # print(args)

    d = get_layout("0002-flat-direct-storage-layout")
    store = StorageRoot(root="./tmp/ocfl-root",
                        layout_name="0002-flat-direct-storage-layout")

    # store.initialize()

    output_path = Path("./tmp/scratch")
    prep_path = Path("./tmp/prep")

    alternate_identifier = "clark1ic:000074519:39015091184575"
    identifier = str(create_uuid_from_string(alternate_identifier))

    ocfl_object_path = str(
        Path(store.root) / store.object_path(identifier))
    
    print("::", ocfl_object_path)
    
    obj = ocfl.Object(identifier=str(identifier), path=ocfl_object_path)

    staging_object_path = prep_path / obj.id
    staging_obj = ocfl.Object(identifier=str(identifier), path=str(staging_object_path))
    staging_inv = staging_obj.parse_inventory()
    ## print(staging_inv.as_json())

    # take the content_paths
    objver = staging_inv.version_directories[-1]
    pprint(objver)
    for content_path in staging_inv.content_paths:
        if not content_path.startswith(objver): continue
        print("importing", content_path, "->", objver)

    # pprint(staging_inv.content_paths)
    print("?", staging_object_path, "::", objver)
    staging_import_path = staging_object_path / objver / "content"

    inv = obj.parse_inventory()

    contact = fake.ascii_email()
    metadata = ocfl.VersionMetadata(created=fake.iso8601(tzinfo=utc_tz),
        message=fake.sentence(),
        name=contact,
        address=contact)

    nv = obj.start_new_version(
        objdir=ocfl_object_path,
        srcdir=str(staging_import_path.resolve()),
        carry_content_forward=True,
        overwrite_content=True,
        metadata=metadata
    )

    print(nv.inventory.as_json())
    nv.add_from_srcdir()
    obj.write_new_version(nv)

    print(":: updated", ocfl_object_path)


    print("-30-")


if __name__ == "__main__":
    main()
