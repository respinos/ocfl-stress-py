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

    # alternate_identifiers = []
    # for line in sys.stdin:
    #     alternate_identifiers.append(line.strip())
    # possibles = fake.random_choices(alternate_identifiers)

    alternate_identifier = "clark1ic:000074519:39015091184575"
    identifier = str(create_uuid_from_string(alternate_identifier))
    identifier = "a7142f75-65f9-fd1b-334b-8badba131aa7"

    ## shutil.rmtree(prep_path, ignore_errors=True)
    shutil.rmtree(output_path, ignore_errors=True)

    ### prep_path.mkdir()
    output_path.mkdir()

    ocfl_object_path = str(
        Path(store.root) / store.object_path(identifier))
    
    print("::", ocfl_object_path)
    
    obj = ocfl.Object(identifier=str(identifier), path=ocfl_object_path)

    staging_object_path = prep_path / obj.id
    # staging_object_path.mkdir()
    staging_obj = ocfl.Object(identifier=str(identifier), path=str(staging_object_path))

    staging_path = output_path / str(fake.uuid4())
    staging_path.mkdir()

    inv = staging_obj.parse_inventory()
    objver = inv.version_directories[-1]
    # metadata = obj.extract_file(objdir=ocfl_object_path,
    #                             version=objver,
    #                             logical_path="metadata.json",
    #                             dstdir=str(staging_path))

    # metadata_data = json.loads((staging_path / "metadata.json").read_text())
    # metadata_data['ack'] = fake.hexify('^^:^^:^^:^^:^^:^^')
    # metadata_data['ack_date'] = datetime.now(timezone.utc).isoformat()

    # (staging_path / "metadata.json").write_text(
    #     json.dumps(metadata_data)
    # )

    (staging_path / "biography.txt").write_text(
        "\n".join(fake.paragraphs(nb=5))
    )

    metadata = ocfl.VersionMetadata(created=fake.iso8601(tzinfo=utc_tz))

    nv = staging_obj.start_new_version(
        objdir=str(staging_object_path),
        srcdir=str(staging_path.resolve()),
        metadata=metadata,
        carry_content_forward=True,
        overwrite_content=True
    )

    nv.add_from_srcdir()
    staging_obj.write_new_version(nv)

    print(nv.inventory.as_json())


    print("-30-")


if __name__ == "__main__":
    main()
