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
    
        (output_path / "metadata.json").write_text(
            json.dumps(dict(
                alternate_identifier=alternate_identifier,
                status="visible",
                effective_date=datetime.now(timezone.utc).isoformat()
            ))
        )

        # ( output_path / "object.json" ).write_text(
        #     fake.json(data_columns={
        #         'Spec': '@1.0.1', 
        #         'ID': 'pyint', 
        #         'Details': {'Name': 'name', 'Address': 'address'}
        #         }, 
        #         num_rows=fake.random_digit_above_two()
        #     )
        # )

        contact = fake.ascii_email()
        metadata = ocfl.VersionMetadata(created=fake.iso8601(tzinfo=utc_tz),
                                        message=fake.sentence(),
                                        name=contact,
                                        address=contact)
        
        obj = ocfl.Object(identifier=str(identifier))
        ocfl_object_path = str(Path(store.root) / store.object_path(identifier))

        staged_files = {
            'metadata.json': str( output_path / "metadata.json" ),
        }

        inventory = obj.add_version_with_content(srcdir="./tmp/scratch",
                                metadata=metadata,
                                objdir=ocfl_object_path)
        
        print(alternate_identifier, "->", identifier)

    print("-30-")


if __name__ == "__main__":
    main()
