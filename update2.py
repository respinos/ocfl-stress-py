from dataclasses import dataclass
import json
from pathlib import Path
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

    alternate_identifiers = []
    for line in sys.stdin:
        alternate_identifiers.append(line.strip())

    possibles = fake.random_choices(alternate_identifiers)

    for alternate_identifier in possibles:
        identifier = str(create_uuid_from_string(alternate_identifier))

        for f in prep_path.iterdir():
            f.unlink()

        ocfl_object_path = str(
            Path(store.root) / store.object_path(identifier))
        obj = ocfl.Object(identifier=str(identifier), path=ocfl_object_path)
        inv = obj.parse_inventory()
        objver = inv.version_directories[-1]

        metadata = obj.extract_file(objdir=ocfl_object_path,
                                    version=objver,
                                    logical_path="metadata.json",
                                    dstdir=str(prep_path))
        
        metadata_data = json.loads((prep_path / "metadata.json").read_text())
        metadata_data['ack'] = fake.hexify('^^:^^:^^:^^:^^:^^')
        metadata_data['ack_date'] = datetime.now(timezone.utc).isoformat()

        (prep_path / "metadata.json").write_text(
            json.dumps(metadata_data)
        )

        contact = fake.ascii_email()
        metadata = ocfl.VersionMetadata(created=fake.iso8601(tzinfo=utc_tz),
                                        message=fake.sentence(),
                                        name=contact,
                                        address=contact)
        
        # inventory = obj.add_version_with_content(srcdir="./tmp/prep",
        #                         metadata=metadata,
        #                         objdir=ocfl_object_path,)

        # obj.open_obj_fs(objdir=ocfl_object_path)

        nv = obj.start_new_version(
            objdir=ocfl_object_path,
            srcdir="./tmp/prep",
            metadata=metadata,
            digest_algorithm=obj.digest_algorithm,
            fixity=obj.fixity,
            carry_content_forward=True,
            overwrite_content=True,
        )
        nv.add_from_srcdir()
        inventory = obj.write_new_version(nv)
        
        print(alternate_identifier, "->", identifier)

    print("-30-")


if __name__ == "__main__":
    main()
